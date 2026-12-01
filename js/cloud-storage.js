/**
 * Cloud Storage & PostgreSQL Sync Manager — Trading Journal Pro SaaS (v2.0)
 * Sincroniza cuentas, grupos, sesiones de backtest, trades nativos
 * e instantáneas de balance con Supabase. Soporta subida de capturas
 * a Supabase Storage y fusión inteligente por ID.
 */

let isSyncingToCloud = false;
let cloudSyncTimeout = null;
const CLOUD_PENDING_SYNC_KEY = 'trading_journal_pending_cloud_sync';

/**
 * Inicializa la sincronización al cargar la aplicación
 */
async function initCloudSync() {
    const user = getCurrentUser();
    if (!user || !user.id) return;
    const targetUserId = String(user.id);

    updateCloudSyncIndicator('syncing');

    try {
        // Refrescar estado real de suscripción desde PostgreSQL antes de sincronizar
        if (typeof apiFetchSubscription === 'function') {
            try {
                const freshSub = await apiFetchSubscription(targetUserId);
                const latestUser = getCurrentUser();
                if (freshSub && latestUser && String(latestUser.id) === targetUserId) {
                    latestUser.subscription = freshSub;
                    if (freshSub.trial_ends_at) {
                        latestUser.trial_ends_at = freshSub.trial_ends_at;
                    }
                    if (typeof saveUserSession === 'function') {
                        saveUserSession(latestUser);
                    }
                }
            } catch (subErr) {
                console.warn("Aviso al refrescar suscripción desde la nube:", subErr);
            }
        }

        // Solo subir cambios locales pendientes propios de ESTE user_id (si quedaron offline)
        const hasPendingOfflineSync = (typeof dbGet === 'function')
            ? Boolean(await dbGet(CLOUD_PENDING_SYNC_KEY))
            : false;

        if (hasPendingOfflineSync && ((Array.isArray(realAccounts) && realAccounts.length > 0) || (Array.isArray(trades) && trades.length > 0))) {
            await saveToCloud(targetUserId);
        }

        await loadFromCloud(targetUserId);

        updateCloudSyncIndicator('synced');
    } catch (err) {
        console.error("Error sincronizando desde la nube:", err);
        updateCloudSyncIndicator('error');
    }

    // Verificar estado de suscripción y bloqueo paywall
    if (typeof checkSubscriptionAccess === 'function') {
        checkSubscriptionAccess();
    }
}

/**
 * Sube una imagen Base64 a Supabase Storage y retorna la URL pública
 */
async function uploadBase64Image(base64Str, userId, prefix = 'trade') {
    if (!base64Str || typeof base64Str !== 'string' || !base64Str.startsWith('data:image/')) {
        return base64Str; // Ya es una URL o no es una imagen base64
    }
    const client = getSupabase();
    if (!client) return base64Str;

    try {
        const match = base64Str.match(/^data:(image\/[a-zA-Z+]+);base64,(.+)$/);
        if (!match) return base64Str;

        const mimeType = match[1];
        const ext = mimeType.split('/')[1].replace('jpeg', 'jpg');
        const byteCharacters = atob(match[2]);
        const byteArrays = [];
        for (let offset = 0; offset < byteCharacters.length; offset += 512) {
            const slice = byteCharacters.slice(offset, offset + 512);
            const byteNumbers = new Array(slice.length);
            for (let i = 0; i < slice.length; i++) {
                byteNumbers[i] = slice.charCodeAt(i);
            }
            byteArrays.push(new Uint8Array(byteNumbers));
        }
        const blob = new Blob(byteArrays, { type: mimeType });
        const fileName = `${userId}/${prefix}_${Date.now()}_${Math.random().toString(36).substr(2, 6)}.${ext}`;

        const { error } = await client.storage
            .from('trade-screenshots')
            .upload(fileName, blob, { contentType: mimeType, upsert: true });

        if (error) {
            console.warn("No se pudo subir la imagen a Supabase Storage, manteniendo original:", error.message || error);
            return base64Str;
        }

        const { data: pubData } = client.storage
            .from('trade-screenshots')
            .getPublicUrl(fileName);

        return pubData && pubData.publicUrl ? pubData.publicUrl : base64Str;
    } catch (e) {
        console.warn("Excepción al subir captura a Storage:", e);
        return base64Str;
    }
}

/**
 * Descarga las cuentas, trades y sesiones del usuario desde Supabase
 */
async function loadFromCloud(userId) {
    const client = getSupabase();
    if (!client) return;
    const activeUser = (typeof getCurrentUser === 'function') ? getCurrentUser() : null;
    if (!activeUser || String(activeUser.id) !== String(userId)) return;

    // 1. Cargar Cuentas Reales
    const { data: dbAccounts, error: accErr } = await client
        .from('accounts')
        .select('*')
        .eq('user_id', userId);
    if (accErr) throw accErr;

    // 2. Cargar Grupos
    const { data: dbGroups, error: grpErr } = await client
        .from('account_groups')
        .select('*')
        .eq('user_id', userId);
    if (grpErr) throw grpErr;

    // 3. Cargar Sesiones de Backtesting
    const { data: dbSessions, error: sessErr } = await client
        .from('backtest_sessions')
        .select('*')
        .eq('user_id', userId);
    if (sessErr && sessErr.code !== 'PGRST116') {
        console.warn("Aviso al consultar backtest_sessions:", sessErr);
    }

    // 4. Cargar Trades (Reales y Backtesting)
    const { data: dbTrades, error: trdErr } = await client
        .from('trades')
        .select('*')
        .eq('user_id', userId);
    if (trdErr) throw trdErr;

    // 5. Cargar Historial de Balances
    const { data: dbSnapshots, error: snpErr } = await client
        .from('balance_snapshots')
        .select('*')
        .eq('user_id', userId);
    if (snpErr) throw snpErr;

    // Abortar si cambió el usuario durante la petición asíncrona
    const postFetchUser = (typeof getCurrentUser === 'function') ? getCurrentUser() : null;
    if (!postFetchUser || String(postFetchUser.id) !== String(userId)) return;

    // Reconstruir Cuentas Reales (autoritativo incluso si está vacío)
    if (Array.isArray(dbAccounts)) {
        const cloudAccounts = dbAccounts.map(a => {
            const rawAct = a.balance_actual;
            const parsedAct = (rawAct !== null && rawAct !== undefined && String(rawAct).trim() !== '') ? Number(rawAct) : null;
            const validAct = (parsedAct !== null && Number.isFinite(parsedAct) && parsedAct > 0) ? parsedAct : null;
            return {
                id: isNaN(a.id) ? a.id : Number(a.id),
                name: a.name,
                stage: a.stage || 'real',
                balance: Number(a.initial_balance) || 100000,
                balanceActual: validAct,
                balanceActualAt: validAct !== null ? (a.balance_actual_at || null) : null,
                ...(a.config || {})
            };
        });
        realAccounts = cloudAccounts;
        await dbSet(STORAGE_KEY_REAL_ACCOUNTS, realAccounts);
        if (activeRealAccountId !== null && !realAccounts.some(a => String(a.id) === String(activeRealAccountId))) {
            activeRealAccountId = null;
        }
    }

    // Reconstruir Grupos (autoritativo incluso si está vacío)
    if (Array.isArray(dbGroups)) {
        accountGroups = dbGroups.map(g => ({
            id: isNaN(g.id) ? g.id : Number(g.id),
            name: g.name
        }));
        await dbSet(STORAGE_KEY_ACCOUNT_GROUPS, accountGroups);
        if (activeAccountGroupId !== null && !accountGroups.some(g => String(g.id) === String(activeAccountGroupId))) {
            activeAccountGroupId = null;
        }
    }

    // Reconstruir Sesiones de Backtesting (autoritativo incluso si está vacío)
    if (!sessErr && Array.isArray(dbSessions)) {
        backtestSessions = dbSessions.map(s => ({
            id: isNaN(s.id) ? s.id : Number(s.id),
            name: s.name,
            balance: Number(s.balance) || 100000,
            startDate: s.start_date || null,
            notes: s.notes || '',
            ...(s.data || {})
        }));
        await dbSet(STORAGE_KEY_SESSIONS, backtestSessions);
        if (activeSessionId !== null && !backtestSessions.some(s => String(s.id) === String(activeSessionId))) {
            activeSessionId = null;
        }
    }

    // Reconstruir Trades (autoritativo incluso si está vacío)
    if (Array.isArray(dbTrades)) {
        const realTradesList = [];
        const backtestTradesList = [];

        dbTrades.forEach(row => {
            const raw = (row.data && typeof row.data === 'object') ? row.data : {};
            const tradeId = isNaN(row.id) ? row.id : Number(row.id);
            const accountId = row.account_id ? (isNaN(row.account_id) ? row.account_id : Number(row.account_id)) : null;
            const sessionId = row.session_id ? (isNaN(row.session_id) ? row.session_id : Number(row.session_id)) : null;

            const tradeObj = {
                ...raw,
                id: tradeId,
                accountId: accountId,
                sessionId: sessionId,
                par: row.par || raw.par || 'EURUSD',
                orden: row.orden || raw.orden || 'Buy',
                fecha: row.fecha || raw.fecha || new Date().toISOString().split('T')[0],
                hora: row.hora || raw.hora || '00:00',
                estado: row.estado || raw.estado || 'Ganada',
                pipsSL: Number(row.pips_sl !== undefined ? row.pips_sl : raw.pipsSL) || 0,
                pipsTP: Number(row.pips_tp !== undefined ? row.pips_tp : raw.pipsTP) || 0,
                rr: Number(row.rr !== undefined ? row.rr : raw.rr) || 0,
                riesgo: Number(row.riesgo !== undefined ? row.riesgo : raw.riesgo) || 0,
                lotaje: Number(row.lotaje !== undefined ? row.lotaje : raw.lotaje) || 0,
                resultadoParcial: Number(row.resultado_parcial !== undefined ? row.resultado_parcial : raw.resultadoParcial) || 0,
                sesion: row.sesion || raw.sesion || '',
                tendencia: row.tendencia || raw.tendencia || '',
                notaAntes: row.nota_antes || raw.notaAntes || '',
                notaDespues: row.nota_despues || raw.notaDespues || '',
                linkAntes: row.link_antes || raw.linkAntes || '',
                linkDespues: row.link_despues || raw.linkDespues || '',
                multiEntryId: row.multi_entry_id || raw.multiEntryId || null,
                imagenesAntes: Array.isArray(row.imagenes_antes) ? row.imagenes_antes : (Array.isArray(raw.imagenesAntes) ? raw.imagenesAntes : []),
                imagenesDespues: Array.isArray(row.imagenes_despues) ? row.imagenes_despues : (Array.isArray(raw.imagenesDespues) ? raw.imagenesDespues : [])
            };

            if (row.mode === 'backtesting' || sessionId) {
                backtestTradesList.push(tradeObj);
            } else {
                realTradesList.push(tradeObj);
            }
        });

        await dbSet(STORAGE_KEY_REAL, realTradesList);
        await dbSet(STORAGE_KEY_BACKTESTING, backtestTradesList);
        trades = (currentMode === 'backtesting') ? backtestTradesList : realTradesList;
    }

    // Reconstruir Historial de Balances (autoritativo incluso si está vacío)
    if (Array.isArray(dbSnapshots)) {
        realBalanceHistory = dbSnapshots.map(s => s.snapshot_data || s);
        await dbSet(STORAGE_KEY_REAL_BALANCE_HISTORY, realBalanceHistory);
    }

    if (typeof dbSet === 'function') {
        try { await dbSet(CLOUD_PENDING_SYNC_KEY, false); } catch (e) { }
    }

    // Refrescar vistas en pantalla
    if (typeof renderGroups === 'function') renderGroups();
    if (typeof renderAll === 'function' && (activeRealAccountId || activeSessionId)) renderAll();
}

/**
 * Guarda y sincroniza las cuentas y trades locales en Supabase (Debounced o Inmediato)
 */
function triggerCloudSave(immediate = false) {
    const user = getCurrentUser();
    if (!user || !user.id) return;
    const targetUserId = String(user.id);

    if (typeof dbSet === 'function') {
        dbSet(CLOUD_PENDING_SYNC_KEY, true).catch(() => {});
    }

    updateCloudSyncIndicator('syncing');
    if (cloudSyncTimeout) clearTimeout(cloudSyncTimeout);

    if (immediate) {
        return saveToCloud(targetUserId)
            .then(() => updateCloudSyncIndicator('synced'))
            .catch(err => {
                console.error("Error guardando en la nube:", err);
                updateCloudSyncIndicator('error');
            });
    }

    cloudSyncTimeout = setTimeout(async () => {
        try {
            await saveToCloud(targetUserId);
            updateCloudSyncIndicator('synced');
        } catch (err) {
            console.error("Error guardando en la nube:", err);
            updateCloudSyncIndicator('error');
        }
    }, 700);
}

/**
 * Ejecuta el envío de cuentas, trades, sesiones e imágenes a Supabase
 */
async function saveToCloud(userId) {
    const client = getSupabase();
    const activeUser = (typeof getCurrentUser === 'function') ? getCurrentUser() : null;
    if (!client || isSyncingToCloud || !activeUser || String(activeUser.id) !== String(userId)) return;

    isSyncingToCloud = true;
    let hadSyncError = false;

    try {
        // 1. Sincronizar Cuentas Reales
        if (Array.isArray(realAccounts) && realAccounts.length > 0) {
            const accPayload = realAccounts.map(a => {
                const rawAct = a.balanceActual;
                const parsedAct = (rawAct !== null && rawAct !== undefined && String(rawAct).trim() !== '') ? Number(rawAct) : null;
                const validAct = (parsedAct !== null && Number.isFinite(parsedAct) && parsedAct > 0) ? parsedAct : null;
                return {
                    id: String(a.id),
                    user_id: userId,
                    name: a.name || 'Cuenta',
                    stage: a.stage || 'real',
                    initial_balance: Number(a.balance) || 100000,
                    balance_actual: validAct,
                    balance_actual_at: validAct !== null ? (a.balanceActualAt || new Date().toISOString()) : null,
                    config: {
                        goal: a.goal,
                        rules: a.rules,
                        withdrawals: a.withdrawals,
                        phase: a.phase,
                        celebratedPhase: a.celebratedPhase,
                        date: a.date
                    }
                };
            });
            const { error: accErr } = await client.from('accounts').upsert(accPayload, { onConflict: 'id' });
            if (accErr) console.error("Error upsert accounts:", accErr);
        }

        // 2. Sincronizar Grupos
        if (Array.isArray(accountGroups) && accountGroups.length > 0) {
            const grpPayload = accountGroups.map(g => ({
                id: String(g.id),
                user_id: userId,
                name: g.name
            }));
            const { error: grpErr } = await client.from('account_groups').upsert(grpPayload, { onConflict: 'id' });
            if (grpErr) console.error("Error upsert account_groups:", grpErr);
        }

        // 3. Sincronizar Sesiones de Backtesting
        if (Array.isArray(backtestSessions) && backtestSessions.length > 0) {
            const sessPayload = backtestSessions.map(s => ({
                id: String(s.id),
                user_id: userId,
                name: s.name || 'Sesión',
                balance: Number(s.balance) || 100000,
                start_date: s.startDate || null,
                notes: s.notes || '',
                data: s
            }));
            const { error: sessErr } = await client.from('backtest_sessions').upsert(sessPayload, { onConflict: 'id' });
            if (sessErr) console.error("Error upsert backtest_sessions:", sessErr);
        }

        // 4. Obtener todos los trades (Reales y Backtest)
        let allTradesToSync = [];
        if (currentMode === 'real') {
            allTradesToSync = [...(trades || [])];
            // Intentar incluir backtesting guardado en DB si existe
            try {
                const storedBacktest = await dbGet(STORAGE_KEY_BACKTESTING);
                if (Array.isArray(storedBacktest)) allTradesToSync.push(...storedBacktest);
            } catch (e) { }
        } else {
            allTradesToSync = [...(trades || [])];
            try {
                const storedReal = await dbGet(STORAGE_KEY_REAL);
                if (Array.isArray(storedReal)) allTradesToSync.push(...storedReal);
            } catch (e) { }
        }

        // 5. Procesar e insertar Trades
        if (allTradesToSync.length > 0) {
            // Procesamiento en lotes de 40 para evitar payloads excesivos
            const BATCH_SIZE = 40;
            for (let i = 0; i < allTradesToSync.length; i += BATCH_SIZE) {
                const batch = allTradesToSync.slice(i, i + BATCH_SIZE);
                
                // Subir capturas Base64 si existen
                for (const t of batch) {
                    if (Array.isArray(t.imagenesAntes) && t.imagenesAntes.some(img => img && img.startsWith('data:image/'))) {
                        const newImgs = [];
                        for (const img of t.imagenesAntes) {
                            newImgs.push(await uploadBase64Image(img, userId, 'antes'));
                        }
                        t.imagenesAntes = newImgs;
                    }
                    if (Array.isArray(t.imagenesDespues) && t.imagenesDespues.some(img => img && img.startsWith('data:image/'))) {
                        const newImgs = [];
                        for (const img of t.imagenesDespues) {
                            newImgs.push(await uploadBase64Image(img, userId, 'despues'));
                        }
                        t.imagenesDespues = newImgs;
                    }
                }

                const trdPayload = batch.map(t => {
                    const isBacktest = Boolean(t.sessionId);
                    return {
                        id: String(t.id),
                        user_id: userId,
                        account_id: (!isBacktest && t.accountId) ? String(t.accountId) : null,
                        session_id: (isBacktest && t.sessionId) ? String(t.sessionId) : null,
                        mode: isBacktest ? 'backtesting' : 'real',
                        par: t.par || 'EURUSD',
                        orden: t.orden || 'Buy',
                        fecha: t.fecha || new Date().toISOString().split('T')[0],
                        hora: t.hora || '00:00',
                        estado: t.estado || 'Ganada',
                        pips_sl: Number(t.pipsSL) || 0,
                        pips_tp: Number(t.pipsTP) || 0,
                        rr: Number(t.rr) || 0,
                        riesgo: Number(t.riesgo) || 0,
                        lotaje: Number(t.lotaje) || 0,
                        resultado_parcial: Number(t.resultadoParcial) || 0,
                        sesion: t.sesion || '',
                        tendencia: t.tendencia || '',
                        nota_antes: t.notaAntes || '',
                        nota_despues: t.notaDespues || '',
                        link_antes: t.linkAntes || '',
                        link_despues: t.linkDespues || '',
                        multi_entry_id: t.multiEntryId || null,
                        imagenes_antes: Array.isArray(t.imagenesAntes) ? t.imagenesAntes : [],
                        imagenes_despues: Array.isArray(t.imagenesDespues) ? t.imagenesDespues : [],
                        data: t
                    };
                });

                const { error: trdErr } = await client.from('trades').upsert(trdPayload, { onConflict: 'id' });
                if (trdErr) console.error(`Error upsert trades batch ${i}:`, trdErr);
            }
        }

        // 6. Sincronizar Historial de Instantáneas de Balance
        if (Array.isArray(realBalanceHistory) && realBalanceHistory.length > 0) {
            const snpPayload = realBalanceHistory.map((s, idx) => ({
                id: s.id ? String(s.id) : `${userId}_snap_${s.date || idx}`,
                user_id: userId,
                date: s.date || new Date().toISOString().split('T')[0],
                snapshot_data: s,
                snapshot_at: s.createdAt || new Date().toISOString()
            }));
            const { error: snpErr } = await client.from('balance_snapshots').upsert(snpPayload, { onConflict: 'id' });
            if (snpErr) {
                hadSyncError = true;
                console.error("Error upsert balance_snapshots:", snpErr);
            }
        }

        if (!hadSyncError && typeof dbSet === 'function') {
            try { await dbSet(CLOUD_PENDING_SYNC_KEY, false); } catch (e) { }
        }

    } catch (syncErr) {
        hadSyncError = true;
        throw syncErr;
    } finally {
        isSyncingToCloud = false;
    }
}

/**
 * Elimina una entidad de Supabase cuando se elimina en la Bitácora
 */
async function deleteFromCloud(type, id) {
    const user = getCurrentUser();
    if (!user || !id) return;
    const client = getSupabase();
    if (!client) return;

    try {
        const idStr = String(id);
        if (type === 'trade') {
            await client.from('trades').delete().eq('id', idStr).eq('user_id', user.id);
        } else if (type === 'account') {
            await client.from('accounts').delete().eq('id', idStr).eq('user_id', user.id);
            // También eliminar trades asociados a esa cuenta
            await client.from('trades').delete().eq('account_id', idStr).eq('user_id', user.id);
        } else if (type === 'group') {
            await client.from('account_groups').delete().eq('id', idStr).eq('user_id', user.id);
        } else if (type === 'session') {
            await client.from('backtest_sessions').delete().eq('id', idStr).eq('user_id', user.id);
            await client.from('trades').delete().eq('session_id', idStr).eq('user_id', user.id);
        } else if (type === 'snapshot') {
            await client.from('balance_snapshots').delete().eq('id', idStr).eq('user_id', user.id);
        }
    } catch (err) {
        console.warn(`Error eliminando ${type} (${id}) de la nube:`, err);
    }
}

/**
 * Indicador visual del estado de sincronización en el Navbar
 */
function updateCloudSyncIndicator(status, text) {
    const indicator = document.getElementById('cloud-sync-status');
    if (!indicator) return;

    let iconHtml = '<i class="fa-solid fa-circle-check text-emerald-400 text-sm shrink-0"></i>';
    let textColor = 'text-emerald-400';
    let i18nKey = 'sync.synced';
    let tooltipKey = 'sync.synced_tooltip';
    let defaultText = (typeof window.t === 'function') ? window.t(i18nKey, 'Sincronizado') : 'Sincronizado';
    let tooltipText = (typeof window.t === 'function') ? window.t(tooltipKey, 'Sincronizado con la nube') : 'Sincronizado con la nube';

    if (status === 'syncing') {
        iconHtml = '<i class="fa-solid fa-arrows-rotate fa-spin text-blue-400 text-sm shrink-0"></i>';
        textColor = 'text-blue-400';
        i18nKey = 'sync.syncing';
        tooltipKey = 'sync.syncing_tooltip';
        defaultText = (typeof window.t === 'function') ? window.t(i18nKey, 'Sincronizando...') : 'Sincronizando...';
        tooltipText = (typeof window.t === 'function') ? window.t(tooltipKey, 'Sincronizando con la nube...') : 'Sincronizando con la nube...';
    } else if (status === 'synced') {
        iconHtml = '<i class="fa-solid fa-circle-check text-emerald-400 text-sm shrink-0"></i>';
        textColor = 'text-emerald-400';
        i18nKey = 'sync.synced';
        tooltipKey = 'sync.synced_tooltip';
        defaultText = (typeof window.t === 'function') ? window.t(i18nKey, 'Sincronizado') : 'Sincronizado';
        tooltipText = (typeof window.t === 'function') ? window.t(tooltipKey, 'Sincronizado con la nube') : 'Sincronizado con la nube';
    } else if (status === 'error') {
        iconHtml = '<i class="fa-solid fa-triangle-exclamation text-amber-400 text-sm shrink-0"></i>';
        textColor = 'text-amber-400';
        i18nKey = 'sync.error';
        tooltipKey = 'sync.error_tooltip';
        defaultText = (typeof window.t === 'function') ? window.t(i18nKey, 'Error de sincronización') : 'Error de sincronización';
        tooltipText = (typeof window.t === 'function') ? window.t(tooltipKey, 'Error de sincronización con la nube') : 'Error de sincronización con la nube';
    }

    if (text && !['Sincronizado', 'Sincronizando...', 'Error de sincronización', 'Guardando...', 'Error al guardar'].includes(text)) {
        defaultText = text;
    }

    indicator.innerHTML = `
        ${iconHtml}
        <span class="nav-pill-label text-xs font-medium ${textColor}" data-i18n="${i18nKey}">${defaultText}</span>
    `;
    indicator.className = `nav-pill-expandable bg-gray-800 hover:bg-gray-700 border border-main ${textColor} cursor-default select-none`;
    indicator.title = tooltipText;
    indicator.setAttribute('data-i18n-title', tooltipKey);
}

window.addEventListener('languageChanged', () => {
    const indicator = document.getElementById('cloud-sync-status');
    if (indicator) {
        const isSpinning = indicator.querySelector('.fa-spin');
        const isError = indicator.querySelector('.fa-triangle-exclamation');
        if (isSpinning) {
            updateCloudSyncIndicator('syncing');
        } else if (isError) {
            updateCloudSyncIndicator('error');
        } else {
            updateCloudSyncIndicator('synced');
        }
    }
});
