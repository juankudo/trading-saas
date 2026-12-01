const initialTrades = [];

        let currentMode = 'real'; 
        let isGlobalTradeContext = false;
        let globalTradeAccountIds = [];
        let globalTradeSelectionConfirmed = true;
        let editReplicatedSourceId = null;
        let editReplicatedMembers = [];
        let editReplicatedSelectedIds = [];
        let editReplicatedSelectionConfirmed = true;
        let editingLatestMultiEntryId = null;
        
        const DB_NAME = "TradingJournalProDB";
        const DB_VERSION = 1;
        const STORE_NAME = "app_data";

        function openAppDB() {
            return new Promise((resolve, reject) => {
                const request = indexedDB.open(DB_NAME, DB_VERSION);
                request.onerror = () => reject(request.error);
                request.onsuccess = () => resolve(request.result);
                request.onupgradeneeded = (event) => {
                    const db = event.target.result;
                    if (!db.objectStoreNames.contains(STORE_NAME)) db.createObjectStore(STORE_NAME);
                    if (!db.objectStoreNames.contains("handles")) db.createObjectStore("handles");
                };
            });
        }

        const LEGACY_UNSCOPED_APP_KEYS = [
            "trading_journal_data",
            "trading_journal_real_accounts",
            "trading_journal_account_groups",
            "trading_journal_real_balance_history",
            "trading_journal_backtesting_data",
            "trading_journal_backtesting_sessions",
            "trading_journal_backtesting_pairs",
            "trading_journal_global_metrics",
            "trading_journal_mt5_bridge_config",
            "trading_journal_mt5_bridge_state",
            "trading_journal_custom_pairs",
            "trading_journal_initial_balance_real"
        ];

        const LEGACY_UNSCOPED_LOCAL_KEYS = [
            "journalBalanceCollapsedGroups",
            "journal_tour_completed",
            "journal_tour_never_show",
            "journal_lifecycle_never_show",
            "lot_calc_presets_v3",
            "lot_calc_presets_v2",
            "lot_calc_collapsed_groups_v1",
            "calculatorPanelCollapsed",
            "last_calc_balance",
            "last_calc_risk",
            "last_calc_inst",
            "last_calc_currency",
            "hideGoldPipsTip"
        ];

        function resolveUserStorageKey(key) {
            return (typeof getScopedStorageKey === "function") ? getScopedStorageKey(key) : `anon:${key}`;
        }

        async function cleanupLegacyUnscopedStorage() {
            try {
                if (!localStorage.getItem("astrade_legacy_unscoped_purged_v1")) {
                    const db = await openAppDB();
                    await new Promise((resolve) => {
                        try {
                            const tx = db.transaction(STORE_NAME, "readwrite");
                            const store = tx.objectStore(STORE_NAME);
                            LEGACY_UNSCOPED_APP_KEYS.forEach(k => store.delete(k));
                            tx.oncomplete = () => resolve();
                            tx.onerror = () => resolve();
                            tx.onabort = () => resolve();
                        } catch (e) { resolve(); }
                    });
                    LEGACY_UNSCOPED_LOCAL_KEYS.forEach(k => {
                        try { localStorage.removeItem(k); } catch (e) { }
                    });
                    localStorage.setItem("astrade_legacy_unscoped_purged_v1", "1");
                }
            } catch (e) { }
        }

        function resetAppMemoryState() {
            trades = [];
            realAccounts = [];
            accountGroups = [];
            backtestSessions = [];
            realBalanceHistory = [];
            globalMetricsEntries = [];
            globalMetricsDeletedSourceKeys = [];
            globalMetricsLoaded = false;
            activeRealAccountId = null;
            activeAccountGroupId = null;
            activeSessionId = null;
            monthlyCalendarSessionContextId = null;
            dailyCalendarSessionContextId = null;
            dailyCalendarRealAccountContextId = null;
        }

        async function dbGet(key) {
            try {
                const scopedKey = resolveUserStorageKey(key);
                const db = await openAppDB();
                return new Promise((resolve, reject) => {
                    const tx = db.transaction(STORE_NAME, "readonly");
                    const store = tx.objectStore(STORE_NAME);
                    const req = store.get(scopedKey);
                    req.onsuccess = () => resolve(req.result !== undefined ? req.result : null);
                    req.onerror = () => reject(req.error);
                });
            } catch (e) { return null; }
        }

        async function dbSet(key, value) {
            const scopedKey = resolveUserStorageKey(key);
            const db = await openAppDB();
            return new Promise((resolve, reject) => {
                const tx = db.transaction(STORE_NAME, "readwrite");
                const store = tx.objectStore(STORE_NAME);
                const req = store.put(value, scopedKey);
                req.onsuccess = () => resolve();
                req.onerror = () => reject(req.error);
            });
        }

        async function dbSetMany(entries) {
            const db = await openAppDB();
            return new Promise((resolve, reject) => {
                const tx = db.transaction(STORE_NAME, "readwrite");
                const store = tx.objectStore(STORE_NAME);
                tx.oncomplete = () => resolve();
                tx.onerror = () => reject(tx.error);
                tx.onabort = () => reject(tx.error || new Error("La transacción de IndexedDB fue cancelada."));
                entries.forEach(([key, value]) => store.put(value, resolveUserStorageKey(key)));
            });
        }

        const STORAGE_KEY_REAL = "trading_journal_data";
        const STORAGE_KEY_REAL_ACCOUNTS = "trading_journal_real_accounts";
        const STORAGE_KEY_ACCOUNT_GROUPS = "trading_journal_account_groups";
        const STORAGE_KEY_REAL_BALANCE_HISTORY = "trading_journal_real_balance_history";
        const STORAGE_KEY_BACKTESTING = "trading_journal_backtesting_data";
        const STORAGE_KEY_SESSIONS = "trading_journal_backtesting_sessions";
        const STORAGE_KEY_BACKTEST_PAIRS = "trading_journal_backtesting_pairs";
        const STORAGE_KEY_GLOBAL_METRICS = "trading_journal_global_metrics";
        const STORAGE_KEY_MT5_CONFIG = "trading_journal_mt5_bridge_config";
        const STORAGE_KEY_MT5_STATE = "trading_journal_mt5_bridge_state";
        const MT5_POLL_MILLIS = 2500;
        
        let trades = [];
        let globalMetricsEntries = [];
        let globalMetricsDeletedSourceKeys = [];
        let globalMetricsLoaded = false;
        let globalMetricsEditingEntryId = null;
        let isGlobalMetricsView = false;
        let realBalanceHistory = [];
        let realAccounts = [];
        let accountGroups = [];
        let backtestSessions = [];
        
        let activeRealAccountId = null;
        let activeAccountGroupId = null;
        let groupBalancesVisible = false;
        let editingBalanceSnapshotId = null;
        let activeSessionId = null;
        let fondeoDashboardPhaseFilter = "current";
        let editingAccountGroupId = null;
        let quickTradeContextId = null; 

        let directoryHandle = null;
        let currentUploadedImagesAntes = [];
        let currentUploadedImagesDespues = [];
        let equityChartInstance = null;
        let outcomesChartInstance = null;
        let groupBalanceChartInstance = null;
        let monthlyCalendarSessionContextId = null;
        let dailyCalendarSessionContextId = null;
        let dailyCalendarRealAccountContextId = null;
        let currentTabName = "sessions";

        let monthNames = (typeof window.i18n !== 'undefined')
            ? window.i18n.getI18nMonthNames()
            : ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"];

        function updateActiveAccountBadgeName(name, i18nKey = null) {
            const badge = document.getElementById("active-account-badge");
            const nameEl = document.getElementById("active-account-name");
            const containerEl = document.getElementById("active-account-name-container");
            if (!badge || !nameEl) return;
            if (i18nKey) {
                nameEl.setAttribute("data-i18n", i18nKey);
                badge.setAttribute("data-i18n-title", i18nKey);
                const translated = (typeof window.t === "function") ? window.t(i18nKey, name) : name;
                nameEl.textContent = translated;
                badge.title = translated;
            } else {
                nameEl.removeAttribute("data-i18n");
                badge.removeAttribute("data-i18n-title");
                const text = String(name || "").trim();
                nameEl.textContent = text;
                badge.title = text;
            }
            
            requestAnimationFrame(() => {
                if (!containerEl) return;
                nameEl.classList.remove("animate-account-marquee");
                void nameEl.offsetWidth;
                const isOverflow = nameEl.scrollWidth > containerEl.clientWidth + 1;
                if (isOverflow) {
                    nameEl.classList.add("animate-account-marquee");
                }
            });
        }

        let customPairsList = [];
        let backtestPairsList = [];
        const baseDefaultPairs = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "GBPJPY", "XAUUSD", "USDCHF", "NZDUSD", "US30", "US100", "BTCUSD"];

        async function loadCustomPairs() {
            const stored = await dbGet("trading_journal_custom_pairs");
            if (stored && stored.length > 0) customPairsList = stored;
            else customPairsList = [...baseDefaultPairs];

            const storedBacktestPairs = await dbGet(STORAGE_KEY_BACKTEST_PAIRS);
            if (storedBacktestPairs && storedBacktestPairs.length > 0) backtestPairsList = storedBacktestPairs;
            else backtestPairsList = [...baseDefaultPairs];
        }

        async function saveCustomPairs() {
            const isBacktesting = currentMode === "backtesting";
            await dbSet(isBacktesting ? STORAGE_KEY_BACKTEST_PAIRS : "trading_journal_custom_pairs", isBacktesting ? backtestPairsList : customPairsList);
            populatePairDropdowns();
            populateSessionPairDropdown();
        }

        function getCurrentPairsList() {
            return currentMode === "backtesting" ? backtestPairsList : customPairsList;
        }

        function openPairManager() {
            if (checkExpiredLockdownBlock()) return;
            const isBacktesting = currentMode === "backtesting";
            const titleKey = isBacktesting ? "pairs.modal_title_bt" : "pairs.modal_title_real";
            const defaultTitle = isBacktesting ? "Pares de Backtesting" : "Pares de Cuentas Reales";
            const titleText = (typeof window.t === "function") ? window.t(titleKey, defaultTitle) : defaultTitle;
            const iconColor = isBacktesting ? "text-blue-400" : "text-amber-400";
            document.getElementById("pairManagerTitle").innerHTML = `<i class="fa-solid fa-list-ul ${iconColor}"></i> <span data-i18n="${titleKey}">${titleText}</span>`;
            document.getElementById("pairManagerModal").classList.remove("hidden");
            renderPairManagerList();
        }

        function closePairManager() {
            document.getElementById("pairManagerModal").classList.add("hidden");
        }

        function renderPairManagerList() {
            const container = document.getElementById("pairListContainer");
            const pairs = getCurrentPairsList();
            const deleteTooltip = (typeof window.t === "function") ? window.t("pairs.delete_tooltip", "Eliminar Par") : "Eliminar Par";
            container.innerHTML = pairs.map((p, i) => `
                <div class="flex justify-between items-center bg-gray-800 px-3 py-2 rounded border border-gray-700">
                    <span class="text-white font-bold text-sm">${p}</span>
                    <button type="button" onclick="removePair(${i})" class="text-gray-400 hover:text-red-400 transition" title="${deleteTooltip}" data-i18n-title="pairs.delete_tooltip"><i class="fa-solid fa-trash"></i></button>
                </div>
            `).join('');
        }

        async function addPair() {
            const val = document.getElementById("newPairInput").value.toUpperCase().trim();
            const pairs = getCurrentPairsList();
            if (val && !pairs.includes(val)) {
                pairs.push(val);
                pairs.sort();
                await saveCustomPairs();
                document.getElementById("newPairInput").value = "";
                renderPairManagerList();
                showToast("Par agregado");
            } else if (val) {
                showToast("El par ya existe", true);
            }
        }

        async function removePair(idx) {
            getCurrentPairsList().splice(idx, 1);
            await saveCustomPairs();
            renderPairManagerList();
            showToast("Par eliminado");
        }

        function getChartThemeColors() {
            const isLight = document.documentElement.classList.contains('light');
            return { tick: isLight ? '#4b5563' : '#9ca3af', grid: isLight ? '#e5e7eb' : '#30363d' };
        }

        function toggleTheme() {
            const isLight = document.documentElement.classList.toggle('light');
            localStorage.setItem('journalTheme', isLight ? 'light' : 'dark');
            const colors = getChartThemeColors();
            if (equityChartInstance) {
                const scales = equityChartInstance.options.scales;
                scales.y.ticks.color = colors.tick;
                scales.y.grid.color = colors.grid;
                scales.x.ticks.color = colors.tick;
                equityChartInstance.update();
            }
            if (outcomesChartInstance) {
                outcomesChartInstance.options.plugins.legend.labels.color = colors.tick;
                outcomesChartInstance.update();
            }
        }

        
        // Sincronización reactiva del sistema bilingüe (ES / EN)
        window.addEventListener('languageChanged', () => {
            monthNames = (typeof window.i18n !== 'undefined') ? window.i18n.getI18nMonthNames() : monthNames;
            updateFolderButtonLabel();
            updateGroupBalancesToggleButton();
            const tabSessionsText = document.getElementById('tab-text-sessions');
            if (tabSessionsText) {
                tabSessionsText.textContent = currentMode === 'real'
                    ? ((typeof window.t === 'function') ? window.t('tabs.accounts', 'Tus Cuentas') : 'Tus Cuentas')
                    : ((typeof window.t === 'function') ? window.t('tabs.sessions', 'Tus Sesiones') : 'Tus Sesiones');
            }
            const sessionsTitle = document.getElementById('sessions-title');
            if (sessionsTitle) {
                sessionsTitle.textContent = currentMode === 'real'
                    ? ((typeof window.t === 'function') ? window.t('nav.mode_real_title', 'Cuentas Reales') : 'Cuentas Reales')
                    : ((typeof window.t === 'function') ? window.t('nav.mode_backtesting_title', 'Backtest Sessions') : 'Backtest Sessions');
            }
            const btnNewSession = document.getElementById('btn-new-session');
            if (btnNewSession) {
                btnNewSession.innerHTML = currentMode === 'real'
                    ? `${(typeof window.t === 'function') ? window.t('btn.new_account', 'Nueva Cuenta') : 'Nueva Cuenta'} <i class="fa-solid fa-plus ml-2"></i>`
                    : `${(typeof window.t === 'function') ? window.t('btn.new_session', 'Nueva Sesión') : 'Nueva Sesión'} <i class="fa-solid fa-plus ml-2"></i>`;
            }
            if (isGlobalMetricsView) {
                updateActiveAccountBadgeName((typeof window.t === 'function') ? window.t('tabs.global_metrics', 'Métricas globales') : 'Métricas globales', 'tabs.global_metrics');
            }
            const chartTitle = document.getElementById("dashboard-chart-title");
            if (chartTitle) {
                const key = isGlobalMetricsView ? 'metrics.accumulated_return' : 'metrics.account_growth';
                const fallback = isGlobalMetricsView ? 'Retorno acumulado (%)' : 'Evolución de la Cuenta ($)';
                chartTitle.setAttribute('data-i18n', key);
                chartTitle.textContent = (typeof window.t === 'function') ? window.t(key, fallback) : fallback;
            }
            if (typeof populatePairDropdowns === 'function') {
                populatePairDropdowns();
            }
            if (currentTabName === 'sessions' && typeof renderGroups === 'function') {
                renderGroups();
            }
            if (currentTabName === 'balance-history' && typeof renderRealBalanceHistory === 'function') {
                renderRealBalanceHistory();
            }
            if (typeof renderAll === 'function') {
                renderAll();
            }
            const appBadgeSpan = document.getElementById('app-user-badge');
            if (appBadgeSpan && typeof getCurrentUser === 'function' && typeof getTrialInfo === 'function') {
                const u = getCurrentUser();
                if (u) {
                    const info = getTrialInfo(u);
                    const isEn = (typeof window.i18n !== 'undefined' && window.i18n.getLanguage() === 'en');
                    if (info.isTrial) {
                        appBadgeSpan.textContent = isEn ? `Trial: ${info.daysRemaining}d` : `Prueba: ${info.daysRemaining}d`;
                    } else if (info.isPaid) {
                        appBadgeSpan.textContent = isEn ? "Pro Active" : "Pro Activo";
                    }
                }
            }
        });

        document.addEventListener("DOMContentLoaded", async () => {
            resetAppMemoryState();
            await cleanupLegacyUnscopedStorage();
            await loadCustomPairs();
            await initDirectoryHandle();
            setupTradeTimeSessionListeners();
            await setMode('real'); 
            await initMt5Bridge();
            initTourAutoTrigger();
            if (typeof checkSubscriptionAccess === 'function') {
                checkSubscriptionAccess();
            }
        });

        /**
         * Verifica si el acceso está bloqueado por suscripción o prueba vencida.
         * Si está bloqueado, dispara el Paywall y muestra una alerta.
         */
        function checkExpiredLockdownBlock() {
            if (typeof isSubscriptionExpired === 'function' && isSubscriptionExpired()) {
                const msg = (typeof window.t === 'function')
                    ? window.t('paywall.locked_toast', 'Acceso bloqueado: renueva tu membresía Pro para acceder a esta función.')
                    : 'Acceso bloqueado: renueva tu membresía Pro para acceder a esta función.';
                if (typeof showToast === 'function') showToast(msg, true);
                if (typeof applyPaywallLockdown === 'function') applyPaywallLockdown(true);
                return true;
            }
            return false;
        }
        window.checkExpiredLockdownBlock = checkExpiredLockdownBlock;

        // WebP en alta calidad conserva mejor textos y líneas finas de los gráficos que JPEG.
        // Se guarda igual como data URL, así que es compatible con imágenes y respaldos anteriores.
        function compressImage(file, maxWidth = 1920, quality = 0.92) {
            return new Promise((resolve) => {
                const reader = new FileReader();
                reader.onload = (e) => {
                    const img = new Image();
                    img.onload = () => {
                        const canvas = document.createElement('canvas');
                        let width = img.width;
                        let height = img.height;
                        if (width > maxWidth) {
                            height = Math.round((height * maxWidth) / width);
                            width = maxWidth;
                        }
                        canvas.width = width;
                        canvas.height = height;
                        const ctx = canvas.getContext('2d');
                        ctx.imageSmoothingEnabled = true;
                        ctx.imageSmoothingQuality = 'high';
                        ctx.drawImage(img, 0, 0, width, height);
                        const webp = canvas.toDataURL('image/webp', quality);
                        // Si el navegador no soporta WebP devuelve PNG; en ese caso se usa JPEG de alta calidad
                        resolve(webp.startsWith('data:image/webp') ? webp : canvas.toDataURL('image/jpeg', quality));
                    };
                    img.src = e.target.result;
                };
                reader.readAsDataURL(file);
            });
        }

        async function initDirectoryHandle() {
            try {
                if ('showDirectoryPicker' in window) {
                    const db = await openAppDB();
                    directoryHandle = await getStoredDirHandle(db);
                    updateFolderButtonLabel();
                }
            } catch (e) { }
        }

        function storeDirHandle(db, handle) {
            return new Promise((resolve, reject) => {
                const transaction = db.transaction("handles", "readwrite");
                const store = transaction.objectStore("handles");
                const request = store.put(handle, resolveUserStorageKey("backupDirectory"));
                request.onsuccess = () => resolve();
                request.onerror = () => reject(request.error);
            });
        }

        function getStoredDirHandle(db) {
            return new Promise((resolve, reject) => {
                const transaction = db.transaction("handles", "readonly");
                const store = transaction.objectStore("handles");
                const request = store.get(resolveUserStorageKey("backupDirectory"));
                request.onsuccess = () => resolve(request.result || null);
                request.onerror = () => reject(request.error);
            });
        }

        async function changeBackupFolder() {
            if (!('showDirectoryPicker' in window)) { alert("Navegador no soportado para guardado automático."); return; }
            try {
                directoryHandle = await window.showDirectoryPicker();
                const db = await openAppDB();
                await storeDirHandle(db, directoryHandle);
                updateFolderButtonLabel();
                showToast("Carpeta configurada con éxito");
                await autoSaveJSONToFolder();
            if (typeof triggerCloudSave === 'function') triggerCloudSave();
            } catch (err) {}
        }

        function updateFolderButtonLabel() {
            const label = document.getElementById("folder-btn-label");
            if (!label) return;
            const prefix = (typeof window.t === 'function') ? window.t('toolbar.folder_prefix', 'Carpeta:') : 'Carpeta:';
            const defaultLabel = (typeof window.t === 'function') ? window.t('toolbar.backup_folder', 'Carpeta JSON') : 'Carpeta JSON';
            if (directoryHandle) label.textContent = `${prefix} ${directoryHandle.name}`;
            else label.textContent = defaultLabel;
        }

        async function autoSaveJSONToFolder(forceFullRealBackup = false) {
            if (!directoryHandle) return;
            try {
                let permission = await directoryHandle.queryPermission({ mode: 'readwrite' });
                if (permission !== 'granted') permission = await directoryHandle.requestPermission({ mode: 'readwrite' });
                if (permission !== 'granted') return;

                let fileName, dataToExport;
                if (currentMode === 'real') {
                    if (activeRealAccountId && !forceFullRealBackup) {
                        const acc = realAccounts.find(s => s.id === activeRealAccountId);
                        fileName = `real_cuenta_${acc ? acc.name.replace(/[^a-zA-Z0-9]/g, '_') : activeRealAccountId}.json`;
                        const accountBalanceHistory = realBalanceHistory
                            .filter(snapshot => snapshot.accounts && snapshot.accounts.some(account => String(account.accountId) === String(activeRealAccountId)))
                            .map(snapshot => ({
                                ...snapshot,
                                accounts: snapshot.accounts.filter(account => String(account.accountId) === String(activeRealAccountId))
                            }));
                        dataToExport = {
                            account: acc,
                            trades: trades.filter(t => t.accountId === activeRealAccountId),
                            balanceHistory: accountBalanceHistory
                        };
                    } else {
                        fileName = `bitacora_real_backup_completo.json`;
                        dataToExport = { accounts: realAccounts, accountGroups, realPairs: customPairsList, balanceHistory: realBalanceHistory, trades };
                    }
                } else {
                    if (activeSessionId) {
                        const sessionObj = backtestSessions.find(s => s.id === activeSessionId);
                        fileName = `backtest_session_${sessionObj ? sessionObj.name.replace(/[^a-zA-Z0-9]/g, '_') : activeSessionId}.json`;
                        dataToExport = { session: sessionObj, trades: trades.filter(t => t.sessionId === activeSessionId), backtestPairs: backtestPairsList };
                    } else {
                        fileName = `bitacora_backtesting_all.json`;
                        dataToExport = { trades, sessions: backtestSessions, backtestPairs: backtestPairsList };
                    }
                }

                const fileHandle = await directoryHandle.getFileHandle(fileName, { create: true });
                const writable = await fileHandle.createWritable();
                await writable.write(JSON.stringify(dataToExport, null, 2));
                await writable.close();
            } catch (e) { }
        }

        async function loadDataForMode() {
            if (currentMode === 'real') {
                const storedTrades = await dbGet(STORAGE_KEY_REAL);
                trades = storedTrades !== null ? storedTrades : initialTrades;
                
                const storedAccounts = await dbGet(STORAGE_KEY_REAL_ACCOUNTS);
                if (Array.isArray(storedAccounts) && storedAccounts.length > 0) {
                    realAccounts = storedAccounts;
                } else if (trades.length > 0) {
                    const balanceRealAntiguo = await dbGet("trading_journal_initial_balance_real") || 100000;
                    realAccounts = [{ id: 1, name: "Cuenta Principal", balance: balanceRealAntiguo, date: new Date().toLocaleString() }];
                    trades.forEach(t => { if(!t.accountId) t.accountId = 1; });
                    await dbSet(STORAGE_KEY_REAL_ACCOUNTS, realAccounts);
                    await dbSet(STORAGE_KEY_REAL, trades);
                } else {
                    realAccounts = Array.isArray(storedAccounts) ? storedAccounts : [];
                }
                const storedAccountGroups = await dbGet(STORAGE_KEY_ACCOUNT_GROUPS);
                accountGroups = Array.isArray(storedAccountGroups) ? storedAccountGroups : [];
                const storedBalanceHistory = await dbGet(STORAGE_KEY_REAL_BALANCE_HISTORY);
                realBalanceHistory = Array.isArray(storedBalanceHistory) ? storedBalanceHistory : [];
                cleanOrphanBalanceHistory();
                await migrateLegacyBalanceActualDates();
            } else {
                const storedTrades = await dbGet(STORAGE_KEY_BACKTESTING);
                trades = storedTrades !== null ? storedTrades : [];
                const storedSessions = await dbGet(STORAGE_KEY_SESSIONS);
                backtestSessions = storedSessions !== null ? storedSessions : [];
            }
            await migrateLegacySessionNames();
        }

        async function setMode(mode) {

            const tradeAccent = document.getElementById('main-header-trade-accent');
            if (tradeAccent) {
                tradeAccent.className = mode === 'real' ? "text-emerald-400 transition-colors duration-200" : "text-blue-400 transition-colors duration-200";
            }
            const titleBadge = document.getElementById('title-mode-badge');
            if (titleBadge) {
                titleBadge.className = mode === 'real'
                    ? "text-xs bg-emerald-950/80 text-emerald-400 border border-emerald-700/60 font-bold px-2 py-0.5 rounded ml-2"
                    : "text-xs bg-blue-950/80 text-blue-400 border border-blue-700/60 font-bold px-2 py-0.5 rounded ml-2";
            }
    
            setGlobalMetricsView(false);
            currentMode = mode;
            activeRealAccountId = null; 
            activeAccountGroupId = null;
            activeSessionId = null; 
            fondeoDashboardPhaseFilter = "current";
            monthlyCalendarSessionContextId = null;
            dailyCalendarSessionContextId = null;
            dailyCalendarRealAccountContextId = null;
            await loadDataForMode();

            const btnReal = document.getElementById('btn-mode-real');
            const btnBack = document.getElementById('btn-mode-backtesting');
            const mainIcon = document.getElementById('main-header-icon');
            const btnNewTrade = document.getElementById('btn-new-trade');
            const btnSubmitTrade = document.getElementById('btn-submit-trade');
            
            const tabBtnSessions = document.getElementById('tab-btn-sessions');
            const tabIconSessions = document.getElementById('tab-icon-sessions');
            const tabTextSessions = document.getElementById('tab-text-sessions');
            
            if (mode === 'real') {
                btnReal.className = "px-3 py-1.5 rounded-md text-xs font-bold bg-green-900/60 text-green-400 shadow-sm transition-all";
                btnBack.className = "px-3 py-1.5 rounded-md text-xs font-bold text-gray-500 hover:text-gray-300 transition-all";
                if (titleBadge) {
                    titleBadge.textContent = "PRO DASHBOARD";
                    titleBadge.className = "text-xs bg-emerald-950/80 text-emerald-400 border border-emerald-700/60 font-bold px-2 py-0.5 rounded ml-2";
                }
                document.getElementById('reset-mode-text').textContent = "Real";
                if (mainIcon) {
                    if (mainIcon.tagName === 'I') {
                        mainIcon.className = "fa-solid fa-chart-line text-2xl text-green-500";
                    } else {
                        mainIcon.className = "w-8 h-8 rounded-xl bg-gradient-to-tr from-slate-900 to-slate-800 border border-emerald-500/30 flex items-center justify-center p-1.5 shadow-sm shrink-0 transition-colors";
                    }
                    const appGradStops = document.querySelectorAll('#app_astrade_grad stop');
                    if (appGradStops && appGradStops.length >= 3) {
                        appGradStops[0].setAttribute('stop-color', '#059669');
                        appGradStops[1].setAttribute('stop-color', '#10b981');
                        appGradStops[2].setAttribute('stop-color', '#34d399');
                    }
                }
                
                btnNewTrade.className = "compact-expand-btn group bg-green-600 hover:bg-green-700 text-white font-semibold shadow-lg";
                btnSubmitTrade.className = "bg-green-600 hover:bg-green-700 px-5 py-2 rounded font-semibold text-white transition";
                
                document.getElementById('sessions-title').textContent = (typeof window.t === 'function') ? window.t('nav.mode_real_title', 'Cuentas Reales') : "Cuentas Reales";
                document.getElementById('btn-new-session').className = "bg-gray-800 hover:bg-green-900/30 text-green-400 border border-green-900/50 px-4 py-2 rounded-lg text-sm font-semibold transition flex items-center shadow-sm";
                document.getElementById('btn-new-session').innerHTML = `${(typeof window.t === 'function') ? window.t('btn.new_account', 'Nueva Cuenta') : 'Nueva Cuenta'} <i class="fa-solid fa-plus ml-2"></i>`;
                
                tabBtnSessions.className = "pb-3 border-b-2 border-green-500 text-green-400 flex items-center gap-2 font-bold whitespace-nowrap";
                tabIconSessions.className = "fa-solid fa-wallet";
                tabTextSessions.textContent = (typeof window.t === 'function') ? window.t('tabs.accounts', 'Tus Cuentas') : "Tus Cuentas";
                
            } else {
                btnBack.className = "px-3 py-1.5 rounded-md text-xs font-bold bg-blue-900/60 text-blue-400 shadow-sm transition-all";
                btnReal.className = "px-3 py-1.5 rounded-md text-xs font-bold text-gray-500 hover:text-gray-300 transition-all";
                if (titleBadge) {
                    titleBadge.textContent = "BACKTESTING";
                    titleBadge.className = "text-xs bg-blue-900/50 text-blue-400 border border-blue-700 font-bold px-2 py-0.5 rounded ml-2";
                }
                document.getElementById('reset-mode-text').textContent = "Backtesting";
                if (mainIcon) {
                    if (mainIcon.tagName === 'I') {
                        mainIcon.className = "fa-solid fa-chart-line text-2xl text-blue-500";
                    } else {
                        mainIcon.className = "w-8 h-8 rounded-xl bg-gradient-to-tr from-slate-900 to-slate-800 border border-blue-500/40 flex items-center justify-center p-1.5 shadow-sm shrink-0 transition-colors";
                    }
                    const appGradStops = document.querySelectorAll('#app_astrade_grad stop');
                    if (appGradStops && appGradStops.length >= 3) {
                        appGradStops[0].setAttribute('stop-color', '#1d4ed8');
                        appGradStops[1].setAttribute('stop-color', '#3b82f6');
                        appGradStops[2].setAttribute('stop-color', '#60a5fa');
                    }
                }
                
                btnNewTrade.className = "compact-expand-btn group bg-blue-600 hover:bg-blue-700 text-white font-semibold shadow-lg";
                btnSubmitTrade.className = "bg-blue-600 hover:bg-blue-700 px-5 py-2 rounded font-semibold text-white transition";
                
                document.getElementById('sessions-title').textContent = (typeof window.t === 'function') ? window.t('nav.mode_backtesting_title', 'Backtest Sessions') : "Backtest Sessions";
                document.getElementById('btn-new-session').className = "bg-gray-800 hover:bg-blue-900/30 text-blue-400 border border-blue-900/50 px-4 py-2 rounded-lg text-sm font-semibold transition flex items-center shadow-sm";
                document.getElementById('btn-new-session').innerHTML = `${(typeof window.t === 'function') ? window.t('btn.new_session', 'Nueva Sesión') : 'Nueva Sesión'} <i class="fa-solid fa-plus ml-2"></i>`;
                
                tabBtnSessions.className = "pb-3 border-b-2 border-blue-500 text-blue-400 flex items-center gap-2 font-bold whitespace-nowrap";
                tabIconSessions.className = "fa-solid fa-flask";
                tabTextSessions.textContent = (typeof window.t === 'function') ? window.t('tabs.sessions', 'Tus Sesiones') : "Tus Sesiones";
            }

            document.getElementById('btn-global-trade').classList.toggle('hidden', mode === 'backtesting');
            document.getElementById('btn-global-metrics').classList.toggle('hidden', mode === 'backtesting');
            document.getElementById('btn-new-account-group').classList.toggle('hidden', mode === 'backtesting');
            document.getElementById('btn-back-account-groups').classList.add('hidden');
            document.getElementById('btn-edit-active-account-group').classList.add('hidden');
            document.getElementById('dashboardActualBalanceGroup').classList.toggle('hidden', mode === 'backtesting');
            document.getElementById('sessionActualBalanceContainer').classList.toggle('hidden', mode === 'backtesting');
            document.getElementById('tab-btn-dashboard').classList.add('hidden');
            document.getElementById('tab-btn-journal').classList.add('hidden');
            document.getElementById('tab-btn-gallery').classList.add('hidden');
            document.getElementById('tab-btn-monthly').classList.add('hidden');
            document.getElementById('tab-btn-calendar').classList.add('hidden');
            const goalsTabBtn = document.getElementById('tab-btn-goals');
            if (goalsTabBtn) goalsTabBtn.classList.add('hidden');
            document.getElementById('tab-btn-balance-history').classList.toggle('hidden', mode !== 'real');
            updateBalanceHistoryTabVisibility();
            btnNewTrade.style.display = 'none'; 
            
            switchTab('sessions');
            renderGroups();
            populatePairDropdowns();
            onDashboardPeriodTypeChange();
            onJournalPeriodTypeChange();
            await syncMt5AfterModeChange();
        }

        async function updateInitialBalance() {
            const val = parseFloat(document.getElementById("dashboardBalance").value) || 0;
            if (currentMode === 'real' && activeRealAccountId) {
                const acc = realAccounts.find(x => x.id === activeRealAccountId);
                if (!(val > 0)) {
                    document.getElementById("dashboardBalance").value = getRealInitialBalance(acc);
                    showToast("El Balance Inicial debe ser mayor a 0");
                    return;
                }
                if(acc) { acc.balance = val; await saveToStorage(); }
            } else if (currentMode === 'backtesting' && activeSessionId) {
                const s = backtestSessions.find(x => x.id === activeSessionId);
                if(s) { s.balance = val; await saveToStorage(); }
            }
            renderAll();
            showToast("Balance Inicial Actualizado");
        }

        async function updateActualBalance() {
            const input = document.getElementById("dashboardBalanceActual");
            const val = parseOptionalBalance(input.value);
            if (val === null) input.value = "";
            if (currentMode === 'real' && activeRealAccountId) {
                const acc = realAccounts.find(x => x.id === activeRealAccountId);
                if (acc) {
                    const previous = parseOptionalBalance(acc.balanceActual);
                    const now = new Date();
                    acc.balanceActual = val;
                    acc.balanceActualAt = val === null ? null : now.toISOString();
                    if (val !== null && val !== previous) {
                        try {
                            await appendBalanceSnapshot(acc.id, val, now);
                        } catch (error) {
                            console.error("No se pudo registrar la captura automática", error);
                        }
                    }
                    await saveToStorage();
                }
            }
            renderAll();
            showToast(val === null ? "Balance Actual vacío: se usa el Balance Inicial como base" : "Balance Actual actualizado y registrado");
        }

        function setGlobalMetricsView(enabled) {
            isGlobalMetricsView = enabled;
            document.getElementById("dashboard-balance-controls").classList.toggle("hidden", enabled);
            document.getElementById("dashboardActualBalanceGroup").classList.toggle("hidden", enabled || currentMode === "backtesting");
            const chartTitle = document.getElementById("dashboard-chart-title");
            if (chartTitle) {
                const key = enabled ? 'metrics.accumulated_return' : 'metrics.account_growth';
                const fallback = enabled ? 'Retorno acumulado (%)' : 'Evolución de la Cuenta ($)';
                chartTitle.setAttribute('data-i18n', key);
                chartTitle.textContent = (typeof window.t === 'function') ? window.t(key, fallback) : fallback;
            }
            const badge = document.getElementById("active-account-badge");
            if (enabled) {
                updateActiveAccountBadgeName((typeof window.t === 'function') ? window.t('tabs.global_metrics', 'Métricas globales') : 'Métricas globales', 'tabs.global_metrics');
                if (badge) badge.classList.remove("hidden");
            } else {
                const selected = currentMode === "real"
                    ? realAccounts.find(item => item.id === activeRealAccountId)
                    : backtestSessions.find(item => item.id === activeSessionId);
                updateActiveAccountBadgeName(selected ? selected.name : "");
            }
            const showTradeBtn = !enabled && Boolean(activeRealAccountId || activeSessionId);
            const btnTrade = document.getElementById("btn-new-trade");
            const btnTradeWrap = document.getElementById("btn-new-trade-wrap");
            if (btnTrade) btnTrade.style.display = showTradeBtn ? "inline-flex" : "none";
            if (btnTradeWrap) btnTradeWrap.style.display = showTradeBtn ? "block" : "none";
            updateBalanceHistoryTabVisibility();
        }

        function getActiveInitialBalance() {
            if (isGlobalMetricsView) {
                if (currentMode === 'real') {
                    const total = realAccounts.reduce((sum, a) => sum + getRealInitialBalance(a), 0);
                    return total > 0 ? total : 0;
                }
                return 0;
            }
            if (currentMode === 'real' && activeRealAccountId) {
                return getRealInitialBalance(realAccounts.find(x => x.id === activeRealAccountId));
            }
            if (currentMode === 'backtesting' && activeSessionId) {
                const s = backtestSessions.find(x => x.id === activeSessionId);
                return s ? (s.balance || 10000) : 10000;
            }
            return parseFloat(document.getElementById("dashboardBalance").value) || 100000;
        }

        function getActiveActualBalance() {
            if (isGlobalMetricsView) return null;
            if (currentMode === 'real' && activeRealAccountId) {
                const acc = realAccounts.find(x => x.id === activeRealAccountId);
                return acc ? parseOptionalBalance(acc.balanceActual) : null;
            }
            if (currentMode === 'backtesting') return null;
            return parseOptionalBalance(document.getElementById("dashboardBalanceActual").value);
        }

        // Balance Actual opcional: null, undefined, "" o valores <= 0 se tratan como "no informado" (vacío).
        function parseOptionalBalance(value) {
            if (value === null || value === undefined) return null;
            if (typeof value === "string" && value.trim() === "") return null;
            const num = parseFloat(value);
            return Number.isFinite(num) && num > 0 ? num : null;
        }

        // Balance Inicial de cuenta real: referencia fija para riesgo y métricas. Nunca 0/NaN.
        function getRealInitialBalance(account) {
            const num = parseFloat(account && account.balance);
            return num > 0 ? num : 100000;
        }

        // Formateo compacto para balances iniciales redondos (ej: 1000 -> 1k, 2500 -> 2.5k, 3000 -> 3k, 1000000 -> 1M)
        function formatCompactBalance(val) {
            const num = Number(val);
            if (!Number.isFinite(num)) return val;
            const abs = Math.abs(num);
            const sign = num < 0 ? "-" : "";

            if (abs >= 1_000_000) {
                if (abs % 100_000 === 0) {
                    const m = abs / 1_000_000;
                    const strM = Number.isInteger(m) ? m.toString() : m.toFixed(2).replace(/\.?0+$/, "");
                    return `${sign}${strM}M`;
                }
            } else if (abs >= 1_000) {
                if (abs % 100 === 0) {
                    const k = abs / 1_000;
                    const strK = Number.isInteger(k) ? k.toString() : k.toFixed(2).replace(/\.?0+$/, "");
                    return `${sign}${strK}k`;
                }
            }
            return typeof val === "number" ? (Number.isInteger(val) ? val.toString() : val.toFixed(2)) : val;
        }

        // Retorno de cuenta real: balance efectivo (último cierre + operaciones) contra el inicial.
        function calculateAccountReturnPct(initialBalance, effectiveBalance) {
            const initial = parseFloat(initialBalance);
            const balance = parseFloat(effectiveBalance);
            if (!(initial > 0) || !Number.isFinite(balance)) return 0;
            return ((balance - initial) / initial) * 100;
        }

        function getBaseTrades() {
            if (isGlobalMetricsView) {
                return [...globalMetricsEntries].sort((a, b) => new Date((a.fecha || "") + "T" + (a.hora || "00:00")) - new Date((b.fecha || "") + "T" + (b.hora || "00:00")));
            }
            if (currentMode === 'real') return activeRealAccountId ? trades.filter(t => t.accountId === activeRealAccountId) : [];
            if (currentMode === 'backtesting') {
                if (!activeSessionId) return [];
                const sessionTrades = trades.filter(t => String(t.sessionId) === String(activeSessionId));
                const activeFondeo = getActiveFondeoSession();
                if (!activeFondeo || fondeoDashboardPhaseFilter === "all") return sessionTrades;
                const sim = simulateFondeo(activeFondeo);
                const targetPhase = fondeoDashboardPhaseFilter === "current"
                    ? (sim.phase.index + 1)
                    : Math.max(1, parseInt(fondeoDashboardPhaseFilter, 10) || (sim.phase.index + 1));
                return sessionTrades.filter(t => {
                    const resolvedPhase = sim.phaseByTradeId[String(t.id)] || (t.fondeoPhase ? Number(t.fondeoPhase) : null);
                    return resolvedPhase === targetPhase;
                });
            }
            return [];
        }

        function setFondeoDashboardPhaseFilter(filterValue) {
            fondeoDashboardPhaseFilter = String(filterValue || "current");
            if (typeof renderAll === "function") renderAll();
        }

        async function ensureGlobalMetricsLoaded() {
            if (globalMetricsLoaded) return;
            const stored = await dbGet(STORAGE_KEY_GLOBAL_METRICS);
            if (Array.isArray(stored)) {
                globalMetricsEntries = stored;
                globalMetricsDeletedSourceKeys = [];
            } else {
                globalMetricsEntries = stored && Array.isArray(stored.entries) ? stored.entries : [];
                globalMetricsDeletedSourceKeys = stored && Array.isArray(stored.deletedSourceKeys) ? stored.deletedSourceKeys : [];
            }
            let nextId = Math.max(0, ...globalMetricsEntries.map(entry => Number(entry.globalId) || 0)) + 1;
            globalMetricsEntries = globalMetricsEntries.map(entry => {
                const normalized = {
                    ...entry,
                    globalId: Number(entry.globalId) || nextId++,
                    sourceKey: entry.sourceKey || getGlobalMetricsSourceKey(entry)
                };
                delete normalized.sourceAccountIds;
                delete normalized.sourceAccountNames;
                delete normalized.sourceTradeIds;
                return normalized;
            });
            globalMetricsLoaded = true;
        }

        async function saveGlobalMetricsStore() {
            await ensureGlobalMetricsLoaded();
            await dbSet(STORAGE_KEY_GLOBAL_METRICS, {
                entries: globalMetricsEntries,
                deletedSourceKeys: globalMetricsDeletedSourceKeys
            });
        }

        function getGlobalMetricsLegacySignature(trade) {
            const date = String(trade.fecha || "").trim();
            const time = String(trade.hora || "").trim();
            const asset = String(trade.par || "").trim().toUpperCase();
            if (String(trade.pipsSL ?? "").trim() === "" || String(trade.pipsTP ?? "").trim() === "") return "";
            const pipsSL = Number(trade.pipsSL);
            const pipsTP = Number(trade.pipsTP);
            if (!date || !time || !asset || !Number.isFinite(pipsSL) || !Number.isFinite(pipsTP)) return "";
            return JSON.stringify([date, time, asset, pipsSL, pipsTP]);
        }

        function getGlobalMetricsTradeLocator(trade) {
            return JSON.stringify([String(trade.accountId), String(trade.id)]);
        }

        function getGlobalMetricsSourceKey(trade, legacySourceKeys = null) {
            if (trade.multiEntryId !== undefined && trade.multiEntryId !== null && String(trade.multiEntryId) !== "") {
                return "multi:" + String(trade.multiEntryId);
            }
            const legacySourceKey = legacySourceKeys && legacySourceKeys.get(getGlobalMetricsTradeLocator(trade));
            if (legacySourceKey) return legacySourceKey;
            return "trade:" + String(trade.accountId) + ":" + String(trade.id);
        }

        async function syncGlobalMetricsFromTrades() {
            await ensureGlobalMetricsLoaded();
            const realTrades = trades.filter(trade => trade.accountId !== undefined && trade.accountId !== null);
            const legacyAccountsBySignature = new Map();
            realTrades.forEach(trade => {
                if (trade.multiEntryId !== undefined && trade.multiEntryId !== null && String(trade.multiEntryId) !== "") return;
                const signature = getGlobalMetricsLegacySignature(trade);
                if (!signature) return;
                if (!legacyAccountsBySignature.has(signature)) legacyAccountsBySignature.set(signature, new Map());
                const tradesByAccount = legacyAccountsBySignature.get(signature);
                const accountId = String(trade.accountId);
                if (!tradesByAccount.has(accountId)) tradesByAccount.set(accountId, []);
                tradesByAccount.get(accountId).push(trade);
            });
            const legacySourceKeys = new Map();
            legacyAccountsBySignature.forEach((tradesByAccount, signature) => {
                if (tradesByAccount.size < 2) return;
                tradesByAccount.forEach((accountTrades, accountId) => {
                    accountTrades.sort((a, b) => String(a.id).localeCompare(String(b.id), undefined, { numeric: true }));
                    accountTrades.forEach((trade, index) => {
                        legacySourceKeys.set(
                            getGlobalMetricsTradeLocator(trade),
                            `legacy:${signature}:${index}`
                        );
                    });
                });
            });

            let changed = false;
            const uniqueEntriesBySource = new Map();
            globalMetricsEntries.forEach(entry => {
                const sourceKey = getGlobalMetricsSourceKey(entry, legacySourceKeys);
                const normalizedEntry = entry.sourceKey === sourceKey ? entry : { ...entry, sourceKey };
                if (normalizedEntry !== entry) changed = true;

                const existing = uniqueEntriesBySource.get(sourceKey);
                if (!existing) {
                    uniqueEntriesBySource.set(sourceKey, normalizedEntry);
                    return;
                }

                const preferredEntry = existing.globalEdited || !normalizedEntry.globalEdited ? existing : normalizedEntry;
                const existingId = Number(existing.globalId) || Number.MAX_SAFE_INTEGER;
                const duplicateId = Number(normalizedEntry.globalId) || Number.MAX_SAFE_INTEGER;
                uniqueEntriesBySource.set(sourceKey, {
                    ...preferredEntry,
                    globalId: Math.min(existingId, duplicateId),
                    sourceKey
                });
                changed = true;
            });
            globalMetricsEntries = Array.from(uniqueEntriesBySource.values());

            const groups = new Map();
            realTrades.forEach(trade => {
                const sourceKey = getGlobalMetricsSourceKey(trade, legacySourceKeys);
                if (!groups.has(sourceKey)) groups.set(sourceKey, []);
                groups.get(sourceKey).push(trade);
            });

            groups.forEach((members, sourceKey) => {
                const currentIndex = globalMetricsEntries.findIndex(entry => entry.sourceKey === sourceKey);

                if (currentIndex !== -1) {
                    const current = globalMetricsEntries[currentIndex];
                    const before = JSON.stringify(current);
                    const sourceMetadata = { sourceKey };
                    if (current.globalEdited) {
                        Object.assign(current, sourceMetadata);
                    } else {
                        const snapshot = JSON.parse(JSON.stringify(members[0]));
                        globalMetricsEntries[currentIndex] = {
                            ...snapshot,
                            ...sourceMetadata,
                            globalId: current.globalId,
                            globalEdited: false
                        };
                    }
                    if (JSON.stringify(globalMetricsEntries[currentIndex]) !== before) changed = true;
                    return;
                }

                if (globalMetricsDeletedSourceKeys.includes(sourceKey)) return;
                const snapshot = JSON.parse(JSON.stringify(members[0]));
                const nextId = Math.max(0, ...globalMetricsEntries.map(entry => Number(entry.globalId) || 0)) + 1;
                globalMetricsEntries.push({
                    ...snapshot,
                    globalId: nextId,
                    sourceKey,
                    globalEdited: false
                });
                changed = true;
            });

            if (changed) await saveGlobalMetricsStore();
        }

        async function openGlobalMetrics() {
            if (checkExpiredLockdownBlock()) return;
            if (currentMode !== "real") {
                showToast("Las m\u00e9tricas globales est\u00e1n disponibles en cuentas reales", true);
                return;
            }
            await syncGlobalMetricsFromTrades();
            setGlobalMetricsView(true);
            ["dashboard", "journal", "monthly", "calendar", "gallery"].forEach(tab => {
                const b = document.getElementById(`tab-btn-${tab}`);
                if (b) b.classList.remove("hidden");
            });
            document.getElementById("dashboardPeriodType").value = "ALL";
            document.getElementById("filterPeriodoType").value = "ALL";
            document.getElementById("filterEstado").value = "ALL";
            document.getElementById("filterSesion").value = "ALL";
            document.getElementById("filterSearch").value = "";
            populatePairDropdowns();
            document.getElementById("filterPar").value = "ALL";
            onDashboardPeriodTypeChange();
            onJournalPeriodTypeChange();
            renderAll();
            switchTab("dashboard");
        }

        function editGlobalMetricEntry(id) {
            const entry = globalMetricsEntries.find(item => Number(item.globalId) === Number(id));
            if (!entry) return;
            globalMetricsEditingEntryId = Number(entry.globalId);
            openTradeModal();

            document.getElementById("tradeId").value = "";
            document.getElementById("modalTitle").innerHTML = '<i class="fa-solid fa-pen-to-square text-teal-400"></i> Editar copia global';
            document.getElementById("inputFecha").value = entry.fecha || "";
            document.getElementById("inputHora").value = entry.hora || "";
            const pairInput = document.getElementById("inputPar");
            const pair = String(entry.par || "EURUSD").toUpperCase();
            if (!Array.from(pairInput.options).some(option => option.value === pair)) {
                pairInput.insertAdjacentHTML("beforeend", '<option value="' + escapeGalleryHtml(pair) + '">' + escapeGalleryHtml(pair) + '</option>');
            }
            pairInput.value = pair;
            document.getElementById("inputSesion").value = normalizeSessionName(entry.sesion || "");
            document.getElementById("inputTendencia").value = entry.tendencia || "";
            document.getElementById("inputPipsSL").value = entry.pipsSL === undefined ? "" : entry.pipsSL;
            document.getElementById("inputPipsTP").value = entry.pipsTP === undefined ? "" : entry.pipsTP;
            document.getElementById("inputRR").value = entry.rr === undefined ? "" : entry.rr;
            document.getElementById("inputOrden").value = entry.orden || "";
            setTradeRiskValue(entry.riesgo);
            document.getElementById("inputEstado").value = entry.estado || "Sin Activar";
            document.getElementById("inputNotaAntes").value = entry.notaAntes || "";
            document.getElementById("inputNotaDespues").value = entry.notaDespues || "";
            document.getElementById("inputLinkAntes").value = entry.linkAntes || "";
            document.getElementById("inputLinkDespues").value = entry.linkDespues || "";
            document.getElementById("inputResultadoParcial").value = entry.resultadoParcial === undefined ? "" : entry.resultadoParcial;
            document.getElementById("parcialCustomContainer").classList.toggle("hidden", entry.estado !== "Parcial");
            currentUploadedImagesAntes = Array.isArray(entry.imagenesAntes) ? [...entry.imagenesAntes] : [];
            currentUploadedImagesDespues = Array.isArray(entry.imagenesDespues) ? [...entry.imagenesDespues] : [];
            renderImagePreviewsAntes();
            renderImagePreviewsDespues();
            calculatePositionSize();
        }

        async function deleteGlobalMetricEntry(id) {
            const entry = globalMetricsEntries.find(item => Number(item.globalId) === Number(id));
            if (!entry) return;
            if (!confirm("\u00bfEliminar esta copia solo del registro global? La operaci\u00f3n original seguir\u00e1 en su cuenta.")) return;
            globalMetricsEntries = globalMetricsEntries.filter(item => Number(item.globalId) !== Number(id));
            if (entry.sourceKey && !globalMetricsDeletedSourceKeys.includes(entry.sourceKey)) {
                globalMetricsDeletedSourceKeys.push(entry.sourceKey);
            }
            await saveGlobalMetricsStore();
            renderAll();
            showToast("Copia eliminada del registro global");
        }

        async function saveToStorage() {
            const keyTrades = currentMode === 'real' ? STORAGE_KEY_REAL : STORAGE_KEY_BACKTESTING;
            try {
                await dbSet(keyTrades, trades);
                if (currentMode === 'real') {
                    await dbSet(STORAGE_KEY_REAL_ACCOUNTS, realAccounts);
                    await dbSet(STORAGE_KEY_ACCOUNT_GROUPS, accountGroups);
                }
                if (currentMode === 'backtesting') await dbSet(STORAGE_KEY_SESSIONS, backtestSessions);
            } catch (err) { }

            if (currentMode === 'real') {
                try { await syncGlobalMetricsFromTrades(); } catch (err) { console.error(err); }
            }
            
            populatePairDropdowns();
            await autoSaveJSONToFolder();
            if (typeof triggerCloudSave === 'function') triggerCloudSave();
            
            if ((currentMode === 'real' && !activeRealAccountId) || (currentMode === 'backtesting' && !activeSessionId)) {
                renderGroups();
            } else {
                renderAll();
            }
        }

        document.addEventListener('paste', async (e) => {
            const tradeModal = document.getElementById('tradeModal');
            if (tradeModal.classList.contains('hidden')) return;
            const items = (e.clipboardData || e.originalEvent.clipboardData).items;
            let imagePasted = false;
            for (let i = 0; i < items.length; i++) {
                const item = items[i];
                if (item.kind === 'file' && item.type.startsWith('image/')) {
                    const file = item.getAsFile();
                    imagePasted = true;
                    const activeId = document.activeElement ? document.activeElement.id : '';
                    const isDespues = activeId === 'inputNotaDespues' || activeId === 'inputCapturasDespues';
                    const compressed = await compressImage(file);
                    
                    if (isDespues) { currentUploadedImagesDespues.push(compressed); renderImagePreviewsDespues(); showToast("Imagen pegada en DESPUÉS"); } 
                    else { currentUploadedImagesAntes.push(compressed); renderImagePreviewsAntes(); showToast("Imagen pegada en ANTES"); }
                }
            }
            if (imagePasted && (document.activeElement.tagName === 'TEXTAREA' || document.activeElement.tagName === 'INPUT')) e.preventDefault();
        });

        function getAccountGroupAccounts(group) {
            const memberIds = Array.isArray(group?.accountIds) ? group.accountIds.map(String) : [];
            return realAccounts.filter(account => memberIds.includes(String(account.id)));
        }

        function getAccountGroupIconClass(icon) {
            const allowed = [
                "fa-solid fa-layer-group", "fa-solid fa-graduation-cap", "fa-solid fa-award",
                "fa-solid fa-bolt", "fa-solid fa-wallet", "fa-solid fa-building",
                "fa-solid fa-chart-line", "fa-solid fa-rocket"
            ];
            return allowed.includes(icon) ? icon : "fa-solid fa-layer-group";
        }

        function openAccountGroupView(groupId) {
            const group = accountGroups.find(item => String(item.id) === String(groupId));
            if (!group) return;
            activeAccountGroupId = group.id;
            groupBalancesVisible = false;
            document.getElementById("sessions-title").innerHTML = `<i class="${getAccountGroupIconClass(group.icon)} mr-2 text-indigo-300"></i>${escapeGalleryHtml(group.name)}`;
            document.getElementById("btn-back-account-groups").classList.remove("hidden");
            document.getElementById("btn-edit-active-account-group").classList.remove("hidden");
            renderGroups();
        }

        function returnToAccountGroups() {
            activeAccountGroupId = null;
            groupBalancesVisible = false;
            const _stEl = document.getElementById("sessions-title"); if (_stEl) _stEl.textContent = (typeof window.t === "function") ? window.t("nav.mode_real_title","Cuentas Reales") : "Cuentas Reales";
            document.getElementById("btn-back-account-groups").classList.add("hidden");
            document.getElementById("btn-edit-active-account-group").classList.add("hidden");
            renderGroups();
        }

        function editActiveAccountGroup() {
            if (activeAccountGroupId !== null) openAccountGroupModal(activeAccountGroupId);
        }

        function updateGroupBalancesToggleButton() {
            const text = document.getElementById("btn-group-toggle-balances-text");
            const icon = document.getElementById("btn-group-toggle-balances-icon");
            if (text) {
                text.textContent = groupBalancesVisible
                    ? ((typeof window.t === 'function') ? window.t('btn.hide_balances', 'Ocultar balances') : 'Ocultar balances')
                    : ((typeof window.t === 'function') ? window.t('btn.view_balances', 'Ver balances') : 'Ver balances');
            }
            if (icon) icon.className = groupBalancesVisible ? "fa-solid fa-eye-slash" : "fa-solid fa-eye";
        }

        function openActiveGroupBalancesModal() {
            if (activeAccountGroupId === null) return;
            openRealBalanceEntryModal(activeAccountGroupId);
        }

        function toggleGroupBalancesPanel() {
            if (activeAccountGroupId === null) return;
            groupBalancesVisible = !groupBalancesVisible;
            renderGroups();
        }

                function appendAccountCard(grid, item, isBT) {
            const itemTrades = trades.filter(trade => (isBT ? trade.sessionId === item.id : trade.accountId === item.id) && trade.estado !== "Sin Activar");
            const initialBal = isBT ? (item.balance || 10000) : getRealInitialBalance(item);
            const displayedInitialBal = formatCompactBalance(initialBal);
            const effectiveBal = isBT ? null : getAccountEffectiveBalance(item);
            const tradesNetPct = itemTrades.reduce((sum, trade) => sum + getTradeOutcome(trade), 0);
            const ret = isBT ? tradesNetPct : calculateAccountReturnPct(effectiveBal.initial, effectiveBal.balance);
            const displayedActual = effectiveBal ? Number(effectiveBal.balance.toFixed(2)) : null;
            const balanceBaseLabel = effectiveBal ? getBalanceBaseLabel(effectiveBal) : "";
            const balanceTitle = effectiveBal
                ? (!effectiveBal.informed
                    ? ((typeof window.t === "function") ? window.t("card.balance_no_informed_tip") : "Sin Balance Actual: se usa el Balance Inicial como base; incluye las operaciones registradas. No incluye comisiones.")
                    : (effectiveBal.projected
                        ? ((typeof window.t === "function") ? window.t("card.balance_projected_tip") : "Último cierre + operaciones posteriores. No incluye comisiones.")
                        : ((typeof window.t === "function") ? window.t("card.balance_last_close_tip") : "Último cierre informado.")))
                : "";
            const actualBalanceClass = effectiveBal && effectiveBal.informed ? "text-blue-300" : "text-gray-400";

            const retClass = ret > 0 ? "text-emerald-400" : (ret < 0 ? "text-red-400" : "text-gray-400");
            const card = document.createElement("div");
            const accountStage = getAccountStage(item);
            const accountGoalMini = isBT ? "" : buildAccountGoalMiniHtml(item);

            // Tarjeta compacta: 4 por fila, marquesina en hover y balance simplificado
            card.className = "bg-[#161b22] p-3.5 sm:p-4 rounded-xl border border-main shadow relative hover:bg-[#1a2129] transition group flex flex-col";
            card.innerHTML = `
                <div class="flex items-center justify-between gap-2 -mt-0.5 mb-2 min-w-0">
                    <div class="account-name-container relative flex-1 min-w-0 overflow-hidden" title="${escapeGalleryHtml(item.name)}">
                        <h3 class="account-name-text font-bold text-white text-base truncate block whitespace-nowrap">
                            ${escapeGalleryHtml(item.name)}
                        </h3>
                    </div>
                    <div class="relative shrink-0 -mr-1">
                        <button type="button" data-account-action="menu-toggle" title="${isBT ? ((typeof window.t === "function") ? window.t("card.session_settings","Ajustes de sesión") : "Ajustes de sesión") : ((typeof window.t === "function") ? window.t("card.account_settings","Ajustes de cuenta") : "Ajustes de cuenta")}" class="text-gray-400 hover:text-white hover:bg-gray-800/90 rounded-lg transition px-2 py-1 focus:outline-none" aria-haspopup="true" aria-expanded="false">
                            <i class="fa-solid fa-ellipsis-vertical text-sm"></i>
                        </button>
                        <div data-account-menu class="hidden absolute right-0 top-7 w-36 bg-[#161b22] border border-gray-700/80 rounded-xl shadow-2xl py-1 z-30 backdrop-blur-md">
                            <button type="button" data-account-action="edit" class="w-full text-left px-3 py-1.5 text-xs text-gray-300 hover:bg-gray-800 hover:text-blue-400 flex items-center gap-2 transition">
                                <i class="fa-solid fa-pen text-[11px] w-4 text-center"></i> ${(typeof window.t === "function") ? window.t("common.edit","Editar") : "Editar"}
                            </button>
                            <button type="button" data-account-action="delete" class="w-full text-left px-3 py-1.5 text-xs text-gray-300 hover:bg-red-950/60 hover:text-red-400 flex items-center gap-2 transition">
                                <i class="fa-solid fa-trash text-[11px] w-4 text-center text-red-400"></i> ${(typeof window.t === "function") ? window.t("common.delete","Borrar") : "Borrar"}
                            </button>
                        </div>
                    </div>
                </div>
                <div class="grid grid-cols-2 gap-y-1.5 gap-x-2 text-xs sm:text-sm mb-11 pr-0.5">
                    ${isBT ? `<div class="text-gray-400 font-semibold text-left">${(typeof window.t === "function") ? window.t("common.pair","Activo/Par") : "Activo/Par"}:</div><div class="text-white text-right font-medium">${escapeGalleryHtml(item.pair || "-")}</div>` : ""}
                    ${isBT ? `<div class="text-gray-400 font-semibold text-left">${(typeof window.t === "function") ? window.t("card.start","Inicio") : "Inicio"}:</div><div class="text-white text-right font-medium">${item.startDate ? new Date(item.startDate + "T00:00:00").toLocaleDateString("es-AR") : "-"}</div>` : ""}
                    ${isBT ? renderSessionModeRow(item) : ""}
                    <div class="text-gray-400 font-semibold text-left">${(typeof window.t === "function") ? window.t("metrics.initial_balance","Bal. Inicial:") : "Bal. Inicial:"}</div><div class="text-white text-right font-medium" title="$${Number(initialBal).toLocaleString('en-US')}">${displayedInitialBal}</div>
                    ${isBT ? "" : `<div class="text-gray-400 font-semibold text-left">${(typeof window.t === "function") ? window.t("card.effective_bal","Bal. efectivo:") : "Bal. efectivo:"}</div><div class="${actualBalanceClass} text-right font-medium" title="${balanceTitle}">${displayedActual}${balanceBaseLabel ? `<span class="text-[10px] font-normal text-gray-500">${balanceBaseLabel}</span>` : ""}</div>`}
                    <div class="text-gray-400 font-semibold text-left">Return:</div><div class="${retClass} text-right font-bold font-mono">${ret > 0 ? "+" : ""}${ret.toFixed(2)}%</div>
                    ${isBT ? "" : `<div class="text-gray-400 font-semibold text-left">${(typeof window.t === "function") ? window.t("card.stage","Etapa:") : "Etapa:"}</div><div class="text-right"><span class="inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-bold ${ACCOUNT_STAGE_BADGES[accountStage]}"><i class="${ACCOUNT_STAGE_ICONS[accountStage]}"></i>${getAccountStageLabel(accountStage)}</span></div>`}
                    ${accountGoalMini ? `<div class="col-span-2 mt-0.5">${accountGoalMini}</div>` : ""}
                </div>
                ${isBT ? `
                    <div class="absolute bottom-3.5 left-3.5 right-3.5 sm:bottom-4 sm:left-4 sm:right-4 flex gap-2">
                        <button type="button" data-account-action="start" class="flex-1 min-w-0 bg-blue-600 text-white border border-blue-500/50 rounded-lg px-1 py-2 flex items-center justify-center gap-2 hover:bg-blue-500 transition shadow-lg text-[11px] font-bold whitespace-nowrap">
                            <i class="fa-solid fa-play"></i><span>${(typeof window.t === "function") ? window.t("card.start_btn","Empezar") : "Empezar"}</span>
                        </button>
                    </div>
                ` : `
                <div class="absolute bottom-3.5 left-3.5 right-3.5 sm:bottom-4 sm:left-4 sm:right-4 flex gap-2">
                    <button type="button" data-account-action="quick" class="flex-1 min-w-0 bg-gray-800 text-amber-300 border border-amber-900/50 rounded-lg px-1 py-2 flex items-center justify-center gap-1 hover:bg-amber-500 hover:text-black transition shadow-lg text-[11px] font-bold whitespace-nowrap">
                        <i class="fa-solid fa-plus"></i><span>${(typeof window.t === "function") ? window.t("tabs.new_trade","Nueva entrada") : "Nueva entrada"}</span>
                    </button>
                    <button type="button" data-account-action="metrics" class="flex-1 min-w-0 bg-[#112130] text-green-400 hover:bg-green-600 border border-green-900/50 rounded-lg px-1 py-2 flex items-center justify-center gap-1 hover:text-white border transition shadow-lg text-[11px] font-bold whitespace-nowrap">
                        <i class="fa-solid fa-chart-line"></i><span>${(typeof window.t === "function") ? window.t("card.metrics","Métricas") : "Métricas"}</span>
                    </button>
                </div>`}
            `;

            const menuToggle = card.querySelector('[data-account-action="menu-toggle"]');
            const menuDropdown = card.querySelector('[data-account-menu]');

            if (menuToggle && menuDropdown) {
                menuToggle.addEventListener("click", (e) => {
                    e.stopPropagation();
                    document.querySelectorAll('[data-account-menu]').forEach(m => {
                        if (m !== menuDropdown) m.classList.add("hidden");
                    });
                    menuDropdown.classList.toggle("hidden");
                    const isOpen = !menuDropdown.classList.contains("hidden");
                    menuToggle.setAttribute("aria-expanded", String(isOpen));
                });

                document.addEventListener("click", (e) => {
                    if (!menuDropdown.contains(e.target) && e.target !== menuToggle) {
                        menuDropdown.classList.add("hidden");
                        menuToggle.setAttribute("aria-expanded", "false");
                    }
                });
            }

            const editBtn = card.querySelector('[data-account-action="edit"]');
            if (editBtn) {
                editBtn.addEventListener("click", (e) => {
                    e.stopPropagation();
                    if (menuDropdown) menuDropdown.classList.add("hidden");
                    editGroup(item.id);
                });
            }
            const deleteBtn = card.querySelector('[data-account-action="delete"]');
            if (deleteBtn) {
                deleteBtn.addEventListener("click", (e) => {
                    e.stopPropagation();
                    if (menuDropdown) menuDropdown.classList.add("hidden");
                    deleteGroup(item.id);
                });
            }

            const nameContainer = card.querySelector(".account-name-container");
            const nameText = card.querySelector(".account-name-text");
            if (nameContainer && nameText) {
                card.addEventListener("mouseenter", () => {
                    const overflow = nameText.scrollWidth - nameContainer.clientWidth;
                    if (overflow > 4) {
                        nameText.classList.remove("truncate");
                        nameText.style.setProperty("--marquee-dist", `-${overflow + 8}px`);
                        const duration = Math.max(3, overflow / 26);
                        nameText.style.animation = `accountNameMarquee ${duration}s ease-in-out infinite alternate`;
                    }
                });
                card.addEventListener("mouseleave", () => {
                    nameText.style.animation = "none";
                    nameText.style.transform = "none";
                    nameText.classList.add("truncate");
                });
            }
            const quickButton = card.querySelector('[data-account-action="quick"]');
            const metricsButton = card.querySelector('[data-account-action="metrics"]');
            const startButton = card.querySelector('[data-account-action="start"]');
            if (quickButton) quickButton.addEventListener("click", () => quickAddTrade(item.id, item.name));
            if (metricsButton) metricsButton.addEventListener("click", () => enterGroup(item.id));
            if (startButton) startButton.addEventListener("click", () => enterGroup(item.id));
            grid.appendChild(card);
        }

        function appendAccountGroupCard(grid, group) {
            const groupAccounts = getAccountGroupAccounts(group);
            const iconClass = getAccountGroupIconClass(group.icon);
            const previewNames = groupAccounts.length
                ? `${groupAccounts.slice(0, 3).map(account => escapeGalleryHtml(account.name)).join(" · ")}${groupAccounts.length > 3 ? ` · +${groupAccounts.length - 3}` : ""}`
                : ((typeof window.t === "function") ? window.t("card.no_assigned_accounts","Sin cuentas asignadas") : "Sin cuentas asignadas");
            let groupBalanceSummaryHtml = "";
            if (groupAccounts.length) {
                const groupSummary = getGroupBalanceSummary(groupAccounts);
                const pnlTone = groupSummary.pnl > 0 ? "text-emerald-400" : (groupSummary.pnl < 0 ? "text-red-400" : "text-gray-300");
                const pnlText = `${groupSummary.pnl > 0 ? "+" : ""}${formatBalanceHistoryMoney(groupSummary.pnl)} (${groupSummary.pnlPct > 0 ? "+" : ""}${groupSummary.pnlPct.toFixed(2)}%)`;
                const initialChip = groupSummary.usingInitial.length
                    ? `<span class="rounded border border-amber-800 bg-amber-900/30 px-1.5 py-0.5 text-[10px] font-semibold text-amber-300" title="${groupSummary.usingInitial.length} cuenta(s) sin Balance Actual: se usa el Balance Inicial como base">${groupSummary.usingInitial.length} con inicial</span>`
                    : "";
                groupBalanceSummaryHtml = `<div class="mt-3 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs">
                        <span class="font-bold text-white" title="Total proyectado de todas las cuentas; no incluye comisiones">${formatBalanceHistoryMoney(groupSummary.actual)}</span>
                        <span class="${pnlTone} font-semibold" title="P/L proyectado; no incluye comisiones">${pnlText}</span>
                        ${initialChip}
                    </div>`;
            }
            const card = document.createElement("article");
            card.className = "account-group-card focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 rounded-xl";
            card.tabIndex = 0;
            card.setAttribute("role", "button");
            card.setAttribute("aria-label", `Abrir grupo ${group.name}, ${groupAccounts.length} cuentas`);
            card.innerHTML = `
                <div class="account-group-stack account-group-stack-back"></div>
                <div class="account-group-stack"></div>
                <div class="account-group-face bg-[#161b22] rounded-xl border border-indigo-500/50 p-5 shadow-lg flex flex-col justify-between">
                    <div>
                        <div class="flex items-start justify-between gap-3">
                            <div class="flex min-w-0 items-center gap-3">
                                <span class="grid h-11 w-11 shrink-0 place-items-center rounded-xl border border-indigo-400/30 bg-indigo-950/60 text-indigo-300"><i class="${iconClass} text-lg"></i></span>
                                <div class="min-w-0"><h3 class="truncate text-base font-bold text-white">${escapeGalleryHtml(group.name)}</h3><p class="mt-1 text-xs text-indigo-200/80">${groupAccounts.length} ${groupAccounts.length === 1 ? "cuenta" : "cuentas"}</p></div>
                            </div>
                            <div class="flex shrink-0 gap-1">
                                <button type="button" data-group-action="edit" title="Editar grupo" class="rounded-lg p-2 text-gray-400 transition hover:bg-gray-800 hover:text-blue-400"><i class="fa-solid fa-pen"></i></button>
                                <button type="button" data-group-action="delete" title="Borrar grupo" class="rounded-lg p-2 text-gray-400 transition hover:bg-gray-800 hover:text-red-400"><i class="fa-solid fa-trash"></i></button>
                            </div>
                        </div>
                        <p class="mt-4 truncate text-xs text-gray-400">${previewNames}</p>
                        ${groupBalanceSummaryHtml}
                    </div>
                    <div class="mt-5 flex gap-2">
                        <button type="button" data-group-action="open" class="flex-1 rounded-lg border border-main bg-gray-800 px-2 py-2.5 text-xs font-bold text-gray-200 transition hover:bg-gray-700"><i class="fa-solid fa-folder-open mr-1.5"></i>${(typeof window.t === "function") ? window.t("card.view_accounts","Ver cuentas") : "Ver cuentas"}</button>
                        <button type="button" data-group-action="trade" ${groupAccounts.length ? "" : "disabled"} class="flex-1 rounded-lg border border-purple-800/70 bg-purple-950/60 px-2 py-2.5 text-xs font-bold text-purple-200 transition hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-40"><i class="fa-solid fa-layer-group mr-1.5"></i>${(typeof window.t === "function") ? window.t("tabs.global_trade","Entrada múltiple") : "Entrada múltiple"}</button>
                    </div>
                </div>`;
            card.addEventListener("click", () => openAccountGroupView(group.id));
            card.addEventListener("keydown", event => {
                if (event.target === card && (event.key === "Enter" || event.key === " ")) {
                    event.preventDefault();
                    openAccountGroupView(group.id);
                }
            });
            card.querySelectorAll("[data-group-action]").forEach(button => button.addEventListener("click", event => {
                event.stopPropagation();
                const action = button.dataset.groupAction;
                if (action === "edit") openAccountGroupModal(group.id);
                if (action === "delete") deleteAccountGroup(group.id);
                if (action === "open") openAccountGroupView(group.id);
                if (action === "trade") openGlobalTradeModal(group.id);
            }));
            grid.appendChild(card);
        }

        function renderGroups() {
            const grid = document.getElementById("sessions-grid");
            grid.innerHTML = "";
            grid.classList.remove("hidden");
            updateLatestMultiEntryButton();
            updateBalanceHistoryTabVisibility();
            const globalTradeButton = document.getElementById("btn-global-trade");
            const globalMetricsButton = document.getElementById("btn-global-metrics");
            const hideGlobalButtons = currentMode === "backtesting" || activeAccountGroupId !== null;
            if (globalTradeButton) globalTradeButton.classList.toggle("hidden", hideGlobalButtons);
            if (globalMetricsButton) globalMetricsButton.classList.toggle("hidden", hideGlobalButtons);
            const isBT = currentMode === "backtesting";
            const backButton = document.getElementById("btn-back-account-groups");
            const editActiveGroupButton = document.getElementById("btn-edit-active-account-group");
            const groupLoadButton = document.getElementById("btn-group-load-balances");
            const groupToggleButton = document.getElementById("btn-group-toggle-balances");
            const summaryPanel = document.getElementById("group-summary-panel");
            if (groupLoadButton) groupLoadButton.classList.add("hidden");
            if (groupToggleButton) groupToggleButton.classList.add("hidden");
            if (summaryPanel) {
                summaryPanel.classList.add("hidden");
                summaryPanel.innerHTML = "";
            }
            if (groupBalanceChartInstance) {
                groupBalanceChartInstance.destroy();
                groupBalanceChartInstance = null;
            }

            if (isBT) {
                activeAccountGroupId = null;
                backButton.classList.add("hidden");
                editActiveGroupButton.classList.add("hidden");
                if (!backtestSessions.length) {
                    grid.innerHTML = `<div class="col-span-full rounded-xl border border-main bg-[#161b22] py-12 text-center text-gray-500 shadow"><i class="fa-regular fa-folder-open mb-3 block text-4xl text-gray-600"></i>No hay sesiones creadas.</div>`;
                    return;
                }
                [...backtestSessions].sort((a, b) => b.id - a.id).forEach(item => appendAccountCard(grid, item, true));
                return;
            }

            const activeGroup = activeAccountGroupId === null ? null : accountGroups.find(group => String(group.id) === String(activeAccountGroupId));
            if (activeAccountGroupId !== null && !activeGroup) activeAccountGroupId = null;
            if (activeGroup) {
                document.getElementById("sessions-title").innerHTML = `<i class="${getAccountGroupIconClass(activeGroup.icon)} mr-2 text-indigo-300"></i>${escapeGalleryHtml(activeGroup.name)}`;
                backButton.classList.remove("hidden");
                editActiveGroupButton.classList.remove("hidden");
                const groupAccounts = getAccountGroupAccounts(activeGroup).sort((a, b) => b.id - a.id);
                if (!groupAccounts.length) {
                    grid.innerHTML = `<div class="col-span-full rounded-xl border border-main bg-[#161b22] p-8 text-center text-gray-400"><i class="fa-regular fa-folder-open mb-3 block text-3xl text-gray-500"></i>Este grupo aún no tiene cuentas.<br><span class="mt-1 block text-xs text-gray-500">Edita el grupo para agregar cuentas.</span></div>`;
                    return;
                }
                if (groupLoadButton) groupLoadButton.classList.remove("hidden");
                if (groupToggleButton) groupToggleButton.classList.remove("hidden");
                updateGroupBalancesToggleButton();
                if (groupBalancesVisible) {
                    if (summaryPanel) {
                        summaryPanel.classList.remove("hidden");
                        renderGroupSummaryPanel(activeGroup, groupAccounts);
                    }
                    grid.classList.add("hidden");
                    return;
                }
                groupAccounts.forEach(account => appendAccountCard(grid, account, false));
                return;
            }

            document.getElementById("sessions-title").textContent = (typeof window.t === 'function') ? window.t('nav.mode_real_title', 'Cuentas Reales') : "Cuentas Reales";
            backButton.classList.add("hidden");
            editActiveGroupButton.classList.add("hidden");
            const sortedGroups = [...accountGroups].sort((a, b) => Number(b.id) - Number(a.id));
            sortedGroups.forEach(group => appendAccountGroupCard(grid, group));

            const groupedIds = new Set(accountGroups.flatMap(group => Array.isArray(group.accountIds) ? group.accountIds.map(String) : []));
            const ungroupedAccounts = realAccounts.filter(account => !groupedIds.has(String(account.id))).sort((a, b) => b.id - a.id);
            ungroupedAccounts.forEach(account => appendAccountCard(grid, account, false));

            if (!accountGroups.length && !realAccounts.length) {
                const noAccountsMsg = (typeof window.t === "function") ? window.t("card.no_accounts", "No hay cuentas creadas. Puedes crear una cuenta o un grupo.") : "No hay cuentas creadas. Puedes crear una cuenta o un grupo.";
                grid.innerHTML = `<div class="col-span-full rounded-xl border border-main bg-[#161b22] py-12 text-center text-gray-500 shadow"><i class="fa-regular fa-folder-open mb-3 block text-4xl text-gray-600"></i>${noAccountsMsg}</div>`;
            }
        }
        function renderAccountGroupAccountPicker(selectedIds = []) {
            const container = document.getElementById("accountGroupAccountList");
            const selected = new Set(selectedIds.map(String));
            container.innerHTML = "";
            if (!realAccounts.length) {
                const createAccountsHint = (typeof window.t === "function") ? window.t("groups.create_accounts_hint", "Crea cuentas reales para agregarlas a este grupo.") : "Crea cuentas reales para agregarlas a este grupo.";
                container.innerHTML = `<p class="p-3 text-xs text-gray-500">${createAccountsHint}</p>`;
                updateAccountGroupSelectionCount();
                return;
            }

            [...realAccounts].sort((a, b) => String(a.name).localeCompare(String(b.name), "es")).forEach(account => {
                const label = document.createElement("label");
                label.className = "flex cursor-pointer items-center gap-2 rounded-lg px-2.5 py-2 text-sm text-gray-200 transition hover:bg-gray-800";
                const checkbox = document.createElement("input");
                checkbox.type = "checkbox";
                checkbox.value = String(account.id);
                checkbox.checked = selected.has(String(account.id));
                checkbox.className = "h-4 w-4 accent-indigo-500";
                checkbox.addEventListener("change", updateAccountGroupSelectionCount);
                const name = document.createElement("span");
                name.className = "min-w-0 flex-1 truncate";
                name.textContent = account.name || "Cuenta sin nombre";
                const balance = document.createElement("span");
                balance.className = "shrink-0 text-[10px] text-gray-500";
                balance.textContent = `$${Number(account.balance) || 0}`;
                label.append(checkbox, name, balance);
                container.appendChild(label);
            });
            updateAccountGroupSelectionCount();
        }

        function updateAccountGroupSelectionCount() {
            const selectedCount = document.querySelectorAll("#accountGroupAccountList input[type='checkbox']:checked").length;
            document.getElementById("accountGroupSelectionCount").textContent = `${selectedCount} ${selectedCount === 1 ? "cuenta" : "cuentas"}`;
        }

        function openAccountGroupModal(groupId = null) {
            if (checkExpiredLockdownBlock()) return;
            const group = groupId === null ? null : accountGroups.find(item => String(item.id) === String(groupId));
            if (groupId !== null && !group) return;
            editingAccountGroupId = group ? group.id : null;
            document.getElementById("accountGroupForm").reset();
            document.getElementById("inputAccountGroupId").value = group ? group.id : "";
            document.getElementById("inputAccountGroupName").value = group?.name || "";
            document.getElementById("inputAccountGroupIcon").value = getAccountGroupIconClass(group?.icon);
            document.getElementById("accountGroupModalTitle").innerHTML = `<i class="fa-solid fa-layer-group text-indigo-400 mr-2"></i>${group ? "Editar grupo de cuentas" : "Nuevo grupo de cuentas"}`;
            renderAccountGroupAccountPicker(group?.accountIds || []);
            document.getElementById("accountGroupModal").classList.remove("hidden");
        }

        function closeAccountGroupModal() {
            document.getElementById("accountGroupModal").classList.add("hidden");
            editingAccountGroupId = null;
        }

        async function saveAccountGroup(event) {
            event.preventDefault();
            if (checkExpiredLockdownBlock()) return;
            const idInput = document.getElementById("inputAccountGroupId").value;
            const isEdit = idInput !== "";
            const id = isEdit ? editingAccountGroupId : Date.now();
            const selectedAccountIds = [...document.querySelectorAll("#accountGroupAccountList input[type='checkbox']:checked")]
                .map(input => realAccounts.find(account => String(account.id) === input.value)?.id)
                .filter(accountId => accountId !== undefined);
            const existingIndex = accountGroups.findIndex(group => String(group.id) === String(id));
            const existing = existingIndex >= 0 ? accountGroups[existingIndex] : null;
            const savedGroup = {
                ...(existing || {}),
                id,
                name: document.getElementById("inputAccountGroupName").value.trim(),
                icon: getAccountGroupIconClass(document.getElementById("inputAccountGroupIcon").value),
                accountIds: [...new Set(selectedAccountIds.map(String))]
                    .map(accountId => realAccounts.find(account => String(account.id) === accountId)?.id)
                    .filter(accountId => accountId !== undefined),
                date: existing?.date || new Date().toLocaleString("es-ES")
            };
            if (existingIndex >= 0) accountGroups[existingIndex] = savedGroup;
            else accountGroups.push(savedGroup);

            await saveToStorage();
            closeAccountGroupModal();
            renderGroups();
            showToast(isEdit ? "Grupo actualizado" : "Grupo creado");
        }

        async function deleteAccountGroup(groupId) {
            if (checkExpiredLockdownBlock()) return;
            const group = accountGroups.find(item => String(item.id) === String(groupId));
            if (!group) return;
            if (!confirm(window.i18n && window.i18n.getLanguage() === "en" ? `Delete group "${group.name}"? Accounts and their trades will be preserved.` : `¿Eliminar el grupo "${group.name}"? Las cuentas y sus operaciones se conservarán.`)) return;
            accountGroups = accountGroups.filter(item => String(item.id) !== String(groupId));
            if (String(activeAccountGroupId) === String(groupId)) activeAccountGroupId = null;
            if (typeof deleteFromCloud === "function") deleteFromCloud("group", groupId);
            await saveToStorage();
            renderGroups();
            showToast("Grupo eliminado; las cuentas se conservaron");
        }

        function openSessionModal() {
            if (checkExpiredLockdownBlock()) return;
            document.getElementById("sessionForm").reset();
            document.getElementById("inputIdSession").value = "";
            document.getElementById("inputSessionBalanceActual").value = "";
            document.getElementById("sessionActualBalanceContainer").classList.toggle("hidden", currentMode === "backtesting");
            const btn = document.getElementById("btn-submit-session");
            const sessionPairInput = document.getElementById("inputSessionPair");
            const sessionStartDateInput = document.getElementById("inputSessionStartDate");
            btn.textContent = (typeof window.t === "function") ? window.t("modal_session.btn_create", "Crear") : "Crear";
            btn.setAttribute("data-i18n", "modal_session.btn_create");
            
            if (currentMode === 'real') {
                document.getElementById("modalSessionTitle").textContent = (typeof window.t === "function") ? window.t("modal_session.title_new_real","Crear Nueva Cuenta") : "Crear Nueva Cuenta";
                document.getElementById("inputSessionBalance").value = 100000;
                document.getElementById("inputSessionBalanceActual").value = "";
                document.getElementById("sessionPairContainer").classList.add("hidden");
                sessionPairInput.required = false;
                document.getElementById("sessionStartDateContainer").classList.add("hidden");
                sessionStartDateInput.required = false;
                document.getElementById("sessionModeContainer").classList.add("hidden");
                document.getElementById("accountStageContainer").classList.remove("hidden");
                fillAccountStageForm(null);
                btn.className = "bg-green-600 hover:bg-green-500 text-white px-5 py-2.5 rounded-lg text-sm font-semibold transition shadow-lg";
            } else {
                document.getElementById("accountStageContainer").classList.add("hidden");
                document.getElementById("sessionModeContainer").classList.remove("hidden");
                fillFondeoForm(null);
                document.getElementById("modalSessionTitle").textContent = (typeof window.t === "function") ? window.t("modal_session.title_new_bt","Crear Sesión de Backtest") : "Crear Sesión de Backtest";
                document.getElementById("inputSessionBalance").value = 10000;
                document.getElementById("sessionPairContainer").classList.remove("hidden");
                sessionPairInput.required = true;
                populateSessionPairDropdown();
                document.getElementById("sessionStartDateContainer").classList.remove("hidden");
                sessionStartDateInput.required = true;
                btn.className = "bg-blue-600 hover:bg-blue-500 text-white px-5 py-2.5 rounded-lg text-sm font-semibold transition shadow-lg";
            }
            document.getElementById("sessionModal").classList.remove("hidden");
        }

        function editGroup(id) {
            const isBT = currentMode === 'backtesting';
            const list = isBT ? backtestSessions : realAccounts;
            const item = list.find(x => x.id === id);
            if(!item) return;

            document.getElementById("sessionForm").reset();
            document.getElementById("inputIdSession").value = item.id;
            document.getElementById("inputSessionName").value = item.name;
            if (isBT) populateSessionPairDropdown(item.pair || '');
            document.getElementById("inputSessionStartDate").value = item.startDate || '';
            document.getElementById("inputSessionBalance").value = item.balance || (isBT ? 10000 : 100000);
            const editActualBal = isBT ? null : parseOptionalBalance(item.balanceActual);
            document.getElementById("inputSessionBalanceActual").value = editActualBal !== null ? editActualBal : '';
            document.getElementById("sessionActualBalanceContainer").classList.toggle("hidden", isBT);
            
            document.getElementById("modalSessionTitle").textContent = isBT ? ((typeof window.t === "function") ? window.t("modal_session.title_edit_bt","Editar Sesión") : "Editar Sesión") : ((typeof window.t === "function") ? window.t("modal_session.title_edit_real","Editar Cuenta") : "Editar Cuenta");
            if (isBT) {
                document.getElementById("sessionPairContainer").classList.remove("hidden");
                document.getElementById("inputSessionPair").required = true;
                document.getElementById("sessionStartDateContainer").classList.remove("hidden");
                document.getElementById("inputSessionStartDate").required = true;
                const sessionHasTrades = trades.some(trade => String(trade.sessionId) === String(item.id));
                document.getElementById("inputSessionPair").disabled = sessionHasTrades;
                document.getElementById("sessionModeContainer").classList.remove("hidden");
                document.getElementById("accountStageContainer").classList.add("hidden");
                fillFondeoForm(item);
            } else {
                document.getElementById("sessionPairContainer").classList.add("hidden");
                document.getElementById("inputSessionPair").required = false;
                document.getElementById("sessionStartDateContainer").classList.add("hidden");
                document.getElementById("inputSessionStartDate").required = false;
                document.getElementById("sessionModeContainer").classList.add("hidden");
                document.getElementById("accountStageContainer").classList.remove("hidden");
                fillAccountStageForm(item);
            }

            const btn = document.getElementById("btn-submit-session");
            btn.textContent = (typeof window.t === "function") ? window.t("modal_session.btn_save","Guardar Cambios") : "Guardar Cambios";
            btn.setAttribute("data-i18n", "modal_session.btn_save");
            btn.className = isBT ? "bg-blue-600 hover:bg-blue-500 text-white px-5 py-2.5 rounded-lg text-sm font-semibold transition shadow-lg" : "bg-green-600 hover:bg-green-500 text-white px-5 py-2.5 rounded-lg text-sm font-semibold transition shadow-lg";
            
            document.getElementById("sessionModal").classList.remove("hidden");
        }

        function closeSessionModal() { document.getElementById("sessionModal").classList.add("hidden"); }
        
        async function saveSession(e) {
            e.preventDefault();
            if (checkExpiredLockdownBlock()) return;
            const idVal = document.getElementById("inputIdSession").value;
            const isEdit = idVal !== "";
            const id = isEdit ? parseInt(idVal) : Date.now();
            
            const balAct = currentMode === 'real' ? parseOptionalBalance(document.getElementById("inputSessionBalanceActual").value) : null;
            const balInitRaw = parseFloat(document.getElementById("inputSessionBalance").value);
            if (currentMode === 'real' && !(balInitRaw > 0)) {
                showToast("El Balance Inicial debe ser mayor a 0");
                return;
            }

            const newItem = {
                id: id,
                name: document.getElementById("inputSessionName").value,
                pair: currentMode === 'backtesting' ? document.getElementById("inputSessionPair").value.toUpperCase() : '',
                startDate: currentMode === 'backtesting' ? document.getElementById("inputSessionStartDate").value : null,
                balance: currentMode === 'real' ? balInitRaw : (balInitRaw || 10000),
                balanceActual: balAct,
                date: isEdit ? (currentMode === 'real' ? realAccounts.find(x=>x.id==id).date : backtestSessions.find(x=>x.id==id).date) : new Date().toLocaleString('es-ES')
            };
            let mt5MappingChanged = false;
            if (currentMode === 'backtesting') applyFondeoFormToSession(newItem, isEdit ? backtestSessions.find(x => x.id === id) : null);

            if (currentMode === 'real') {
                const existingAccount = isEdit ? realAccounts.find(x => x.id === id) : null;
                const previousActual = existingAccount ? parseOptionalBalance(existingAccount.balanceActual) : null;
                const actualChanged = balAct !== previousActual;
                const now = new Date();
                const previousBaseAt = existingAccount && parseBalanceTimestamp(existingAccount.balanceActualAt) !== null
                    ? existingAccount.balanceActualAt
                    : null;
                newItem.balanceActualAt = balAct === null
                    ? null
                    : ((!actualChanged && previousBaseAt) ? previousBaseAt : now.toISOString());
                const stageForm = readAccountStageForm(existingAccount);
                newItem.stage = stageForm.stage;
                newItem.goal = stageForm.goal;
                newItem.mt5Login = stageForm.mt5Login;
                mt5MappingChanged = existingAccount ? String(existingAccount.mt5Login || "") !== String(stageForm.mt5Login || "") : true;
                newItem.withdrawals = getAccountWithdrawals(existingAccount);
                if(isEdit) {
                    const idx = realAccounts.findIndex(x => x.id === id);
                    if(idx !== -1) realAccounts[idx] = newItem;
                } else {
                    realAccounts.push(newItem);
                }
                // Captura automática: al crear la cuenta (con o sin Balance Actual) y al cambiarlo en la edición.
                if (!isEdit || (actualChanged && balAct !== null)) {
                    const snapshotBalance = balAct !== null ? balAct : getRealInitialBalance(newItem);
                    try {
                        const snapshot = await appendBalanceSnapshot(newItem.id, snapshotBalance, now);
                        if (snapshot && balAct !== null) {
                            const idx = realAccounts.findIndex(x => x.id === id);
                            if (idx !== -1) realAccounts[idx] = { ...realAccounts[idx], balanceActualAt: snapshot.recordedAt };
                        }
                    } catch (error) {
                        console.error("No se pudo registrar la captura automática de la cuenta", error);
                    }
                }
            } else {
                if(isEdit) {
                    const idx = backtestSessions.findIndex(x => x.id === id);
                    if(idx !== -1) backtestSessions[idx] = newItem;
                } else {
                    backtestSessions.push(newItem);
                }
                monthlyCalendarSessionContextId = null;
                dailyCalendarSessionContextId = null;
            }
            
            await saveToStorage();
            renderGroups();
            if ((currentMode === 'real' && activeRealAccountId) || (currentMode === 'backtesting' && activeSessionId)) {
                renderAll();
            }
            closeSessionModal(); 
            showToast(currentMode === 'real' ? (isEdit ? "Cuenta actualizada" : "Cuenta creada") : (isEdit ? "Sesión actualizada" : "Sesión creada"));
            if (mt5MappingChanged) await mt5ProcessInboxPersisted();
        }
        
        async function deleteGroup(id) {
            if(confirm(window.i18n && window.i18n.getLanguage() === "en" ? `Are you sure you want to delete this ${currentMode==='real'?'account':'session'} and all its trades?` : `¿Seguro de eliminar esta ${currentMode==='real'?'cuenta':'sesión'} y todas sus operaciones?`)) {
                if(currentMode === 'real') {
                    realAccounts = realAccounts.filter(s => s.id !== id);
                    trades = trades.filter(t => t.accountId !== id);
                    accountGroups = accountGroups.map(group => ({
                        ...group,
                        accountIds: (Array.isArray(group.accountIds) ? group.accountIds : []).filter(accountId => String(accountId) !== String(id))
                    }));
                    // Eliminación en cascada de los registros de balance de la cuenta eliminada
                    let removedSnapIds = [];
                    realBalanceHistory = (Array.isArray(realBalanceHistory) ? realBalanceHistory : []).map(snapshot => ({
                        ...snapshot,
                        accounts: (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).filter(acc => String(acc.accountId) !== String(id))
                    })).filter(snapshot => {
                        if (!snapshot.accounts || snapshot.accounts.length === 0) {
                            if (snapshot.id) removedSnapIds.push(snapshot.id);
                            return false;
                        }
                        return true;
                    });
                    await dbSet(STORAGE_KEY_REAL_BALANCE_HISTORY, realBalanceHistory);
                    removedSnapIds.forEach(snapId => {
                        if (typeof deleteFromCloud === "function") deleteFromCloud("snapshot", snapId);
                    });
                    if (typeof deleteFromCloud === "function") deleteFromCloud("account", id);
                } else {
                    backtestSessions = backtestSessions.filter(s => s.id !== id);
                    trades = trades.filter(t => t.sessionId !== id);
                    if (typeof deleteFromCloud === "function") deleteFromCloud("session", id);
                }
                await saveToStorage();
                renderGroups();
            }
        }
        
        function enterGroup(id) {
            setGlobalMetricsView(false);
            if (currentMode === 'real') {
                activeRealAccountId = id;
                dailyCalendarRealAccountContextId = null;
            } else {
                activeSessionId = id;
                fondeoDashboardPhaseFilter = "current";
                monthlyCalendarSessionContextId = null;
                dailyCalendarSessionContextId = null;
            }
            populatePairDropdowns();

            document.getElementById('tab-btn-dashboard').classList.remove('hidden');
            document.getElementById('tab-btn-journal').classList.remove('hidden');
            document.getElementById('tab-btn-gallery').classList.remove('hidden');
            document.getElementById('tab-btn-monthly').classList.remove('hidden');
            document.getElementById('tab-btn-calendar').classList.remove('hidden');
            updateGoalsTabVisibility();
            const btnTrade = document.getElementById('btn-new-trade');
            const btnTradeWrap = document.getElementById('btn-new-trade-wrap');
            if (btnTrade) btnTrade.style.display = 'inline-flex';
            if (btnTradeWrap) btnTradeWrap.style.display = 'block';
            
            const list = currentMode === 'real' ? realAccounts : backtestSessions;
            const item = list.find(x => x.id === id);
            
            if (item) {
                if(item.pair && currentMode !== 'real') document.getElementById('inputPar').value = item.pair;
                document.getElementById('dashboardBalance').value = currentMode === 'real' ? getRealInitialBalance(item) : (item.balance || 10000);
                const enterActualBal = currentMode === 'real' ? parseOptionalBalance(item.balanceActual) : null;
                document.getElementById('dashboardBalanceActual').value = enterActualBal !== null ? enterActualBal : '';
                
                const badge = document.getElementById('active-account-badge');
                if (badge) badge.classList.remove('hidden');
                updateActiveAccountBadgeName(item.name);
            }

            onDashboardPeriodTypeChange();
            onJournalPeriodTypeChange();
            renderAll(); 
            switchTab('dashboard');
        }

        function clearEditReplicatedContext() {
            editReplicatedSourceId = null;
            editReplicatedMembers = [];
            editReplicatedSelectedIds = [];
            editReplicatedSelectionConfirmed = true;
            document.getElementById("editReplicatedAlert").classList.add("hidden");
            document.getElementById("editReplicatedPanel").classList.add("hidden");
            document.getElementById("editReplicatedList").innerHTML = "";
        }

        function getLatestMultiEntryGroup() {
            const trackedTrades = trades.filter(trade => trade.multiEntryId && trade.multiEntryCreatedAt !== undefined && trade.multiEntryCreatedAt !== null && Number.isFinite(Number(trade.multiEntryCreatedAt)));
            if (!trackedTrades.length) return null;

            const latestTrade = trackedTrades.reduce((latest, trade) => Number(trade.multiEntryCreatedAt) > Number(latest.multiEntryCreatedAt) ? trade : latest, trackedTrades[0]);
            const members = trades.filter(trade => trade.multiEntryId === latestTrade.multiEntryId);
            return {
                id: latestTrade.multiEntryId,
                members,
                completed: members.length > 0 && members.every(trade => trade.multiEntryEditCompleted === true)
            };
        }

        function updateLatestMultiEntryButton() {
            const button = document.getElementById("btn-edit-latest-multi");
            if (!button) return;
            const latestGroup = getLatestMultiEntryGroup();
            const shouldShow = currentMode === "real" && activeAccountGroupId === null && latestGroup && latestGroup.members.length > 0 && !latestGroup.completed;
            button.classList.toggle("hidden", !shouldShow);
        }

        function editLatestMultiEntry() {
            const latestGroup = getLatestMultiEntryGroup();
            if (currentMode !== "real" || !latestGroup || latestGroup.completed || latestGroup.members.length === 0) {
                updateLatestMultiEntryButton();
                return;
            }

            const sourceTrade = latestGroup.members.find(trade => String(trade.accountId) === String(activeRealAccountId)) || latestGroup.members[0];
            openTradeModal(sourceTrade.id, latestGroup.id);
        }

        function getEditMatchSignature(trade) {
            const numericValue = value => {
                if (value === undefined || value === null || value === "") return "";
                const parsed = Number(value);
                return Number.isFinite(parsed) ? parsed : String(value);
            };
            const beforeImages = (Array.isArray(trade.imagenesAntes) ? trade.imagenesAntes : []).map(source => {
                const image = String(source || "");
                return `${image.length}:${image.slice(0, 48)}:${image.slice(-48)}`;
            });
            return JSON.stringify([
                trade.fecha || "", trade.hora || "", (trade.par || "").toUpperCase(),
                trade.sesion || "", trade.tendencia || "", numericValue(trade.pipsSL),
                numericValue(trade.pipsTP), numericValue(trade.rr), trade.orden || "",
                numericValue(trade.riesgo), trade.notaAntes || "", trade.linkAntes || "", beforeImages
            ]);
        }

        function getEditReplicatedMembers(sourceTrade) {
            const sourceGroupId = currentMode === "real" ? sourceTrade.accountId : sourceTrade.sessionId;
            if (sourceGroupId === undefined || sourceGroupId === null) return [sourceTrade];

            const signature = getEditMatchSignature(sourceTrade);
            const candidates = trades.filter(candidate => {
                const candidateGroupId = currentMode === "real" ? candidate.accountId : candidate.sessionId;
                if (candidateGroupId === undefined || candidateGroupId === null) return false;
                const belongsToMode = currentMode === "real" ? candidate.accountId != null : candidate.sessionId != null;
                if (!belongsToMode) return false;

                const isSource = String(candidate.id) === String(sourceTrade.id);
                if (isSource) return true;
                if (String(candidateGroupId) === String(sourceGroupId)) return false;

                if (sourceTrade.multiEntryId !== undefined && sourceTrade.multiEntryId !== null) {
                    return candidate.multiEntryId === sourceTrade.multiEntryId;
                }
                return getEditMatchSignature(candidate) === signature;
            });

            const groups = currentMode === "real" ? realAccounts : backtestSessions;
            candidates.sort((a, b) => {
                const aId = currentMode === "real" ? a.accountId : a.sessionId;
                const bId = currentMode === "real" ? b.accountId : b.sessionId;
                return groups.findIndex(group => String(group.id) === String(aId)) - groups.findIndex(group => String(group.id) === String(bId));
            });
            return candidates;
        }

        function renderEditReplicatedSelector() {
            const container = document.getElementById("editReplicatedList");
            container.innerHTML = "";
            const groups = currentMode === "real" ? realAccounts : backtestSessions;

            editReplicatedMembers.forEach(trade => {
                const tradeId = String(trade.id);
                const isSource = tradeId === editReplicatedSourceId;
                const groupId = currentMode === "real" ? trade.accountId : trade.sessionId;
                const group = groups.find(item => String(item.id) === String(groupId));
                const label = document.createElement("label");
                label.className = "flex items-center gap-2 rounded px-2 py-1.5 text-gray-200" + (isSource ? " opacity-70" : " cursor-pointer hover:bg-gray-800");

                const checkbox = document.createElement("input");
                checkbox.type = "checkbox";
                checkbox.checked = editReplicatedSelectedIds.includes(tradeId);
                checkbox.disabled = isSource;
                checkbox.className = "h-4 w-4 accent-indigo-500";
                checkbox.addEventListener("change", () => {
                    if (checkbox.checked) {
                        if (!editReplicatedSelectedIds.includes(tradeId)) editReplicatedSelectedIds.push(tradeId);
                    } else {
                        editReplicatedSelectedIds = editReplicatedSelectedIds.filter(id => id !== tradeId);
                    }
                    editReplicatedSelectionConfirmed = false;
                    updateEditReplicatedSummary();
                });

                const description = document.createElement("span");
                description.className = "min-w-0 flex-1 truncate";
                const groupLabel = currentMode === "real" ? "Cuenta" : "Sesión";
                description.textContent = isSource
                    ? `Esta entrada · ${groupLabel}: ${group?.name || "sin nombre"}`
                    : `${groupLabel}: ${group?.name || "sin nombre"} · ${trade.fecha || ""} ${trade.hora || ""}`;
                label.append(checkbox, description);
                container.appendChild(label);
            });
        }

        function updateEditReplicatedSummary() {
            const extraTotal = Math.max(0, editReplicatedMembers.length - 1);
            const selectedExtra = editReplicatedSelectedIds.filter(id => id !== editReplicatedSourceId).length;
            let message = `Hay ${extraTotal} ${extraTotal === 1 ? "copia vinculada" : "copias vinculadas"}. Puedes aplicar también el resultado y el análisis posterior.`;
            if (!editReplicatedSelectionConfirmed) message += " Confirma la selección antes de guardar.";
            document.getElementById("editReplicatedAlertText").textContent = message;
            const selectorOpen = !document.getElementById("editReplicatedPanel").classList.contains("hidden");
            document.getElementById("editReplicatedToggleButton").textContent = `${selectorOpen ? "Cerrar lista" : "Elegir copias"} (${selectedExtra}/${extraTotal})`;
            const selectedCount = editReplicatedSelectedIds.length;
            document.getElementById("editReplicatedSelectionCount").textContent = `${selectedCount} ${selectedCount === 1 ? "operación seleccionada" : "operaciones seleccionadas"}`;
        }

        function toggleEditReplicatedSelector() {
            const panel = document.getElementById("editReplicatedPanel");
            const opening = panel.classList.contains("hidden");
            if (opening) renderEditReplicatedSelector();
            panel.classList.toggle("hidden", !opening);
            updateEditReplicatedSummary();
        }

        function selectEditReplicatedCopies(shouldSelect) {
            editReplicatedSelectedIds = shouldSelect
                ? editReplicatedMembers.map(trade => String(trade.id))
                : [editReplicatedSourceId];
            editReplicatedSelectionConfirmed = false;
            renderEditReplicatedSelector();
            updateEditReplicatedSummary();
        }

        function acceptEditReplicatedSelection() {
            editReplicatedSelectionConfirmed = true;
            document.getElementById("editReplicatedPanel").classList.add("hidden");
            updateEditReplicatedSummary();
        }

        function getMarketMinutes(timeZone, date = new Date()) {
            const parts = new Intl.DateTimeFormat("en-GB", {
                timeZone,
                hour: "2-digit",
                minute: "2-digit",
                hourCycle: "h23"
            }).formatToParts(date);
            const hour = Number(parts.find(part => part.type === "hour")?.value);
            const minute = Number(parts.find(part => part.type === "minute")?.value);
            return hour * 60 + minute;
        }

        function getSuggestedRealSession(date = new Date()) {
            try {
                const newYork = getMarketMinutes("America/New_York", date);
                const london = getMarketMinutes("Europe/London", date);

                if (newYork >= 8 * 60 && newYork < 17 * 60) return "New York";
                if (newYork >= 7 * 60 && newYork < 8 * 60) return "Pre New York";
                if (london >= 8 * 60 && london < 16 * 60) return "Londres";
                if (london >= 7 * 60 && london < 8 * 60) return "Pre Londres";
                return "Asia";
            } catch (error) {
                // Respaldo sin Intl: usamos UTC con desplazamientos fijos para que el resultado
                // no dependa de la zona horaria del equipo (NY ≈ UTC-4, Londres ≈ UTC-1).
                const utcMinutes = date.getUTCHours() * 60 + date.getUTCMinutes();
                const newYork = (utcMinutes - 4 * 60 + 1440) % 1440;
                const london = (utcMinutes - 1 * 60 + 1440) % 1440;
                if (newYork >= 8 * 60 && newYork < 17 * 60) return "New York";
                if (newYork >= 7 * 60 && newYork < 8 * 60) return "Pre New York";
                if (london >= 8 * 60 && london < 16 * 60) return "Londres";
                if (london >= 7 * 60 && london < 8 * 60) return "Pre Londres";
                return "Asia";
            }
        }

        // Normalización canónica de nombres de sesiones (ej: NY -> New York, London -> Londres)
        function normalizeSessionName(session) {
            if (!session || typeof session !== "string") return session || "";
            const s = session.trim();
            const lower = s.toLowerCase();
            if (lower === "ny" || lower === "new york" || lower === "newyork") return "New York";
            if (lower === "london" || lower === "londres") return "Londres";
            if (lower === "pre london" || lower === "pre londres" || lower === "pre-london" || lower === "pre-londres") return "Pre Londres";
            if (lower === "pre ny" || lower === "pre new york" || lower === "pre-ny" || lower === "pre-new york" || lower === "prenewyork") return "Pre New York";
            if (lower === "asia" || lower === "asian" || lower === "asiatica") return "Asia";
            return s;
        }

        // Migración de registros históricos para unificar nombres de sesiones en memoria y storage
        async function migrateLegacySessionNames() {
            let changedCurrent = false;
            if (Array.isArray(trades) && trades.length) {
                trades.forEach(t => {
                    if (t.sesion) {
                        const normalized = normalizeSessionName(t.sesion);
                        if (normalized !== t.sesion) {
                            t.sesion = normalized;
                            changedCurrent = true;
                        }
                    }
                });
            }

            if (changedCurrent) {
                const keyTrades = currentMode === 'real' ? STORAGE_KEY_REAL : STORAGE_KEY_BACKTESTING;
                try {
                    await dbSet(keyTrades, trades);
                    if (typeof triggerCloudSave === 'function') triggerCloudSave();
                } catch (e) {
                    console.error("Error al persistir migración de sesiones", e);
                }
            }

            try {
                const otherKey = currentMode === 'real' ? STORAGE_KEY_BACKTESTING : STORAGE_KEY_REAL;
                const otherTrades = await dbGet(otherKey);
                if (Array.isArray(otherTrades) && otherTrades.length) {
                    let changedOther = false;
                    otherTrades.forEach(t => {
                        if (t.sesion) {
                            const normalized = normalizeSessionName(t.sesion);
                            if (normalized !== t.sesion) {
                                t.sesion = normalized;
                                changedOther = true;
                            }
                        }
                    });
                    if (changedOther) {
                        await dbSet(otherKey, otherTrades);
                    }
                }
            } catch (e) {}

            if (Array.isArray(globalMetricsEntries) && globalMetricsEntries.length) {
                let changedGlobal = false;
                globalMetricsEntries.forEach(g => {
                    if (g.sesion) {
                        const normalized = normalizeSessionName(g.sesion);
                        if (normalized !== g.sesion) {
                            g.sesion = normalized;
                            changedGlobal = true;
                        }
                    }
                });
                if (changedGlobal) {
                    try {
                        await saveGlobalMetricsStore();
                    } catch (e) {}
                }
            }
        }

        function setRealTradeTimeDefaults() {
            if (currentMode !== "real") return;
            const now = new Date();
            const pad = value => String(value).padStart(2, "0");
            document.getElementById("inputFecha").value = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
            document.getElementById("inputHora").value = `${pad(now.getHours())}:${pad(now.getMinutes())}`;
            document.getElementById("inputSesion").value = getSuggestedRealSession(now);
        }

        // En cuentas reales la sesión se sugiere al abrir el modal y no se recalcula.
        // En backtesting se sugiere a partir de la fecha y hora cargadas por el usuario.
        let sessionFieldManuallyEdited = false;

        function getSuggestedSessionForDateTime(fechaISO, horaHHMM) {
            if (!fechaISO || !horaHHMM) return null;
            const normalizedTime = horaHHMM.length === 5 ? `${horaHHMM}:00` : horaHHMM;
            const date = new Date(`${fechaISO}T${normalizedTime}`);
            if (Number.isNaN(date.getTime())) return null;
            return getSuggestedRealSession(date);
        }

        function applyBacktestSessionSuggestion() {
            if (currentMode !== "backtesting") return;
            if (sessionFieldManuallyEdited) return;
            const suggestion = getSuggestedSessionForDateTime(
                document.getElementById("inputFecha").value,
                document.getElementById("inputHora").value
            );
            if (suggestion) document.getElementById("inputSesion").value = suggestion;
        }

        function setupTradeTimeSessionListeners() {
            const fechaInput = document.getElementById("inputFecha");
            const horaInput = document.getElementById("inputHora");
            const sesionInput = document.getElementById("inputSesion");
            if (!fechaInput || !horaInput || !sesionInput) return;
            ["input", "change"].forEach(eventName => {
                fechaInput.addEventListener(eventName, applyBacktestSessionSuggestion);
                horaInput.addEventListener(eventName, applyBacktestSessionSuggestion);
            });
            sesionInput.addEventListener("change", () => { sessionFieldManuallyEdited = true; });
        }

        function openGlobalTradeModal(groupId = null) {
            if (checkExpiredLockdownBlock()) return;
            clearEditReplicatedContext();
            editingLatestMultiEntryId = null;
            const list = currentMode === 'real' ? realAccounts : backtestSessions;
            if (list.length === 0) {
                showToast("Debes crear al menos una cuenta primero", true);
                return;
            }

            let initialSelection = list.map(account => account.id);
            if (groupId !== null && currentMode === 'real') {
                const selectedGroup = accountGroups.find(group => String(group.id) === String(groupId));
                if (!selectedGroup) return;
                initialSelection = getAccountGroupAccounts(selectedGroup).map(account => account.id);
                if (!initialSelection.length) {
                    showToast("Este grupo no tiene cuentas asignadas", true);
                    return;
                }
            }

            isGlobalTradeContext = true;
            globalTradeAccountIds = initialSelection;
            globalTradeSelectionConfirmed = true;
            quickTradeContextId = null; 
            sessionFieldManuallyEdited = false;
            
            document.getElementById("tradeForm").reset();
            document.getElementById("tradeId").value = "";
            configureRiskInputForMode();
            document.getElementById("modalTitle").innerHTML = `<i class="fa-solid fa-layer-group text-purple-500"></i> Nueva entrada múltiple`;
            
            const alertBox = document.getElementById("quickTradeAlert");
            alertBox.classList.remove('hidden');
            alertBox.className = "shrink-0 mx-4 sm:mx-6 mb-3 bg-purple-900/40 border border-purple-500/50 text-purple-300 px-3 py-2 rounded text-xs font-bold flex items-center justify-between gap-3";
            document.getElementById("quickTradeAlertIcon").className = "fa-solid fa-layer-group text-purple-300";
            document.getElementById("globalTradeSelectButton").classList.remove("hidden");
            document.getElementById("globalTradeAccountPanel").classList.add("hidden");
            renderGlobalTradeAccountSelector();
            updateGlobalTradeAccountSummary();
            
            currentUploadedImagesAntes = []; currentUploadedImagesDespues = [];
            document.getElementById("imagesPreviewAntes").innerHTML = ""; document.getElementById("imagesPreviewDespues").innerHTML = "";
            const fnA = document.getElementById("fileNameAntes");
            if (fnA) {
                fnA.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                fnA.setAttribute("data-i18n", "modal_trade.no_file_selected");
            }
            const fnD = document.getElementById("fileNameDespues");
            if (fnD) {
                fnD.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                fnD.setAttribute("data-i18n", "modal_trade.no_file_selected");
            }
            document.getElementById("parcialCustomContainer").classList.add("hidden");
            
            document.getElementById("inputFecha").value = currentMode === "backtesting"
                ? (getBacktestEntryReferenceDate(activeSessionId) || new Date().toISOString().split('T')[0])
                : new Date().toISOString().split('T')[0];
            document.getElementById("inputHora").value = "09:00";
            if (currentMode === "real") setRealTradeTimeDefaults();
            else applyBacktestSessionSuggestion();
            populatePairDropdowns();
            calculateRR();
            
            document.getElementById("tradeModal").classList.remove("hidden");
        }

        function renderGlobalTradeAccountSelector() {
            const list = currentMode === 'real' ? realAccounts : backtestSessions;
            const container = document.getElementById("globalTradeAccountList");
            container.innerHTML = "";

            const appendCheckboxRow = (title, subtitle, checked, disabled, onChange, indeterminate = false, iconClass = null) => {
                const label = document.createElement("label");
                label.className = `flex items-center gap-2 rounded px-2 py-1.5 ${disabled ? "cursor-not-allowed opacity-45" : "cursor-pointer text-gray-200 hover:bg-gray-800"}`;
                const checkbox = document.createElement("input");
                checkbox.type = "checkbox";
                checkbox.checked = checked;
                checkbox.indeterminate = indeterminate;
                checkbox.disabled = disabled;
                checkbox.className = "h-4 w-4 shrink-0 accent-purple-500";
                checkbox.addEventListener("change", onChange);
                const text = document.createElement("span");
                text.className = "min-w-0 flex-1 truncate";
                text.textContent = title;
                label.appendChild(checkbox);
                if (iconClass) {
                    const icon = document.createElement("i");
                    icon.className = `${getAccountGroupIconClass(iconClass)} shrink-0 text-indigo-300`;
                    label.appendChild(icon);
                }
                label.appendChild(text);
                if (subtitle) {
                    const detail = document.createElement("span");
                    detail.className = "shrink-0 text-[10px] text-gray-500";
                    detail.textContent = subtitle;
                    label.appendChild(detail);
                }
                container.appendChild(label);
            };

            if (currentMode === 'real' && accountGroups.length) {
                const groupsHeading = document.createElement("p");
                groupsHeading.className = "px-2 pt-1 pb-0.5 text-[10px] font-bold uppercase tracking-wider text-indigo-300";
                groupsHeading.textContent = "Grupos";
                container.appendChild(groupsHeading);

                [...accountGroups].sort((a, b) => String(a.name).localeCompare(String(b.name), "es")).forEach(group => {
                    const members = getAccountGroupAccounts(group);
                    const selectedCount = members.filter(account => globalTradeAccountIds.some(id => String(id) === String(account.id))).length;
                    appendCheckboxRow(
                        group.name || "Grupo sin nombre",
                        `${members.length} ${members.length === 1 ? "cuenta" : "cuentas"}`,
                        members.length > 0 && selectedCount === members.length,
                        members.length === 0,
                        event => {
                            const nextSelected = new Set(globalTradeAccountIds.map(String));
                            members.forEach(account => {
                                if (event.target.checked) nextSelected.add(String(account.id));
                                else nextSelected.delete(String(account.id));
                            });
                            globalTradeAccountIds = realAccounts.filter(account => nextSelected.has(String(account.id))).map(account => account.id);
                            globalTradeSelectionConfirmed = false;
                            renderGlobalTradeAccountSelector();
                            updateGlobalTradeAccountSummary();
                        },
                        selectedCount > 0 && selectedCount < members.length,
                        group.icon
                    );
                });

                const accountsHeading = document.createElement("p");
                accountsHeading.className = "mt-1 border-t border-gray-700 px-2 pt-2 pb-0.5 text-[10px] font-bold uppercase tracking-wider text-gray-400";
                accountsHeading.textContent = "Cuentas individuales";
                container.appendChild(accountsHeading);
            }

            list.forEach(account => {
                appendCheckboxRow(
                    account.name || "Cuenta sin nombre",
                    "",
                    globalTradeAccountIds.some(id => String(id) === String(account.id)),
                    false,
                    event => {
                        if (event.target.checked) {
                            if (!globalTradeAccountIds.some(id => String(id) === String(account.id))) globalTradeAccountIds.push(account.id);
                        } else {
                            globalTradeAccountIds = globalTradeAccountIds.filter(id => String(id) !== String(account.id));
                        }
                        globalTradeSelectionConfirmed = false;
                        renderGlobalTradeAccountSelector();
                        updateGlobalTradeAccountSummary();
                    }
                );
            });
        }

        function updateGlobalTradeAccountSummary() {
            const list = currentMode === 'real' ? realAccounts : backtestSessions;
            const count = globalTradeAccountIds.filter(id => list.some(account => String(account.id) === String(id))).length;
            const total = list.length;
            const allSelected = total > 0 && count === total;
            let message = count === 0
                ? "Selecciona al menos una cuenta para replicar la entrada."
                : allSelected
                    ? `La entrada se replicará en todas las cuentas (${total}).`
                    : `La entrada se replicará en ${count} de ${total} cuentas.`;
            if (!globalTradeSelectionConfirmed) message += " Confirma la selección antes de guardar.";

            document.getElementById("quickTradeAlertText").textContent = message;
            const selectorOpen = !document.getElementById("globalTradeAccountPanel").classList.contains("hidden");
            document.getElementById("globalTradeSelectButton").textContent = `${selectorOpen ? "Cerrar lista" : "Elegir cuentas"} (${count}/${total})`;
            document.getElementById("globalTradeSelectionCount").textContent = `${count} ${count === 1 ? "cuenta seleccionada" : "cuentas seleccionadas"}`;
            document.getElementById("globalTradeAcceptButton").disabled = count === 0;
        }

        function toggleGlobalTradeAccountSelector() {
            const panel = document.getElementById("globalTradeAccountPanel");
            const opening = panel.classList.contains("hidden");
            if (opening) renderGlobalTradeAccountSelector();
            panel.classList.toggle("hidden", !opening);
            updateGlobalTradeAccountSummary();
        }

        function selectAllGlobalTradeAccounts(shouldSelect) {
            const list = currentMode === 'real' ? realAccounts : backtestSessions;
            globalTradeAccountIds = shouldSelect ? list.map(account => account.id) : [];
            globalTradeSelectionConfirmed = false;
            renderGlobalTradeAccountSelector();
            updateGlobalTradeAccountSummary();
        }

        function acceptGlobalTradeAccountSelection() {
            const list = currentMode === 'real' ? realAccounts : backtestSessions;
            const count = globalTradeAccountIds.filter(id => list.some(account => String(account.id) === String(id))).length;
            if (count === 0) {
                showToast("Selecciona al menos una cuenta", true);
                return;
            }
            globalTradeSelectionConfirmed = true;
            document.getElementById("globalTradeAccountPanel").classList.add("hidden");
            updateGlobalTradeAccountSummary();
        }

        function quickAddTrade(groupId, groupName) {
            clearEditReplicatedContext();
            isGlobalTradeContext = false;
            globalTradeAccountIds = [];
            globalTradeSelectionConfirmed = true;
            quickTradeContextId = groupId; 
            
            document.getElementById("tradeForm").reset();
            document.getElementById("tradeId").value = "";
            configureRiskInputForMode();
            configureTradePairField();
            
            document.getElementById("modalTitle").innerHTML = `<i class="fa-solid fa-plus text-yellow-400"></i> Operación Rápida`;
            
            const alertBox = document.getElementById("quickTradeAlert");
            alertBox.classList.remove('hidden');
            alertBox.className = "shrink-0 mx-4 sm:mx-6 mb-3 bg-blue-900/40 border border-blue-500/50 text-blue-300 px-3 py-2 rounded text-xs font-bold flex items-center justify-between gap-3";
            document.getElementById("quickTradeAlertIcon").className = "fa-solid fa-plus text-yellow-400";
            document.getElementById("quickTradeAlertText").textContent = `Añadiendo operación rápida a: ${groupName}`;
            document.getElementById("globalTradeSelectButton").classList.add("hidden");
            document.getElementById("globalTradeAccountPanel").classList.add("hidden");

            currentUploadedImagesAntes = []; currentUploadedImagesDespues = [];
            document.getElementById("imagesPreviewAntes").innerHTML = ""; document.getElementById("imagesPreviewDespues").innerHTML = "";
            const fnA = document.getElementById("fileNameAntes");
            if (fnA) {
                fnA.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                fnA.setAttribute("data-i18n", "modal_trade.no_file_selected");
            }
            const fnD = document.getElementById("fileNameDespues");
            if (fnD) {
                fnD.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                fnD.setAttribute("data-i18n", "modal_trade.no_file_selected");
            }
            document.getElementById("parcialCustomContainer").classList.add("hidden");
            
            document.getElementById("inputFecha").value = currentMode === "backtesting"
                ? (getBacktestEntryReferenceDate(groupId) || new Date().toISOString().split('T')[0])
                : new Date().toISOString().split('T')[0];
            document.getElementById("inputHora").value = "09:00";
            if (currentMode === "real") setRealTradeTimeDefaults();
            
            const list = currentMode === 'real' ? realAccounts : backtestSessions;
            const item = list.find(x => x.id === groupId);
            if (item && item.pair) {
                const parEl = document.getElementById("inputPar");
                if(!Array.from(parEl.options).some(o => o.value === item.pair)) {
                    parEl.innerHTML += `<option value="${item.pair}">${item.pair}</option>`;
                }
                parEl.value = item.pair;
            }
            
            calculateRR();
            document.getElementById("tradeModal").classList.remove("hidden");
        }

        function toggleExportMenu() { document.getElementById("exportMenu").classList.toggle("hidden"); }
        document.addEventListener('click', (e) => { if (!e.target.closest('.relative.inline-block')) document.getElementById("exportMenu").classList.add("hidden"); });

        function exportData(format) {
            const dataToExport = {
                accounts: realAccounts,
                accountGroups,
                balanceHistory: realBalanceHistory,
                sessions: backtestSessions,
                realPairs: customPairsList,
                backtestPairs: backtestPairsList,
                trades: trades
            };
            
            if (format === 'json') {
                const blob = new Blob([JSON.stringify(dataToExport, null, 2)], { type: "application/json" });
                const url = URL.createObjectURL(blob);
                const a = document.createElement("a"); a.href = url; a.download = `bitacora_completa_${new Date().toISOString().split('T')[0]}.json`;
                document.body.appendChild(a); a.click(); document.body.removeChild(a); URL.revokeObjectURL(url);
            } else if (format === 'csv') {
                let csvContent = "data:text/csv;charset=utf-8,ID,Modo,GrupoID,Fecha,Hora,Activo,Sesion,Tendencia,Orden,Estado,Riesgo(%),Lotaje_auto,Pips SL,Pips TP,RR,Nota Antes,Nota Despues,Link Antes,Link Despues\n";
                trades.forEach(t => {
                    const row = [t.id, t.accountId ? 'Real' : 'Backtest', t.accountId || t.sessionId, t.fecha, t.hora, t.par, t.sesion, t.tendencia, t.orden, t.estado, t.riesgo, t.lotaje, t.pipsSL, t.pipsTP, t.rr, `"${(t.notaAntes || '').replace(/"/g, '""')}"`, `"${(t.notaDespues || '').replace(/"/g, '""')}"`, `"${(t.linkAntes || '').replace(/"/g, '""')}"`, `"${(t.linkDespues || '').replace(/"/g, '""')}"`];
                    csvContent += row.join(",") + "\n";
                });
                const a = document.createElement("a"); a.href = encodeURI(csvContent); a.download = `trades_data_${new Date().toISOString().split('T')[0]}.csv`;
                document.body.appendChild(a); a.click(); document.body.removeChild(a);
            }
        }

        function importDataTrigger() { document.getElementById("importInput").click(); }
        
        function importData(e) {
            const file = e && e.target && e.target.files && e.target.files[0];
            if (!file) return;
            // Validación de seguridad: límite de 50MB y verificación de tipo
            if (file.size > 50 * 1024 * 1024) {
                alert("El archivo excede el tamaño máximo permitido (50 MB).");
                return;
            }
            const r = new FileReader();
            r.onload = async (ev) => {
                try {
                    const data = JSON.parse(ev.target.result);
                    
                    if (Array.isArray(data)) {
                        const defaultId = Date.now();
                        realAccounts.push({ id: defaultId, name: "Cuenta Migrada (Antigua)", balance: 100000, date: new Date().toLocaleString() });
                        const mappedTrades = data.map(t => ({ ...t, accountId: defaultId, sessionId: null }));
                        trades = trades.concat(mappedTrades);
                    } else {
                        if (Array.isArray(data.accounts)) {
                            realAccounts = data.accounts.map(acc => ({
                                id: acc.id,
                                name: escapeGalleryHtml(acc.name || "Cuenta"),
                                balance: Number(acc.balance) || 0,
                                date: String(acc.date || new Date().toLocaleString())
                            }));
                            accountGroups = Array.isArray(data.accountGroups) ? data.accountGroups : [];
                        } else if (Array.isArray(data.accountGroups)) {
                            accountGroups = data.accountGroups;
                        }
                        if (data.sessions) backtestSessions = data.sessions;
                        if (Array.isArray(data.realPairs)) customPairsList = data.realPairs;
                        if (Array.isArray(data.backtestPairs)) backtestPairsList = data.backtestPairs;
                        if (Array.isArray(data.balanceHistory)) {
                            const historyById = new Map(realBalanceHistory.map(snapshot => [String(snapshot.id), snapshot]));
                            let historyChanged = false;
                            data.balanceHistory.forEach(snapshot => {
                                const key = String(snapshot.id);
                                const existing = historyById.get(key);
                                if (!existing) {
                                    historyById.set(key, snapshot);
                                    historyChanged = true;
                                    return;
                                }
                                const existingAccounts = Array.isArray(existing.accounts) ? existing.accounts : [];
                                const knownAccountIds = new Set(existingAccounts.map(account => String(account.accountId)));
                                const addedAccounts = (Array.isArray(snapshot.accounts) ? snapshot.accounts : [])
                                    .filter(account => !knownAccountIds.has(String(account.accountId)));
                                if (addedAccounts.length) {
                                    historyById.set(key, { ...existing, accounts: existingAccounts.concat(addedAccounts) });
                                    historyChanged = true;
                                }
                            });
                            if (historyChanged) {
                                realBalanceHistory = Array.from(historyById.values());
                                await dbSet(STORAGE_KEY_REAL_BALANCE_HISTORY, realBalanceHistory);
                            }
                        }
                        
                        let importedTrades = data.trades || [];
                        
                        if (importedTrades.length > 0 && !importedTrades[0].accountId && !importedTrades[0].sessionId) {
                            const defaultId = Date.now();
                            realAccounts.push({ id: defaultId, name: "Cuenta Migrada (V2)", balance: 100000, date: new Date().toLocaleString() });
                            importedTrades = importedTrades.map(t => ({ ...t, accountId: defaultId }));
                        }
                        
                        importedTrades.forEach(newTrade => {
                            if(!trades.some(t => t.id === newTrade.id)) {
                                trades.push(newTrade);
                            }
                        });

                        if (Array.isArray(data.accounts)) await dbSet(STORAGE_KEY_REAL_ACCOUNTS, realAccounts);
                        if (Array.isArray(data.accounts) || Array.isArray(data.accountGroups)) await dbSet(STORAGE_KEY_ACCOUNT_GROUPS, accountGroups);
                        if (Array.isArray(data.sessions)) await dbSet(STORAGE_KEY_SESSIONS, backtestSessions);
                        if (Array.isArray(data.realPairs)) await dbSet("trading_journal_custom_pairs", customPairsList);
                        if (Array.isArray(data.backtestPairs)) await dbSet(STORAGE_KEY_BACKTEST_PAIRS, backtestPairsList);
                    }
                    
                    await saveToStorage();
                    if (typeof triggerCloudSave === "function") await triggerCloudSave(true);
                    showToast("Datos Importados y Migrados Correctamente");
                    await setMode(currentMode);
                } catch (err) { 
                    console.error(err);
                    showToast("Error al importar el archivo JSON", true); 
                }
            };
            r.readAsText(file); 
            e.target.value = ''; 
        }

        function getAvailableYears() {
            const years = new Set([new Date().getFullYear()]);
            const backtestStartYear = getBacktestStartYear();
            if (backtestStartYear) years.add(backtestStartYear);
            getBaseTrades().forEach(t => {
                if (!t.fecha) return;
                const date = new Date(t.fecha + "T00:00:00");
                if (!Number.isNaN(date.getTime())) years.add(date.getFullYear());
            });
            return Array.from(years).sort((a, b) => b - a);
        }

        function getBacktestStartDate() {
            if (currentMode !== "backtesting" || !activeSessionId) return null;
            const startDate = backtestSessions.find(session => String(session.id) === String(activeSessionId))?.startDate;
            if (!startDate) return null;
            const date = new Date(`${startDate}T00:00:00`);
            return Number.isNaN(date.getTime()) ? null : date;
        }

        function getBacktestEntryReferenceDate(sessionId = activeSessionId) {
            const session = backtestSessions.find(item => String(item.id) === String(sessionId));
            const isValidDate = value => typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value);
            if (!session) return null;
            const sessionTrades = trades
                .map((trade, index) => ({ trade, index }))
                .filter(({ trade }) => String(trade.sessionId) === String(sessionId) && isValidDate(trade.fecha));

            if (sessionTrades.length) {
                const getEntryOrder = item => {
                    const storedOrder = Number(item.trade.entryCreatedAt ?? item.trade.createdAt ?? item.trade.id);
                    return Number.isFinite(storedOrder) ? storedOrder : item.index;
                };
                const lastEnteredTrade = sessionTrades.reduce((latest, candidate) =>
                    getEntryOrder(candidate) >= getEntryOrder(latest) ? candidate : latest
                );
                return lastEnteredTrade.trade.fecha;
            }

            return isValidDate(session.startDate) ? session.startDate : (isValidDate(session.date) ? session.date : null);
        }

        function getBacktestStartYear() {
            return getBacktestStartDate()?.getFullYear() || null;
        }

        function getReferencePeriodYear() {
            return getBacktestStartYear() || new Date().getFullYear();
        }

        function getReferencePeriodMonth() {
            return getBacktestStartDate()?.getMonth() ?? new Date().getMonth();
        }

                function getWeeksForMonth(year, month) {
            const totalDays = new Date(year, month + 1, 0).getDate();
            let weeks = [], startDay = 1, weekNum = 1;
            while (startDay <= totalDays) {
                let endDay = Math.min(startDay + 6, totalDays);
                weeks.push({ weekNum, startDay, endDay, label: `Semana ${weekNum} (${startDay} - ${endDay})` });
                startDay = endDay + 1; weekNum++;
            }
            return weeks;
        }

        function onDashboardPeriodTypeChange() {
            const type = document.getElementById("dashboardPeriodType").value;
            const yearSel = document.getElementById("dashboardPeriodYear");
            const monthSel = document.getElementById("dashboardPeriodMonth");
            const subSel = document.getElementById("dashboardPeriodSub");
            
            yearSel.classList.add("hidden");
            monthSel.classList.add("hidden");
            subSel.classList.add("hidden");
            
            if (type === 'ALL') {
                updateMetricsAndCharts();
                return;
            }
            
            const years = getAvailableYears();
            const refYear = getReferencePeriodYear();
            const refMonth = getReferencePeriodMonth();
            
            yearSel.innerHTML = years.map(y => `<option value="${y}">Año ${y}</option>`).join("");
            yearSel.value = years.includes(refYear) ? refYear : (years[0] || new Date().getFullYear());
            yearSel.classList.remove("hidden");
            
            if (type === 'MONTH') {
                monthSel.innerHTML = monthNames.map((m, i) => `<option value="${i}">${m}</option>`).join("");
                monthSel.value = refMonth;
                monthSel.classList.remove("hidden");
            } else if (type === 'WEEK') {
                monthSel.innerHTML = monthNames.map((m, i) => `<option value="${i}">${m}</option>`).join("");
                monthSel.value = refMonth;
                monthSel.classList.remove("hidden");
                onDashboardYearOrMonthChange();
                subSel.classList.remove("hidden");
            }
            updateMetricsAndCharts();
        }

        function onDashboardYearOrMonthChange() {
            const type = document.getElementById("dashboardPeriodType").value;
            if (type === 'WEEK') {
                const year = parseInt(document.getElementById("dashboardPeriodYear").value);
                const month = parseInt(document.getElementById("dashboardPeriodMonth").value);
                const subSel = document.getElementById("dashboardPeriodSub");
                const weeks = getWeeksForMonth(year, month);
                subSel.innerHTML = weeks.map(w => `<option value="${w.weekNum}">${w.label}</option>`).join("");
            }
            updateMetricsAndCharts();
        }

        function onJournalPeriodTypeChange() {
            const type = document.getElementById("filterPeriodoType").value;
            const yearSel = document.getElementById("filterPeriodoYear");
            const monthSel = document.getElementById("filterPeriodoMonth");
            const subSel = document.getElementById("filterPeriodoSub");
            
            yearSel.classList.add("hidden");
            monthSel.classList.add("hidden");
            subSel.classList.add("hidden");
            
            if (type === 'ALL') {
                applyFilters();
                return;
            }
            
            const years = getAvailableYears();
            const refYear = getReferencePeriodYear();
            const refMonth = getReferencePeriodMonth();
            
            yearSel.innerHTML = years.map(y => `<option value="${y}">Año ${y}</option>`).join("");
            yearSel.value = years.includes(refYear) ? refYear : (years[0] || new Date().getFullYear());
            yearSel.classList.remove("hidden");
            
            if (type === 'MONTH') {
                monthSel.innerHTML = monthNames.map((m, i) => `<option value="${i}">${m}</option>`).join("");
                monthSel.value = refMonth;
                monthSel.classList.remove("hidden");
            } else if (type === 'WEEK') {
                monthSel.innerHTML = monthNames.map((m, i) => `<option value="${i}">${m}</option>`).join("");
                monthSel.value = refMonth;
                monthSel.classList.remove("hidden");
                onJournalYearOrMonthChange();
                subSel.classList.remove("hidden");
            }
            applyFilters();
        }

        function onJournalYearOrMonthChange() {
            const type = document.getElementById("filterPeriodoType").value;
            if (type === 'WEEK') {
                const year = parseInt(document.getElementById("filterPeriodoYear").value);
                const month = parseInt(document.getElementById("filterPeriodoMonth").value);
                const subSel = document.getElementById("filterPeriodoSub");
                const weeks = getWeeksForMonth(year, month);
                subSel.innerHTML = weeks.map(w => `<option value="${w.weekNum}">${w.label}</option>`).join("");
            }
            applyFilters();
        }

        function checkPeriodMatch(dateStr, type, yearVal, monthVal, subVal) {
            if (type === 'ALL' || !dateStr) return true;
            const d = new Date(dateStr + "T00:00:00");
            const y = d.getFullYear();
            const m = d.getMonth();
            const day = d.getDate();
            
            if (type === 'YEAR') return y === parseInt(yearVal);
            if (type === 'MONTH') return y === parseInt(yearVal) && m === parseInt(monthVal);
            if (type === 'WEEK') {
                if (y !== parseInt(yearVal) || m !== parseInt(monthVal)) return false;
                const weeks = getWeeksForMonth(parseInt(yearVal), parseInt(monthVal));
                const week = weeks.find(w => w.weekNum === parseInt(subVal));
                return week ? (day >= week.startDay && day <= week.endDay) : true;
            }
            return true;
        }

        function openResetModal() {
            if (checkExpiredLockdownBlock()) return;
            document.getElementById("resetModal").classList.remove("hidden");
        }
        function closeResetModal() { document.getElementById("resetModal").classList.add("hidden"); }

        async function exportAndReset() {
            exportData('json');
            if (currentMode === 'real') { trades = trades.filter(t=>!t.accountId); realAccounts = []; accountGroups = []; realBalanceHistory = []; await dbSet(STORAGE_KEY_REAL_BALANCE_HISTORY, realBalanceHistory); activeRealAccountId = null; activeAccountGroupId = null; } 
            else { trades = trades.filter(t=>!t.sessionId); backtestSessions = []; activeSessionId = null; }
            await saveToStorage(); closeResetModal(); showToast(`Entorno reiniciado`);
        }

        async function confirmReset() {
            if (confirm(`¿Borrar TODO en modo ${currentMode.toUpperCase()}?`)) {
                if (currentMode === 'real') { trades = trades.filter(t=>!t.accountId); realAccounts = []; accountGroups = []; realBalanceHistory = []; await dbSet(STORAGE_KEY_REAL_BALANCE_HISTORY, realBalanceHistory); activeRealAccountId = null; activeAccountGroupId = null; } 
                else { trades = trades.filter(t=>!t.sessionId); backtestSessions = []; activeSessionId = null; }
                await saveToStorage(); closeResetModal(); showToast("Reiniciado", true);
            }
        }

        const TOAST_TRANSLATIONS = {
            "Operación realizada con éxito": "Operation completed successfully",
            "Operación Eliminada": "Trade deleted",
            "Operación eliminada": "Trade deleted",
            "Cuenta actualizada": "Account updated",
            "Cuenta creada": "Account created",
            "Grupo actualizado": "Group updated",
            "Grupo creado": "Group created",
            "Grupo eliminado": "Group deleted",
            "Grupo eliminado; las cuentas se conservaron": "Group deleted; accounts were preserved",
            "Comentario actualizado": "Comment updated",
            "Par agregado": "Asset added",
            "Par eliminado": "Asset removed",
            "Balance Inicial Actualizado": "Initial Balance updated",
            "Balances actualizados y registrados correctamente": "Balances updated and saved successfully",
            "Entra a una cuenta primero": "Enter an account first",
            "Debes crear al menos una cuenta primero": "You must create at least one account first",
            "El Balance Inicial debe ser mayor a 0": "Initial Balance must be greater than 0",
            "Ingresa un monto mayor a 0": "Enter an amount greater than 0",
            "Ingresa un monto válido": "Enter a valid amount",
            "Selecciona al menos una cuenta": "Select at least one account",
            "Selecciona al menos una cuenta para replicar la entrada": "Select at least one account to replicate trade",
            "Copiado al portapapeles": "Copied to clipboard",
            "Imagen pegada en ANTES": "Image pasted into BEFORE",
            "Imagen pegada en DESPUÉS": "Image pasted into AFTER",
            "Carpeta configurada con éxito": "Folder successfully configured",
            "Configuración del puente guardada": "Bridge configuration saved",
            "Datos Importados y Migrados Correctamente": "Data imported and migrated successfully",
            "Error al importar el archivo JSON": "Error importing JSON file",
            "Entorno reiniciado": "Environment reset",
            "Reiniciado": "Reset complete",
            "Reinicio deshecho": "Reset undone",
            "Retiro registrado": "Withdrawal logged",
            "Retiro eliminado": "Withdrawal deleted",
            "Retiro eliminado del histórico": "Withdrawal deleted from history",
            "Nuevo intento iniciado desde la Fase 1": "New attempt started from Phase 1",
            "Acepta la selección de copias antes de guardar": "Confirm trade replication before saving",
            "Acepta la selección de cuentas antes de guardar": "Confirm account selection before saving",
            "El par ya existe": "Pair already exists",
            "Esta cuenta no tiene metas configuradas": "This account has no goals configured",
            "Este grupo no tiene cuentas asignadas": "This group has no accounts assigned",
            "¡Excelente! Ahora ya sabes cómo documentar antes y después de cada trade": "Great! Now you know how to document before and after each trade",
            "¡Listo! Puedes repetir la Guía cuando quieras desde la barra superior": "All set! You can replay the guide anytime from the top bar"
        };

        function showToast(message, isError = false) {
            const toast = document.getElementById("toast"), toastMsg = document.getElementById("toastMsg"), toastIcon = document.getElementById("toastIcon");
            let displayMsg = message;
            const isEn = window.i18n && window.i18n.getLanguage() === 'en';
            if (isEn && TOAST_TRANSLATIONS[message]) {
                displayMsg = TOAST_TRANSLATIONS[message];
            } else if (typeof window.t === 'function' && window.t(message)) {
                displayMsg = window.t(message);
            }
            toastMsg.textContent = displayMsg;
            toast.className = `fixed bottom-5 right-5 bg-gray-800 text-white border ${isError ? 'border-red-500' : 'border-green-500'} px-4 py-3 rounded-xl shadow-2xl z-50 flex items-center gap-3 opacity-100 translate-y-0 transition-all`;
            toastIcon.className = `fa-solid ${isError ? 'fa-circle-exclamation text-red-400' : 'fa-circle-check text-green-400'} text-lg`;
            setTimeout(() => toast.classList.replace("opacity-100", "opacity-0"), 3000);
        }

        function formatBalanceHistoryMoney(value) {
            const amount = Number(value);
            if (!Number.isFinite(amount)) return "—";
            const sign = amount < 0 ? "-$" : "$";
            return `${sign}${Math.abs(amount).toLocaleString("es-AR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
        }

        // Limpieza de balances huérfanos de cuentas previamente eliminadas
        function cleanOrphanBalanceHistory() {
            if (!Array.isArray(realAccounts) || !Array.isArray(realBalanceHistory) || !realBalanceHistory.length) return false;
            const existingAccountIds = new Set(realAccounts.map(a => String(a.id)));
            let changed = false;
            const removedSnapshotIds = [];

            realBalanceHistory = realBalanceHistory.map(snapshot => {
                const filtered = (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).filter(acc => existingAccountIds.has(String(acc.accountId)));
                if (filtered.length !== (snapshot.accounts || []).length) changed = true;
                return { ...snapshot, accounts: filtered };
            }).filter(snapshot => {
                if (!snapshot.accounts || snapshot.accounts.length === 0) {
                    changed = true;
                    if (snapshot.id) removedSnapshotIds.push(snapshot.id);
                    return false;
                }
                return true;
            });

            if (changed) {
                dbSet(STORAGE_KEY_REAL_BALANCE_HISTORY, realBalanceHistory).catch(e => {
                    console.error("Error al persistir historial de balances limpio", e);
                });
                removedSnapshotIds.forEach(snapId => {
                    if (typeof deleteFromCloud === "function") deleteFromCloud("snapshot", snapId);
                });
                if (typeof triggerCloudSave === "function") triggerCloudSave();
            }
            return changed;
        }

        function getRealBalanceHistoryAccounts() {
            const accounts = new Map();
            realAccounts.forEach(account => accounts.set(String(account.id), { id: account.id, name: account.name }));
            return Array.from(accounts.values());
        }

        // ===================== HISTORIAL DE BALANCES AGRUPADO =====================
        function compareBalanceSnapshots(a, b) {
            const dateCompare = String(a.date || a.recordedAt || "").localeCompare(String(b.date || b.recordedAt || ""));
            if (dateCompare !== 0) return dateCompare;
            return String(a.recordedAt || "").localeCompare(String(b.recordedAt || ""));
        }

        // Último balance registrado de una cuenta (para completar capturas automáticas).
        // informedOnly ignora los valores arrastrados de otras cuentas.
        function getLatestRecordedBalance(accountId, options = {}) {
            const informedOnly = options.informedOnly === true;
            const sorted = [...realBalanceHistory].sort(compareBalanceSnapshots);
            for (let index = sorted.length - 1; index >= 0; index -= 1) {
                const snapshot = sorted[index];
                const entry = (Array.isArray(snapshot.accounts) ? snapshot.accounts : [])
                    .find(item => String(item.accountId) === String(accountId));
                if (!entry) continue;
                if (informedOnly && entry.informed === false) continue;
                const balance = parseOptionalBalance(entry.balanceActual);
                if (balance !== null) return { balance, snapshot };
            }
            return null;
        }

        function getCarryForwardBalance(account) {
            const latest = getLatestRecordedBalance(account.id);
            if (latest) return latest.balance;
            const actual = parseOptionalBalance(account.balanceActual);
            return actual !== null ? actual : getRealInitialBalance(account);
        }

        // Captura completa: la cuenta indicada con su valor y las demás con su último registro.
        function buildBalanceSnapshot(accountId, balance, date = getLocalDateISO(), now = new Date()) {
            return {
                id: `${now.getTime()}-${Math.random().toString(36).slice(2)}`,
                date,
                recordedAt: now.toISOString(),
                accounts: realAccounts.map(account => {
                    const isTarget = String(account.id) === String(accountId);
                    const value = isTarget ? balance : getCarryForwardBalance(account);
                    return {
                        accountId: account.id,
                        accountName: account.name,
                        initialBalance: getRealInitialBalance(account),
                        balanceActual: Math.round(Number(value) * 100) / 100,
                        informed: isTarget
                    };
                })
            };
        }

        async function appendBalanceSnapshot(accountId, balance, now = new Date()) {
            if (!realAccounts.length || !Number.isFinite(Number(balance))) return null;
            const snapshot = buildBalanceSnapshot(accountId, Number(balance), getLocalDateISO(now), now);
            realBalanceHistory = [...realBalanceHistory, snapshot];
            await dbSet(STORAGE_KEY_REAL_BALANCE_HISTORY, realBalanceHistory);
            renderRealBalanceHistory();
            return snapshot;
        }

        // Migración: las cuentas viejas con Balance Actual no tienen fecha base. Si su último
        // snapshot coincide con el actual, usamos esa fecha; si no, sellamos ahora para no duplicar.
        // Además, si alguna cuenta tenía 0 o valor no válido como Balance Actual, se limpia a null.
        async function migrateLegacyBalanceActualDates() {
            let changed = false;
            const nowIso = new Date().toISOString();
            realAccounts = realAccounts.map(account => {
                const actual = parseOptionalBalance(account && account.balanceActual);
                if (actual === null) {
                    if (account && (account.balanceActual !== null || account.balanceActualAt !== null)) {
                        changed = true;
                        return { ...account, balanceActual: null, balanceActualAt: null };
                    }
                    return account;
                }
                if (parseBalanceTimestamp(account && account.balanceActualAt) !== null) return account;
                const latest = getLatestRecordedBalance(account.id, { informedOnly: true });
                const matchesLatest = latest && Math.abs(latest.balance - actual) < 0.01;
                const baseAt = matchesLatest
                    ? (latest.snapshot.recordedAt || `${latest.snapshot.date || ""}T23:59:59.999Z`)
                    : nowIso;
                changed = true;
                return { ...account, balanceActualAt: baseAt };
            });
            if (!changed) return;
            try {
                await dbSet(STORAGE_KEY_REAL_ACCOUNTS, realAccounts);
            } catch (error) {
                console.error("No se pudo migrar la fecha del Balance Actual", error);
            }
        }

        function getBalanceCollapsedGroups() {
            try {
                const raw = localStorage.getItem(resolveUserStorageKey("journalBalanceCollapsedGroups"));
                const parsed = raw ? JSON.parse(raw) : [];
                return new Set(Array.isArray(parsed) ? parsed.map(String) : []);
            } catch (error) {
                return new Set();
            }
        }

        function saveBalanceCollapsedGroups(collapsed) {
            try {
                localStorage.setItem(resolveUserStorageKey("journalBalanceCollapsedGroups"), JSON.stringify(Array.from(collapsed)));
            } catch (error) {
                // Preferencia de UI: si no se puede guardar, seguimos con el estado por defecto.
            }
        }

        let balanceGroupHighlightTimer = null;

        // Resalta el grupo implicado con un barrido suave de izquierda a derecha (encabezado + columnas),
        // para que el ojo siga el cambio aunque la tabla se haya reordenado.
        function highlightBalanceGroup(groupKey) {
            const container = document.getElementById("balance-history-table-container");
            if (!container) return;
            const key = String(groupKey);
            container.querySelectorAll(".balance-group-glow").forEach(cell => {
                cell.classList.remove("balance-group-glow");
                cell.style.animationDelay = "";
            });
            const cells = Array.from(container.querySelectorAll("[data-balance-group-cell]"))
                .filter(cell => cell.dataset.balanceGroupCell === key);
            cells.forEach((cell, index) => {
                cell.style.animationDelay = `${Math.min(index * 25, 225)}ms`;
                cell.classList.add("balance-group-glow");
            });
            clearTimeout(balanceGroupHighlightTimer);
            balanceGroupHighlightTimer = setTimeout(() => {
                cells.forEach(cell => {
                    cell.classList.remove("balance-group-glow");
                    cell.style.animationDelay = "";
                });
            }, 1400);
        }

        function toggleBalanceGroupCollapse(groupKey) {
            const collapsed = getBalanceCollapsedGroups();
            const key = String(groupKey);
            if (collapsed.has(key)) collapsed.delete(key);
            else collapsed.add(key);
            saveBalanceCollapsedGroups(collapsed);
            if (typeof document.startViewTransition === "function") {
                const transition = document.startViewTransition(() => renderRealBalanceHistory());
                // El brillo entra al terminar el fundido, cuando la tabla ya es interactiva otra vez.
                transition.finished.then(() => highlightBalanceGroup(key)).catch(() => {});
                return;
            }
            renderRealBalanceHistory();
            highlightBalanceGroup(key);
        }

        // Reparte una lista de cuentas en cubos por grupo (primera coincidencia) más "Sin grupo".
        function groupAccountsForBalanceView(accounts) {
            const assigned = new Set();
            const buckets = [];
            [...accountGroups]
                .sort((a, b) => Number(b.id) - Number(a.id))
                .forEach(group => {
                    const memberIds = new Set((Array.isArray(group.accountIds) ? group.accountIds : []).map(String));
                    const members = accounts.filter(account => memberIds.has(String(account.id)) && !assigned.has(String(account.id)));
                    members.forEach(account => assigned.add(String(account.id)));
                    const defaultGroupName = (typeof window.t === "function") ? window.t("groups.group_fallback", "Grupo") : "Grupo";
                    if (members.length) buckets.push({ key: String(group.id), name: group.name || defaultGroupName, icon: getAccountGroupIconClass(group.icon), accounts: members });
                });
            const rest = accounts.filter(account => !assigned.has(String(account.id)));
            const ungroupedLabel = (typeof window.t === "function") ? window.t("groups.ungrouped", "Sin grupo") : "Sin grupo";
            if (rest.length) buckets.push({ key: "ungrouped", name: ungroupedLabel, icon: "fa-solid fa-layer-group", accounts: rest });
            return buckets;
        }

        function computeBalanceGroupTotals(snapshotAccounts, bucketAccounts) {
            let informed = 0;
            let initial = 0;
            let actual = 0;
            bucketAccounts.forEach(account => {
                const entry = snapshotAccounts.get(String(account.id));
                const balance = entry ? parseOptionalBalance(entry.balanceActual) : null;
                if (!entry || balance === null) return;
                informed += 1;
                actual += balance;
                const entryInitial = parseOptionalBalance(entry.initialBalance);
                if (Number.isFinite(entryInitial) && entryInitial > 0) initial += entryInitial;
            });
            const pnl = informed && initial > 0 ? actual - initial : null;
            const pct = pnl === null ? null : (pnl / initial) * 100;
            return { informed, total: bucketAccounts.length, initial, actual, pnl, pct };
        }

        function formatBalancePnlText(value) {
            if (value === null || !Number.isFinite(value)) return { text: "—", cls: "text-gray-500" };
            const cls = value > 0 ? "text-emerald-400" : (value < 0 ? "text-red-400" : "text-gray-300");
            return { text: `${value > 0 ? "+" : ""}${formatBalanceHistoryMoney(value)}`, cls };
        }

        function formatBalancePctText(value) {
            if (value === null || !Number.isFinite(value)) return { text: "—", cls: "text-gray-500" };
            const cls = value > 0 ? "text-emerald-400" : (value < 0 ? "text-red-400" : "text-gray-300");
            return { text: `${value > 0 ? "+" : ""}${value.toFixed(2)}%`, cls };
        }

        function renderRealBalanceHistory() {
            cleanOrphanBalanceHistory();
            const container = document.getElementById("balance-history-table-container");
            if (!realBalanceHistory.length) {
                const noRecordsHint = (typeof window.t === "function") ? window.t("balance.no_records_hint", "Todavía no hay registros. Usa “Cargar balances” para actualizar todas tus cuentas reales y guardar una captura histórica.") : "Todavía no hay registros. Usa “Cargar balances” para actualizar todas tus cuentas reales y guardar una captura histórica.";
                container.innerHTML = `<p class="p-6 text-sm text-gray-400">${noRecordsHint}</p>`;
                document.getElementById("btn-record-balance-snapshot").disabled = realAccounts.length === 0;
                return;
            }

            const buckets = groupAccountsForBalanceView(getRealBalanceHistoryAccounts());
            if (!buckets.length) {
                const noAccountsHint = (typeof window.t === "function") ? window.t("balance.no_accounts_hint", "No hay cuentas asociadas a los registros históricos.") : "No hay cuentas asociadas a los registros históricos.";
                container.innerHTML = `<p class="p-6 text-sm text-gray-400">${noAccountsHint}</p>`;
                document.getElementById("btn-record-balance-snapshot").disabled = realAccounts.length === 0;
                return;
            }
            const previousScrollLeft = container.scrollLeft || 0;
            const collapsed = getBalanceCollapsedGroups();
            const accountCount = buckets.reduce((sum, bucket) => sum + bucket.accounts.length, 0);
            const groupHeaderSpan = bucket => Math.max(1, bucket.accounts.length);
            const tableColumns = Math.max(2, 2 + accountCount);
            const dateColumnWidth = 76;
            const actionColumnWidth = 60;
            const availableWidth = (container.clientWidth || 0) - dateColumnWidth - actionColumnWidth;
            const valueColumnWidth = availableWidth > 0 && accountCount > 0
                ? Math.max(96, Math.min(150, Math.floor(availableWidth / accountCount) - 2))
                : 116;
            const colgroup = `<colgroup><col style="width:${dateColumnWidth}px">${Array.from({ length: accountCount }, () => `<col style="width:${valueColumnWidth}px">`).join("")}<col style="width:${actionColumnWidth}px"></colgroup>`;
            const actionExpand = (typeof window.t === "function") ? window.t("btn.expand", "Expandir") : "Expandir";
            const actionCollapse = (typeof window.t === "function") ? window.t("btn.collapse", "Colapsar") : "Colapsar";
            const groupTotalLabel = (typeof window.t === "function") ? window.t("groups.total", "Total del grupo") : "Total del grupo";
            const groupHeaders = buckets.map(bucket => {
                const isCollapsed = collapsed.has(bucket.key);
                const chevron = isCollapsed ? "fa-chevron-right" : "fa-chevron-down";
                const action = isCollapsed ? actionExpand : actionCollapse;
                const label = `<button type="button" data-balance-group-toggle="${escapeGalleryHtml(bucket.key)}" title="${action} ${escapeGalleryHtml(bucket.name)}" class="inline-flex items-center gap-1.5 text-white transition hover:text-indigo-200"><i class="fa-solid ${chevron} text-[9px] text-indigo-300"></i>${escapeGalleryHtml(bucket.name)}<span class="normal-case font-normal text-gray-500">· ${bucket.accounts.length}</span></button>`;
                return `<th colspan="${groupHeaderSpan(bucket)}" data-balance-group-cell="${escapeGalleryHtml(bucket.key)}" class="border-l border-main px-2 py-2 text-center">${label}</th>`;
            }).join("");
            const accountHeaders = `<tr>${buckets.map(bucket => {
                if (collapsed.has(bucket.key)) return `<th colspan="${groupHeaderSpan(bucket)}" data-balance-group-cell="${escapeGalleryHtml(bucket.key)}" class="border-l border-main px-2 py-3 text-center align-middle normal-case tracking-normal font-normal text-indigo-300/80">${groupTotalLabel}</th>`;
                return bucket.accounts.map(account => `
                    <th data-balance-group-cell="${escapeGalleryHtml(bucket.key)}" class="border-l border-main px-2 py-2 text-center align-middle text-[11px] font-bold text-white">${escapeGalleryHtml(account.name || "Cuenta")}</th>
                `).join("");
            }).join("")}</tr>`;
            const isEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            const partialNoteText = (typeof window.t === "function") ? window.t("balance.partial_note", "Solo se suman las cuentas informadas") : "Solo se suman las cuentas informadas";
            const partialLabel = (typeof window.t === "function") ? window.t("balance.partial_label", "(parcial)") : "(parcial)";
            const editLabel = (typeof window.t === "function") ? window.t("balance.edit_snapshot", "Editar registro") : "Editar registro";
            const deleteLabel = (typeof window.t === "function") ? window.t("balance.delete_snapshot", "Eliminar registro") : "Eliminar registro";
            const dateColLabel = (typeof window.t === "function") ? window.t("table.col_date", "Fecha") : "Fecha";
            const actionsColLabel = (typeof window.t === "function") ? window.t("table.col_actions", "Acciones") : "Acciones";
            const emptyBalances = (typeof window.t === "function") ? window.t("balance.empty", "No hay balances registrados.") : "No hay balances registrados.";
            const rows = [...realBalanceHistory]
                .sort(compareBalanceSnapshots)
                .map(snapshot => {
                    const snapshotAccounts = new Map(
                        (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).map(account => [String(account.accountId), account])
                    );
                    const date = snapshot.date
                        ? new Date(`${snapshot.date}T00:00:00`).toLocaleDateString(isEn ? "en-US" : "es-AR", { day: "2-digit", month: "2-digit", year: "2-digit" })
                        : "—";
                    const values = buckets.map(bucket => {
                        if (collapsed.has(bucket.key)) {
                            const totals = computeBalanceGroupTotals(snapshotAccounts, bucket.accounts);
                            if (!totals.informed) return `<td colspan="${groupHeaderSpan(bucket)}" data-balance-group-cell="${escapeGalleryHtml(bucket.key)}" class="border-l border-main px-2 py-2 text-center text-gray-500">—</td>`;
                            const pnlFmt = formatBalancePnlText(totals.pnl);
                            const pctFmt = formatBalancePctText(totals.pct);
                            const partialNote = totals.informed < totals.total
                                ? ` <span class="text-gray-500" title="${partialNoteText} (${totals.informed}/${totals.total})">${partialLabel}</span>`
                                : "";
                            return `<td colspan="${groupHeaderSpan(bucket)}" data-balance-group-cell="${escapeGalleryHtml(bucket.key)}" class="border-l border-main px-2 py-2 text-center whitespace-nowrap">
                                <span class="block font-semibold text-white">${formatBalanceHistoryMoney(totals.actual)}</span>
                                <span class="block text-[10px] ${pnlFmt.cls}">${pnlFmt.text}${partialNote} <span class="text-gray-500">·</span> <span class="${pctFmt.cls}">${pctFmt.text}</span></span>
                            </td>`;
                        }
                        return bucket.accounts.map((account, accountIndex) => {
                            const entry = snapshotAccounts.get(String(account.id));
                            const balance = entry ? parseOptionalBalance(entry.balanceActual) : null;
                            const accountDivider = accountIndex === 0 ? " border-l border-main" : "";
                            if (!entry || balance === null) {
                                return `<td data-balance-group-cell="${escapeGalleryHtml(bucket.key)}" class="px-2 py-2 text-center text-gray-500${accountDivider}">—</td>`;
                            }
                            const initial = parseOptionalBalance(entry.initialBalance);
                            const hasInitial = Number.isFinite(initial) && initial > 0;
                            const pnl = hasInitial ? balance - initial : null;
                            const pct = hasInitial ? (pnl / initial) * 100 : null;
                            const pnlColor = pnl > 0 ? "text-emerald-400" : (pnl < 0 ? "text-red-400" : "text-gray-300");
                            const pctColor = pct > 0 ? "text-emerald-400" : (pct < 0 ? "text-red-400" : "text-gray-300");
                            const pnlText = pnl === null ? '<span class="text-gray-500">—</span>' : `<span class="${pnlColor}">${formatBalanceHistoryMoney(pnl)}</span>`;
                            const pctText = pct === null ? '<span class="text-gray-500">—</span>' : `<span class="${pctColor}">${pct > 0 ? "+" : ""}${pct.toFixed(2)}%</span>`;
                            return `<td data-balance-group-cell="${escapeGalleryHtml(bucket.key)}" class="px-2 py-2 text-center whitespace-nowrap${accountDivider}">
                                <span class="block font-semibold text-white">${formatBalanceHistoryMoney(balance)}</span>
                                <span class="block text-[10px]">${pnlText} <span class="text-gray-500">·</span> ${pctText}</span>
                            </td>`;
                        }).join("");
                    }).join("");
                    return `<tr class="border-b border-main hover:bg-gray-800/40">
                        <td class="px-2 py-2 whitespace-nowrap font-medium text-white">${date}</td>
                        ${values}
                        <td class="border-l border-main px-2 py-2 text-center whitespace-nowrap"><button type="button" data-snapshot-edit="${escapeGalleryHtml(snapshot.id)}" class="text-gray-500 hover:text-blue-400 transition mr-2" title="${editLabel}"><i class="fa-solid fa-pen"></i></button><button type="button" data-snapshot-id="${escapeGalleryHtml(snapshot.id)}" class="text-gray-500 hover:text-red-400 transition" title="${deleteLabel}"><i class="fa-solid fa-trash"></i></button></td>
                    </tr>`;
                }).join("");

            container.innerHTML = `<table class="journal-table w-full text-left text-xs text-gray-300">
                ${colgroup}
                <thead class="bg-gray-900 uppercase text-[10px] text-gray-400 border-b border-main font-semibold sticky top-0 z-10">
                    <tr><th rowspan="2" class="px-2 py-2 align-middle">${dateColLabel}</th>${groupHeaders}<th rowspan="2" class="border-l border-main px-2 py-2 text-center align-middle">${actionsColLabel}</th></tr>
                    ${accountHeaders}
                </thead>
                <tbody class="divide-y divide-main">${rows || `<tr><td colspan="${tableColumns}" class="p-6 text-center text-gray-400">${emptyBalances}</td></tr>`}</tbody>
            </table>`;
            container.scrollLeft = previousScrollLeft;
            container.querySelectorAll("[data-balance-group-toggle]").forEach(button => {
                button.addEventListener("click", () => toggleBalanceGroupCollapse(button.dataset.balanceGroupToggle));
            });
            container.querySelectorAll("[data-snapshot-edit]").forEach(button => {
                button.addEventListener("click", () => editRealBalanceSnapshot(button.dataset.snapshotEdit));
            });
            container.querySelectorAll("[data-snapshot-id]").forEach(button => {
                button.addEventListener("click", () => deleteRealBalanceSnapshot(button.dataset.snapshotId));
            });
            document.getElementById("btn-record-balance-snapshot").disabled = realAccounts.length === 0;
        }

        function getLocalDateISO(date = new Date()) {
            const year = date.getFullYear();
            const month = String(date.getMonth() + 1).padStart(2, "0");
            const day = String(date.getDate()).padStart(2, "0");
            return `${year}-${month}-${day}`;
        }

        function openRealBalanceEntryModal(groupId = null, accountIds = null) {
            if (checkExpiredLockdownBlock()) return;
            if (currentMode !== "real") return;
            if (!realAccounts.length) {
                showToast("Crea una cuenta real antes de registrar balances", true);
                return;
            }
            let targetAccounts = [...realAccounts];
            let contextLabel = "";
            if (Array.isArray(accountIds) && accountIds.length) {
                const wanted = accountIds.map(String);
                targetAccounts = realAccounts.filter(account => wanted.includes(String(account.id)));
                if (targetAccounts.length === 1) contextLabel = ` · ${targetAccounts[0].name}`;
            } else if (groupId !== null && groupId !== undefined) {
                const group = accountGroups.find(item => String(item.id) === String(groupId));
                if (group) {
                    targetAccounts = getAccountGroupAccounts(group);
                    contextLabel = ` · ${group.name}`;
                }
            }
            if (!targetAccounts.length) {
                showToast("No hay cuentas para registrar balances", true);
                return;
            }

            editingBalanceSnapshotId = null;
            const applyCurrentRow = document.getElementById("realBalanceApplyCurrentRow");
            applyCurrentRow.classList.add("hidden");
            applyCurrentRow.classList.remove("flex");
            document.getElementById("realBalanceApplyCurrent").checked = false;
            document.getElementById("realBalanceEntryDateRow").classList.add("hidden");
            document.getElementById("btn-submit-real-balances").textContent = "Guardar y registrar";
            document.getElementById("realBalanceEntryTitle").innerHTML = `<i class="fa-solid fa-money-bill-transfer text-emerald-400 mr-2"></i>Cargar balances reales${escapeGalleryHtml(contextLabel)}`;
            document.getElementById("realBalanceEntryHint").textContent = contextLabel
                ? "Se actualizarán solo las cuentas listadas y se registrará una captura histórica con ellas. El valor será la base para proyectar operaciones posteriores; no incluye comisiones."
                : "Actualiza aquí el último cierre de cada cuenta. Al guardar, se registrará una captura histórica y ese valor será la base para proyectar operaciones posteriores. No incluye comisiones.";

            document.getElementById("realBalanceEntryList").innerHTML = targetAccounts.map(account => {
                const actualBalance = parseOptionalBalance(account.balanceActual);
                return `<label class="block rounded-lg border border-main bg-gray-900/60 p-3">
                    <span class="mb-2 flex flex-wrap items-center justify-between gap-2">
                        <span class="font-semibold text-white">${escapeGalleryHtml(account.name || "Cuenta")}</span>
                        <span class="text-[11px] text-gray-400">Inicial: ${formatBalanceHistoryMoney(getRealInitialBalance(account))}</span>
                    </span>
                    <span class="relative block">
                        <span class="absolute left-3 top-2.5 text-gray-400">$</span>
                        <input type="number" step="0.01" required data-balance-account-id="${escapeGalleryHtml(account.id)}" value="${actualBalance === null ? "" : actualBalance}" placeholder="Balance actual" aria-label="Balance actual de ${escapeGalleryHtml(account.name || "cuenta")}" class="w-full rounded-lg border border-main bg-[#161b22] py-2 pl-8 pr-3 text-white focus:border-emerald-500 focus:outline-none">
                    </span>
                </label>`;
            }).join("");
            document.getElementById("realBalanceEntryModal").classList.remove("hidden");
            const firstInput = document.querySelector("#realBalanceEntryList input");
            if (firstInput) firstInput.focus();
        }

        function editRealBalanceSnapshot(id) {
            if (currentMode !== "real") return;
            const snapshot = realBalanceHistory.find(item => String(item.id) === String(id));
            if (!snapshot) {
                showToast("No se encontró el registro de balances", true);
                return;
            }
            const entries = Array.isArray(snapshot.accounts) ? snapshot.accounts : [];
            if (!entries.length) {
                showToast("Este registro no tiene balances para editar", true);
                return;
            }
            editingBalanceSnapshotId = snapshot.id;
            document.getElementById("realBalanceEntryTitle").innerHTML = `<i class="fa-solid fa-pen-to-square text-emerald-400 mr-2"></i>Editar registro de balances`;
            document.getElementById("realBalanceEntryHint").textContent = "Ajusta la fecha o los balances de este registro histórico. Si marcas la casilla, también se actualizará el balance actual de cada cuenta y su fecha base para proyectar operaciones posteriores.";
            document.getElementById("realBalanceEntryDateRow").classList.remove("hidden");
            document.getElementById("realBalanceEntryDate").value = snapshot.date || getLocalDateISO();
            const applyCurrentRow = document.getElementById("realBalanceApplyCurrentRow");
            applyCurrentRow.classList.remove("hidden");
            applyCurrentRow.classList.add("flex");
            document.getElementById("realBalanceApplyCurrent").checked = false;
            document.getElementById("realBalanceEntryList").innerHTML = entries.map(entry => {
                const balance = parseOptionalBalance(entry.balanceActual);
                const initial = parseOptionalBalance(entry.initialBalance);
                const accountExists = realAccounts.some(account => String(account.id) === String(entry.accountId));
                return `<label class="block rounded-lg border border-main bg-gray-900/60 p-3">
                    <span class="mb-2 flex flex-wrap items-center justify-between gap-2">
                        <span class="font-semibold text-white">${escapeGalleryHtml(entry.accountName || "Cuenta")}</span>
                        <span class="text-[11px] text-gray-400">Inicial: ${Number.isFinite(initial) && initial > 0 ? formatBalanceHistoryMoney(initial) : "—"}${accountExists ? "" : ' · <span class="text-amber-300">cuenta eliminada</span>'}</span>
                    </span>
                    <span class="relative block">
                        <span class="absolute left-3 top-2.5 text-gray-400">$</span>
                        <input type="number" step="0.01" required data-balance-account-id="${escapeGalleryHtml(entry.accountId)}" value="${balance === null ? "" : balance}" placeholder="Balance del registro" aria-label="Balance del registro para ${escapeGalleryHtml(entry.accountName || "cuenta")}" class="w-full rounded-lg border border-main bg-[#161b22] py-2 pl-8 pr-3 text-white focus:border-emerald-500 focus:outline-none">
                    </span>
                </label>`;
            }).join("");
            document.getElementById("btn-submit-real-balances").textContent = "Guardar cambios";
            document.getElementById("realBalanceEntryModal").classList.remove("hidden");
            const firstInput = document.querySelector("#realBalanceEntryList input");
            if (firstInput) firstInput.focus();
        }

        function closeRealBalanceEntryModal() {
            editingBalanceSnapshotId = null;
            document.getElementById("realBalanceEntryModal").classList.add("hidden");
        }

        async function saveRealBalanceEntry(event) {
            event.preventDefault();
            if (editingBalanceSnapshotId !== null) return saveRealBalanceSnapshotEdit();
            if (currentMode !== "real" || !realAccounts.length) return;
            const inputs = Array.from(document.querySelectorAll("#realBalanceEntryList [data-balance-account-id]"));
            const balances = new Map();
            for (const input of inputs) {
                const balance = parseOptionalBalance(input.value);
                if (balance === null) {
                    input.focus();
                    showToast("Ingresa un balance válido para cada cuenta", true);
                    return;
                }
                balances.set(String(input.dataset.balanceAccountId), balance);
            }

            const targetAccounts = realAccounts.filter(account => balances.has(String(account.id)));
            if (!targetAccounts.length || balances.size !== targetAccounts.length) {
                showToast("No se pudieron leer todos los balances. Vuelve a abrir el formulario.", true);
                return;
            }

            const button = document.getElementById("btn-submit-real-balances");
            button.disabled = true;
            try {
                const now = new Date();
                const nextAccounts = realAccounts.map(account => {
                    if (!balances.has(String(account.id))) return account;
                    return { ...account, balanceActual: balances.get(String(account.id)), balanceActualAt: now.toISOString() };
                });
                const snapshot = {
                    id: `${now.getTime()}-${Math.random().toString(36).slice(2)}`,
                    date: getLocalDateISO(now),
                    recordedAt: now.toISOString(),
                    accounts: targetAccounts.map(account => ({
                        accountId: account.id,
                        accountName: account.name,
                        initialBalance: getRealInitialBalance(account),
                        balanceActual: balances.get(String(account.id)),
                        informed: true
                    }))
                };
                const nextHistory = [...realBalanceHistory, snapshot];
                await dbSetMany([
                    [STORAGE_KEY_REAL_ACCOUNTS, nextAccounts],
                    [STORAGE_KEY_REAL_BALANCE_HISTORY, nextHistory]
                ]);
                realAccounts = nextAccounts;
                realBalanceHistory = nextHistory;
                closeRealBalanceEntryModal();
                if (activeAccountGroupId !== null) groupBalancesVisible = true;
                renderGroups();
                if (activeRealAccountId) renderAll();
                renderRealBalanceHistory();
                await autoSaveJSONToFolder(true);
                showToast("Balances actualizados y registrados correctamente");
            } catch (error) {
                console.error("No se pudieron guardar los balances reales", error);
                showToast("No se pudieron guardar los balances. Inténtalo de nuevo.", true);
            } finally {
                button.disabled = false;
            }
        }

        async function saveRealBalanceSnapshotEdit() {
            const snapshot = realBalanceHistory.find(item => String(item.id) === String(editingBalanceSnapshotId));
            if (!snapshot) {
                showToast("El registro ya no existe", true);
                closeRealBalanceEntryModal();
                return;
            }
            const inputs = Array.from(document.querySelectorAll("#realBalanceEntryList [data-balance-account-id]"));
            const balances = new Map();
            for (const input of inputs) {
                const balance = parseOptionalBalance(input.value);
                if (balance === null) {
                    input.focus();
                    showToast("Ingresa un balance válido para cada cuenta", true);
                    return;
                }
                balances.set(String(input.dataset.balanceAccountId), balance);
            }
            if (!balances.size) return;
            const dateValue = document.getElementById("realBalanceEntryDate").value;
            const applyCurrent = document.getElementById("realBalanceApplyCurrent").checked;
            const button = document.getElementById("btn-submit-real-balances");
            button.disabled = true;
            try {
                const editedSnapshot = {
                    ...snapshot,
                    date: dateValue || snapshot.date || getLocalDateISO(),
                    accounts: (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).map(entry => {
                        const key = String(entry.accountId);
                        if (!balances.has(key)) return entry;
                        return { ...entry, balanceActual: balances.get(key), informed: true };
                    })
                };
                const nextHistory = realBalanceHistory.map(item => String(item.id) === String(editedSnapshot.id) ? editedSnapshot : item);
                const operations = [[STORAGE_KEY_REAL_BALANCE_HISTORY, nextHistory]];
                let nextAccounts = realAccounts;
                if (applyCurrent) {
                    const appliedAt = new Date().toISOString();
                    nextAccounts = realAccounts.map(account => {
                        const key = String(account.id);
                        if (!balances.has(key)) return account;
                        return { ...account, balanceActual: balances.get(key), balanceActualAt: appliedAt };
                    });
                    operations.push([STORAGE_KEY_REAL_ACCOUNTS, nextAccounts]);
                }
                await dbSetMany(operations);
                realBalanceHistory = nextHistory;
                realAccounts = nextAccounts;
                closeRealBalanceEntryModal();
                renderRealBalanceHistory();
                if (applyCurrent) {
                    renderGroups();
                    if (activeRealAccountId) renderAll();
                }
                await autoSaveJSONToFolder(true);
                showToast("Registro de balances actualizado");
            } catch (error) {
                console.error("No se pudo editar el registro de balances", error);
                showToast("No se pudo actualizar el registro. Inténtalo de nuevo.", true);
            } finally {
                button.disabled = false;
            }
        }

        async function deleteRealBalanceSnapshot(id) {
            const snapshot = realBalanceHistory.find(item => String(item.id) === String(id));
            if (!snapshot || !confirm("¿Eliminar este registro histórico de balances?")) return;
            const nextHistory = realBalanceHistory.filter(item => String(item.id) !== String(id));
            try {
                await dbSet(STORAGE_KEY_REAL_BALANCE_HISTORY, nextHistory);
                realBalanceHistory = nextHistory;
                if (typeof deleteFromCloud === "function") deleteFromCloud("snapshot", id);
                await autoSaveJSONToFolder(true);
                renderRealBalanceHistory();
                showToast("Registro de balances eliminado");
            } catch (error) {
                console.error("No se pudo eliminar el registro histórico de balances", error);
                showToast("No se pudo eliminar el registro de balances", true);
            }
        }

        // ===================== RESUMEN DE BALANCES POR GRUPO =====================
        // El total usa el balance efectivo de todas las cuentas: último cierre (o inicial) + operaciones.
        function getGroupBalanceSummary(accounts) {
            const usingInitial = [];
            let initial = 0;
            let actual = 0;
            accounts.forEach(account => {
                const effective = getAccountEffectiveBalance(account);
                initial += effective.initial;
                actual += effective.balance;
                if (!effective.informed) usingInitial.push(account);
            });
            const pnl = actual - initial;
            const pnlPct = initial > 0 ? (pnl / initial) * 100 : 0;
            return { usingInitial, initial, actual, pnl, pnlPct };
        }

        function getGroupBalanceSeries(accounts) {
            const ids = new Set(accounts.map(account => String(account.id)));
            const points = [];
            [...realBalanceHistory]
                .sort(compareBalanceSnapshots)
                .forEach(snapshot => {
                    let total = 0;
                    let count = 0;
                    (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).forEach(entry => {
                        if (!ids.has(String(entry.accountId))) return;
                        const balance = parseOptionalBalance(entry.balanceActual);
                        if (balance === null) return;
                        total += balance;
                        count += 1;
                    });
                    if (!count) return;
                    const label = snapshot.date
                        ? new Date(`${snapshot.date}T00:00:00`).toLocaleDateString("es-AR", { day: "2-digit", month: "short" })
                        : "";
                    points.push({ label, value: total });
                });
            return points;
        }

        function getAccountLatestBalanceDate(accountId) {
            let latestDate = "";
            [...realBalanceHistory]
                .sort(compareBalanceSnapshots)
                .forEach(snapshot => {
                    const match = (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).find(entry => String(entry.accountId) === String(accountId));
                    if (match && match.informed !== false && parseOptionalBalance(match.balanceActual) !== null) {
                        latestDate = snapshot.date
                            ? new Date(`${snapshot.date}T00:00:00`).toLocaleDateString("es-AR", { day: "2-digit", month: "short", year: "numeric" })
                            : "";
                    }
                });
            return latestDate;
        }

        function getAccountGoalReached(account) {
            const stage = getAccountStage(account);
            if (stage === "prueba") {
                const status = getPruebaGoalStatus(account);
                return status.targetReached;
            }
            if (stage === "real") return getRealGoalStatus(account).reached;
            if (stage === "instant") return getInstantGoalStatus(account).readyToWithdraw;
            return getFondeadaGoalStatus(account).readyToWithdraw;
        }

        function renderGroupSummaryPanel(group, accounts) {
            const panel = document.getElementById("group-summary-panel");
            if (!panel) return;
            const summary = getGroupBalanceSummary(accounts);
            const series = getGroupBalanceSeries(accounts);
            const goalsReached = accounts.filter(getAccountGoalReached).length;
            const pnlTone = summary.pnl > 0 ? "text-emerald-400" : (summary.pnl < 0 ? "text-red-400" : "text-white");
            const kpi = (label, value, sub, toneClass) => `
                <div class="rounded-lg border border-main bg-gray-900/60 p-3">
                    <p class="text-[11px] font-semibold uppercase tracking-wide text-gray-400">${label}</p>
                    <p class="mt-1 text-lg font-bold ${toneClass || "text-white"}">${value}</p>
                    <p class="mt-1.5 text-xs text-gray-500">${sub || ""}</p>
                </div>`;
            const usingInitialBanner = summary.usingInitial.length
                ? `<div class="flex flex-wrap items-center gap-2 rounded-lg border border-amber-800 bg-amber-900/20 px-3 py-2 text-xs text-amber-300">
                        <i class="fa-solid fa-circle-info"></i>
                        <span>${summary.usingInitial.length} ${summary.usingInitial.length === 1 ? "cuenta no tiene" : "cuentas no tienen"} Balance Actual informado: se usa el Balance Inicial como base. ${summary.usingInitial.map(account => escapeGalleryHtml(account.name || "Cuenta")).join(" · ")}</span>
                    </div>`
                : "";
            const rows = accounts.map(account => {
                const stage = getAccountStage(account);
                const effective = getAccountEffectiveBalance(account);
                const initial = effective.initial;
                const actual = effective.balance;
                const pnl = actual - initial;
                const pnlPct = initial > 0 ? (pnl / initial) * 100 : 0;
                const mini = buildAccountGoalMiniHtml(account);
                const pnlColor = pnl > 0 ? "text-emerald-400" : (pnl < 0 ? "text-red-400" : "text-gray-300");
                const balanceSuffix = !effective.informed
                    ? ' <span class="text-[10px] font-normal text-amber-300">· inicial</span>'
                    : (effective.projected ? ' <span class="text-[10px] font-normal text-gray-500">· proy.</span>' : "");
                return `<tr class="border-b border-main align-middle hover:bg-gray-800/40">
                    <td class="px-2 py-2 whitespace-nowrap text-[11px] text-gray-400">${getAccountLatestBalanceDate(account.id) || "—"}</td>
                    <td class="px-2 py-2">
                        <div class="font-semibold text-white leading-tight">${escapeGalleryHtml(account.name || "Cuenta")}</div>
                        <span class="mt-1 inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-bold ${ACCOUNT_STAGE_BADGES[stage]}"><i class="${ACCOUNT_STAGE_ICONS[stage]}"></i>${ACCOUNT_STAGE_LABELS[stage]}</span>
                    </td>
                    <td class="px-2 py-2 text-right whitespace-nowrap text-gray-300">${formatBalanceHistoryMoney(initial)}</td>
                    <td class="px-2 py-2 text-right whitespace-nowrap text-white">${formatBalanceHistoryMoney(actual)}${balanceSuffix}</td>
                    <td class="px-2 py-2 text-right whitespace-nowrap ${pnlColor}">${formatBalanceHistoryMoney(pnl)}</td>
                    <td class="px-2 py-2 text-right whitespace-nowrap ${pnlColor}">${pnlPct > 0 ? "+" : ""}${pnlPct.toFixed(2)}%</td>
                    <td class="px-2 py-2">${mini || '<span class="text-gray-500">—</span>'}</td>
                    <td class="px-2 py-2 text-center">
                        <button type="button" data-group-balance-account="${escapeGalleryHtml(account.id)}" class="rounded-lg p-2 text-gray-500 transition hover:bg-gray-800 hover:text-emerald-400" title="Cargar balance de esta cuenta"><i class="fa-solid fa-money-bill-transfer"></i></button>
                    </td>
                </tr>`;
            }).join("");
            panel.innerHTML = `
                <div class="flex flex-wrap items-center justify-between gap-3">
                    <h3 class="text-sm font-bold text-gray-200"><i class="fa-solid fa-layer-group mr-2 text-indigo-300"></i>Balances del grupo</h3>
                    <button type="button" data-group-balance-action="load" class="rounded-lg border border-emerald-800 bg-emerald-900/40 px-3 py-2 text-xs font-bold text-emerald-300 transition hover:bg-emerald-700 hover:text-white"><i class="fa-solid fa-money-bill-transfer mr-1.5"></i>Cargar balances del grupo</button>
                </div>
                <div class="grid grid-cols-2 gap-3 md:grid-cols-4">
                    ${kpi("Balance inicial", formatBalanceHistoryMoney(summary.initial), `${accounts.length} ${accounts.length === 1 ? "cuenta" : "cuentas"}`)}
                    ${kpi("Balance efectivo", formatBalanceHistoryMoney(summary.actual), summary.usingInitial.length ? `${summary.usingInitial.length} con base inicial` : "Último cierre + operaciones", "text-white")}
                    ${kpi("P/L proyectado", `${summary.pnl > 0 ? "+" : ""}${formatBalanceHistoryMoney(summary.pnl)}`, `${summary.pnlPct > 0 ? "+" : ""}${summary.pnlPct.toFixed(2)}% sobre el inicial`, pnlTone)}
                    ${kpi("Metas cumplidas", `${goalsReached} / ${accounts.length}`, "Objetivo alcanzado o retiro listo")}
                </div>
                <p class="text-[10px] text-gray-500">El balance efectivo usa el último cierre (o el Balance Inicial) + operaciones posteriores. No incluye comisiones.</p>
                ${usingInitialBanner}
                <div class="rounded-xl border border-main bg-card shadow">
                    <table class="journal-table w-full text-left text-xs text-gray-300">
                        <thead class="border-b border-main bg-gray-900/90 text-[10px] font-semibold uppercase text-gray-400">
                            <tr>
                                <th class="px-2 py-2">Fecha</th>
                                <th class="px-2 py-2">Cuenta</th>
                                <th class="px-2 py-2 text-right">Inicial</th>
                                <th class="px-2 py-2 text-right">Efectivo</th>
                                <th class="px-2 py-2 text-right">P/L $</th>
                                <th class="px-2 py-2 text-right">P/L %</th>
                                <th class="px-2 py-2">Progreso</th>
                                <th class="px-2 py-2 text-center">Acción</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-main">${rows}</tbody>
                    </table>
                </div>
                <div class="rounded-xl border border-main bg-card p-4 shadow">
                    <h4 class="mb-3 text-sm font-bold text-gray-200"><i class="fa-solid fa-chart-line mr-2 text-emerald-400"></i>Evolución del balance del grupo</h4>
                    ${series.length
                        ? '<div class="h-48"><canvas id="group-balance-chart"></canvas></div>'
                        : '<p class="py-10 text-center text-xs text-gray-500">Aún no hay snapshots de balances para este grupo. Usa “Cargar balances del grupo”.</p>'}
                </div>`;
            panel.querySelectorAll("[data-group-balance-action]").forEach(button => button.addEventListener("click", () => {
                if (button.dataset.groupBalanceAction === "load") openRealBalanceEntryModal(group.id);
            }));
            panel.querySelectorAll("[data-group-balance-account]").forEach(button => button.addEventListener("click", () => {
                openRealBalanceEntryModal(null, [button.dataset.groupBalanceAccount]);
            }));
            if (series.length) {
                const canvas = document.getElementById("group-balance-chart");
                if (canvas) {
                    const colors = getChartThemeColors();
                    if (groupBalanceChartInstance) {
                        groupBalanceChartInstance.destroy();
                        groupBalanceChartInstance = null;
                    }
                    groupBalanceChartInstance = new Chart(canvas.getContext("2d"), {
                        type: "line",
                        data: {
                            labels: series.map(point => point.label),
                            datasets: [{
                                label: "Balance total",
                                data: series.map(point => point.value),
                                borderColor: "#10b981",
                                backgroundColor: "rgba(16, 185, 129, 0.12)",
                                fill: true,
                                tension: 0.3,
                                pointRadius: 3,
                                pointBackgroundColor: "#10b981"
                            }]
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            plugins: { legend: { display: false } },
                            scales: {
                                x: { ticks: { color: colors.tick }, grid: { color: colors.grid } },
                                y: { ticks: { color: colors.tick, callback: value => `$${Number(value).toLocaleString("es-AR")}` }, grid: { color: colors.grid } }
                            }
                        }
                    });
                }
            }
        }

        // ===================== ETAPAS Y METAS DE CUENTAS REALES =====================
        const ACCOUNT_STAGES = ["real", "prueba", "fondeada", "instant"];
        const ACCOUNT_STAGE_LABELS = { real: "Cuenta real", prueba: "Fase de prueba", fondeada: "Fondeada", instant: "Instant" };
        function getAccountStageLabel(stage) {
            const isEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            if (isEn) {
                const map = { real: "Live Account", prueba: "Evaluation", fondeada: "Funded", instant: "Instant" };
                return map[stage] || stage;
            }
            return ACCOUNT_STAGE_LABELS[stage] || stage;
        }
        const ACCOUNT_STAGE_ICONS = { real: "fa-solid fa-wallet", prueba: "fa-solid fa-graduation-cap", fondeada: "fa-solid fa-award", instant: "fa-solid fa-bolt" };
        const ACCOUNT_STAGE_BADGES = {
            real: "border-gray-700 bg-gray-800 text-gray-300",
            prueba: "border-blue-700 bg-blue-900/40 text-blue-300",
            fondeada: "border-emerald-700 bg-emerald-900/40 text-emerald-300",
            instant: "border-purple-700 bg-purple-900/40 text-purple-300"
        };
        const ACCOUNT_GOAL_DEFAULTS = {
            prueba: { targetPct: 8, maxDDPct: 10, phases: 1, phase: 1, target2Pct: 5, phaseStartDate: null, celebratedPhase: 0 },
            real: { mode: "amount", value: 0 },
            fondeada: { splitPct: 80, bufferPct: 0, minWithdrawal: 0 },
            instant: { splitPct: 80, bufferPct: 0, minWithdrawal: 0, minWithdrawalMode: "amount", maxDDPct: 0, ddType: "static" },
            rules: { consistencyPct: 0, minTradingDays: 0, minProfitableDays: 0, maxDailyLossPct: 0 }
        };

        function getAccountStage(account) {
            const stage = account && account.stage;
            return ACCOUNT_STAGES.includes(stage) ? stage : "real";
        }

        function getAccountGoalConfig(account) {
            const stored = account && typeof account.goal === "object" && account.goal ? account.goal : {};
            const merge = key => ({ ...ACCOUNT_GOAL_DEFAULTS[key], ...(stored[key] || {}) });
            return { prueba: merge("prueba"), real: merge("real"), fondeada: merge("fondeada"), instant: merge("instant"), rules: merge("rules") };
        }

        function getAccountWithdrawals(account) {
            return Array.isArray(account && account.withdrawals) ? account.withdrawals : [];
        }

        // Fecha/hora de la operación, para saber si ocurrió después del último cierre.
        // Para operaciones MT5 ya cerradas se usa la fecha de cierre (el P/L real
        // se materializó ahí y los parciales abiertos no deben duplicarse).
        function getTradeTimestamp(trade) {
            const closeAt = trade && trade.mt5 && trade.mt5.auto ? trade.mt5.cierreAt : null;
            if (closeAt) {
                const closeStamp = parseBalanceTimestamp(closeAt);
                if (closeStamp !== null) return closeStamp;
            }
            const fecha = String((trade && trade.fecha) || "").trim();
            if (!fecha) return null;
            const hora = String((trade && trade.hora) || "").trim() || "00:00";
            const stamp = new Date(`${fecha}T${hora}`).getTime();
            return Number.isFinite(stamp) ? stamp : null;
        }

        function parseBalanceTimestamp(value) {
            if (value === null || value === undefined || value === "") return null;
            const stamp = new Date(value).getTime();
            return Number.isFinite(stamp) ? stamp : null;
        }

        function getAccountTradesNetPct(accountId, sinceTimestamp = null) {
            return trades
                .filter(trade => {
                    if (String(trade.accountId) !== String(accountId) || trade.estado === "Sin Activar") return false;
                    if (sinceTimestamp === null) return true;
                    const stamp = getTradeTimestamp(trade);
                    return stamp !== null && stamp > sinceTimestamp;
                })
                .reduce((sum, trade) => sum + getTradeOutcome(trade), 0);
        }

        // Balance efectivo: base del último cierre (o el inicial si no hay) + operaciones posteriores.
        function getAccountEffectiveBalance(account) {
            const initial = getRealInitialBalance(account);
            const actual = parseOptionalBalance(account && account.balanceActual);
            const informed = actual !== null;
            const base = informed ? actual : initial;
            const baseAt = informed ? parseBalanceTimestamp(account && account.balanceActualAt) : null;
            // Sin cierre informado se aplican todas las operaciones sobre el inicial.
            // Con cierre, solo las posteriores; si la cuenta vieja no tiene fecha, no se proyecta.
            const appliedPct = informed && baseAt === null
                ? 0
                : getAccountTradesNetPct(account && account.id, informed ? baseAt : null);
            const balance = base + initial * (appliedPct / 100);
            return {
                balance: Math.round(balance * 100) / 100,
                initial,
                base,
                baseAt,
                appliedPct,
                informed,
                projected: appliedPct !== 0,
                baseSource: informed ? "actual" : "initial"
            };
        }

        // Texto de ayuda para el balance efectivo y la aclaración de comisiones.
        function getBalanceProjectionHint(status) {
            if (!status) return "";
            if (!status.informed) {
                return "Sin Balance Actual: se usa el Balance Inicial como base y se suman las operaciones registradas. No incluye comisiones.";
            }
            if (status.projected) {
                return "Balance proyectado: último cierre + operaciones posteriores. No incluye comisiones.";
            }
            return "";
        }

        function getBalanceBaseLabel(status) {
            if (!status) return "";
            if (!status.informed) return (typeof window.t === "function") ? window.t("card.base_initial_label", " · base inicial") : " · base inicial";
            if (status.projected) return (typeof window.t === "function") ? window.t("card.projected_label", " · proyectado") : " · proyectado";
            return "";
        }

        function getBalanceHintLabel(status) {
            if (!status) return "";
            if (!status.informed) return "Base inicial · sin comisiones";
            if (status.projected) return "Balance proyectado · sin comisiones";
            return "";
        }

        // Peor balance histórico registrado en los snapshots (para el colchón de drawdown).
        function getAccountWorstSnapshotBalance(accountId, sinceDate = null) {
            let worst = null;
            realBalanceHistory.forEach(snapshot => {
                if (sinceDate && String(snapshot.date || "") < String(sinceDate)) return;
                (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).forEach(entry => {
                    if (String(entry.accountId) !== String(accountId)) return;
                    const balance = parseOptionalBalance(entry.balanceActual);
                    if (balance === null) return;
                    if (worst === null || balance < worst) worst = balance;
                });
            });
            return worst;
        }

        function getPruebaGoalStatus(account) {
            const config = getAccountGoalConfig(account).prueba;
            const phases = config.phases === 2 ? 2 : 1;
            const phase = Math.min(Math.max(1, Math.round(config.phase) || 1), phases);
            const currentTargetPct = phase === 2 ? config.target2Pct : config.targetPct;
            const phaseStartDate = config.phaseStartDate || null;
            const { balance, initial, base, baseAt, appliedPct, informed, projected, baseSource } = getAccountEffectiveBalance(account);
            const profit = balance - initial;
            const profitPct = initial > 0 ? (profit / initial) * 100 : 0;
            const targetAmount = currentTargetPct > 0 ? initial * currentTargetPct / 100 : 0;
            // "Alcanzado" usa el mejor balance visto en la fase (actual o capturas), no solo el actual.
            let bestBalance = balance;
            realBalanceHistory.forEach(snapshot => {
                if (phaseStartDate && String(snapshot.date || "") < String(phaseStartDate)) return;
                (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).forEach(entry => {
                    if (String(entry.accountId) !== String(account.id)) return;
                    const entryBalance = parseOptionalBalance(entry.balanceActual);
                    if (entryBalance !== null) bestBalance = Math.max(bestBalance, entryBalance);
                });
            });
            const bestProfit = bestBalance - initial;
            const targetProgress = targetAmount > 0 ? Math.min(100, Math.max(0, (Math.max(0, bestProfit) / targetAmount) * 100)) : null;
            const targetRemaining = targetAmount > 0 ? Math.max(0, targetAmount - bestProfit) : null;
            const targetReached = targetAmount > 0 && bestProfit >= targetAmount - 1e-6;
            let ddUsed = Math.max(0, initial - balance);
            // El drawdown de la fase solo cuenta las capturas desde que arrancó (evita falsos DD tras un reset).
            const worst = getAccountWorstSnapshotBalance(account.id, phaseStartDate);
            if (worst !== null) ddUsed = Math.max(ddUsed, Math.max(0, initial - worst));
            const ddLimit = config.maxDDPct > 0 ? initial * config.maxDDPct / 100 : null;
            const ddRemaining = ddLimit === null ? null : Math.max(0, ddLimit - ddUsed);
            const ddUsedPct = ddLimit ? (ddUsed / ddLimit) * 100 : null;
            const ddBusted = ddLimit !== null && ddUsed >= ddLimit - 1e-6;
            const nextAction = targetReached && !ddBusted
                ? (phases === 2 && phase === 1 ? "fase2" : "fondeada")
                : null;
            return { config, phases, phase, currentTargetPct, phaseStartDate, balance, initial, base, baseAt, appliedPct, informed, projected, baseSource, profit, profitPct, targetAmount, targetProgress, targetRemaining, targetReached, bestBalance, nextAction, ddUsed, ddLimit, ddRemaining, ddUsedPct, ddBusted };
        }

        function getRealGoalStatus(account) {
            const config = getAccountGoalConfig(account).real;
            const { balance, initial, base, baseAt, appliedPct, informed, projected, baseSource } = getAccountEffectiveBalance(account);
            const hasMeta = config.value > 0;
            const target = hasMeta ? (config.mode === "percent" ? initial * (1 + config.value / 100) : config.value) : null;
            const profit = balance - initial;
            const remaining = target !== null ? Math.max(0, target - balance) : null;
            const reached = target !== null && balance >= target - 1e-6;
            const span = target !== null ? target - initial : 0;
            const progress = target !== null ? (span > 0 ? Math.min(100, Math.max(0, ((balance - initial) / span) * 100)) : (reached ? 100 : 0)) : null;
            const targetPct = target !== null && initial > 0 ? ((target - initial) / initial) * 100 : null;
            return { config, balance, initial, base, baseAt, appliedPct, informed, projected, baseSource, hasMeta, target, targetPct, profit, remaining, reached, progress };
        }

        function getFondeadaGoalStatus(account) {
            const config = getAccountGoalConfig(account).fondeada;
            const { balance, initial, base, baseAt, appliedPct, informed, projected, baseSource } = getAccountEffectiveBalance(account);
            const buffer = initial * config.bufferPct / 100;
            const availableProfit = Math.max(0, balance - initial - buffer);
            const yourShare = availableProfit * config.splitPct / 100;
            const minWithdrawal = config.minWithdrawal > 0 ? config.minWithdrawal : 0;
            const missingForMin = minWithdrawal > 0 ? Math.max(0, minWithdrawal - yourShare) : 0;
            const readyToWithdraw = minWithdrawal > 0 ? yourShare >= minWithdrawal - 1e-6 : yourShare > 0;
            const progress = minWithdrawal > 0 ? Math.min(100, (yourShare / minWithdrawal) * 100) : (yourShare > 0 ? 100 : 0);
            const withdrawals = getAccountWithdrawals(account);
            const totalWithdrawn = withdrawals.reduce((sum, item) => sum + (Number(item.amount) || 0), 0);
            return { config, balance, initial, base, baseAt, appliedPct, informed, projected, baseSource, buffer, availableProfit, yourShare, minWithdrawal, missingForMin, readyToWithdraw, progress, withdrawals, totalWithdrawn };
        }

        // Resultado diario (en % de riesgo) por fecha, para evaluar las reglas opcionales.
        function getAccountDailyResults(accountId) {
            const byDay = new Map();
            trades.forEach(trade => {
                if (String(trade.accountId) !== String(accountId)) return;
                if (trade.estado === "Sin Activar") return;
                const key = String(trade.fecha || "");
                if (!key) return;
                byDay.set(key, (byDay.get(key) || 0) + getTradeOutcome(trade));
            });
            return Array.from(byDay.entries())
                .map(([fecha, pct]) => ({ fecha, pct }))
                .sort((a, b) => a.fecha.localeCompare(b.fecha));
        }

        function getAccountRulesStatus(account) {
            const config = getAccountGoalConfig(account).rules;
            const days = getAccountDailyResults(account && account.id);
            const profitable = days.filter(day => day.pct > 1e-9);
            const totalProfitPct = days.reduce((sum, day) => sum + day.pct, 0);
            const bestDayPct = profitable.reduce((best, day) => Math.max(best, day.pct), 0);
            const worstDayPct = days.reduce((worst, day) => Math.min(worst, day.pct), 0);
            const consistencyEnabled = config.consistencyPct > 0;
            // La consistencia solo es evaluable con beneficio real: sin operaciones, con la cuenta
            // en pérdidas o con menos del 1% del inicial en trades, el ratio no es representativo.
            const { balance, initial } = getAccountEffectiveBalance(account);
            const effectiveProfit = balance - initial;
            const minProfitPct = initial > 0 ? 1 : 0;
            let consistencyState = "deshabilitada";
            let consistencyRatio = null;
            if (consistencyEnabled) {
                if (!days.length) consistencyState = "sin-operaciones";
                else if (effectiveProfit <= 1e-9) consistencyState = "en-perdidas";
                else if (totalProfitPct < minProfitPct - 1e-9 || totalProfitPct <= 1e-9) consistencyState = "sin-base";
                else {
                    consistencyState = "evaluada";
                    consistencyRatio = (bestDayPct / totalProfitPct) * 100;
                }
            }
            const dailyLossEnabled = config.maxDailyLossPct > 0;
            const dailyLossUsedPct = Math.max(0, -worstDayPct);
            return {
                config,
                days: days.length,
                totalProfitPct,
                consistency: {
                    enabled: consistencyEnabled,
                    state: consistencyState,
                    ratio: consistencyRatio,
                    limit: config.consistencyPct,
                    ok: !consistencyEnabled || consistencyRatio === null || consistencyRatio <= config.consistencyPct + 1e-9
                },
                tradingDays: {
                    enabled: config.minTradingDays > 0,
                    count: days.length,
                    min: config.minTradingDays,
                    ok: !(config.minTradingDays > 0) || days.length >= config.minTradingDays
                },
                profitableDays: {
                    enabled: config.minProfitableDays > 0,
                    count: profitable.length,
                    min: config.minProfitableDays,
                    ok: !(config.minProfitableDays > 0) || profitable.length >= config.minProfitableDays
                },
                dailyLoss: {
                    enabled: dailyLossEnabled,
                    usedPct: dailyLossUsedPct,
                    limit: config.maxDailyLossPct,
                    ok: !dailyLossEnabled || dailyLossUsedPct <= config.maxDailyLossPct + 1e-9
                }
            };
        }

        function getInstantGoalStatus(account) {
            const config = getAccountGoalConfig(account).instant;
            const { balance, initial, base, baseAt, appliedPct, informed, projected, baseSource } = getAccountEffectiveBalance(account);
            const buffer = initial * config.bufferPct / 100;
            const availableProfit = Math.max(0, balance - initial - buffer);
            const yourShare = availableProfit * config.splitPct / 100;
            const minWithdrawalPctMode = config.minWithdrawalMode === "percent";
            const minWithdrawal = config.minWithdrawal > 0
                ? (minWithdrawalPctMode ? initial * config.minWithdrawal / 100 : config.minWithdrawal)
                : 0;
            const missingForMin = minWithdrawal > 0 ? Math.max(0, minWithdrawal - yourShare) : 0;
            const readyToWithdraw = minWithdrawal > 0 ? yourShare >= minWithdrawal - 1e-6 : yourShare > 0;
            const progress = minWithdrawal > 0 ? Math.min(100, (yourShare / minWithdrawal) * 100) : (yourShare > 0 ? 100 : 0);
            // Drawdown: fijo sobre el inicial o trailing sobre el pico histórico (inicial, balance y snapshots).
            let peak = Math.max(initial, balance);
            realBalanceHistory.forEach(snapshot => {
                (Array.isArray(snapshot.accounts) ? snapshot.accounts : []).forEach(entry => {
                    if (String(entry.accountId) !== String(account.id)) return;
                    const entryBalance = parseOptionalBalance(entry.balanceActual);
                    if (entryBalance !== null) peak = Math.max(peak, entryBalance);
                });
            });
            const trailing = config.ddType === "trailing";
            const ddLimit = config.maxDDPct > 0 ? initial * config.maxDDPct / 100 : null;
            let ddUsed = trailing ? Math.max(0, peak - balance) : Math.max(0, initial - balance);
            if (!trailing) {
                const worst = getAccountWorstSnapshotBalance(account.id);
                if (worst !== null) ddUsed = Math.max(ddUsed, Math.max(0, initial - worst));
            }
            const ddRemaining = ddLimit === null ? null : Math.max(0, ddLimit - ddUsed);
            const ddUsedPct = ddLimit ? (ddUsed / ddLimit) * 100 : null;
            const withdrawals = getAccountWithdrawals(account);
            const totalWithdrawn = withdrawals.reduce((sum, item) => sum + (Number(item.amount) || 0), 0);
            return {
                config, balance, initial, base, baseAt, appliedPct, informed, projected, baseSource, buffer, availableProfit, yourShare,
                minWithdrawal, minWithdrawalPctMode, missingForMin, readyToWithdraw, progress,
                peak, trailing, ddLimit, ddUsed, ddRemaining, ddUsedPct,
                ddBusted: ddLimit !== null && ddUsed >= ddLimit - 1e-6,
                withdrawals, totalWithdrawn,
                rules: getAccountRulesStatus(account)
            };
        }

        // Chips compactos de reglas activas para las tarjetas de cuenta.
        function buildAccountRulesMiniHtml(account) {
            if (getAccountStage(account) === "real") return "";
            const rules = getAccountRulesStatus(account);
            const chipStyles = {
                ok: "border-emerald-800 bg-emerald-900/30 text-emerald-300",
                bad: "border-red-800 bg-red-900/30 text-red-300",
                muted: "border-gray-700 bg-gray-800/60 text-gray-400"
            };
            const chip = (ok, iconClass, text, titleText, tone = null) => {
                const finalTone = tone || (ok ? "ok" : "bad");
                return `<span class="inline-flex items-center gap-1 rounded-full border px-1.5 py-0.5 text-[10px] font-semibold whitespace-nowrap shrink-0 ${chipStyles[finalTone]}" title="${titleText}"><i class="${iconClass} text-[9px]"></i>${text}</span>`;
            };
            const chips = [];
            if (rules.consistency.enabled) {
                const evaluable = rules.consistency.state === "evaluada";
                const ratioText = rules.consistency.ratio === null ? "—" : `${Math.round(rules.consistency.ratio)}%`;
                const titleTemplate = (typeof window.t === "function") ? window.t("card.rule_consistency_tip", "Regla de consistencia: {0} (límite máx {1}%)") : "Regla de consistencia: {0} (límite máx {1}%)";
                const title = titleTemplate.replace("{0}", ratioText).replace("{1}", rules.consistency.limit);
                chips.push(chip(rules.consistency.ok, "fa-solid fa-chart-pie", `${ratioText}/${rules.consistency.limit}%`, title, evaluable ? null : "muted"));
            }
            if (rules.tradingDays.enabled) {
                const titleTemplate = (typeof window.t === "function") ? window.t("card.rule_trading_days_tip", "Días mínimos de trading: {0} de {1} días operados") : "Días mínimos de trading: {0} de {1} días operados";
                const title = titleTemplate.replace("{0}", rules.tradingDays.count).replace("{1}", rules.tradingDays.min);
                chips.push(chip(rules.tradingDays.ok, "fa-solid fa-calendar-check", `${rules.tradingDays.count}/${rules.tradingDays.min}`, title));
            }
            if (rules.profitableDays.enabled) {
                const titleTemplate = (typeof window.t === "function") ? window.t("card.rule_profitable_days_tip", "Días rentables: {0} de {1} días en beneficio") : "Días rentables: {0} de {1} días en beneficio";
                const title = titleTemplate.replace("{0}", rules.profitableDays.count).replace("{1}", rules.profitableDays.min);
                chips.push(chip(rules.profitableDays.ok, "fa-solid fa-arrow-trend-up", `${rules.profitableDays.count}/${rules.profitableDays.min}`, title));
            }
            if (rules.dailyLoss.enabled) {
                const titleTemplate = (typeof window.t === "function") ? window.t("card.rule_daily_loss_tip", "Pérdida diaria máxima: {0}% (límite {1}%)") : "Pérdida diaria máxima: {0}% (límite {1}%)";
                const title = titleTemplate.replace("{0}", rules.dailyLoss.usedPct.toFixed(1)).replace("{1}", rules.dailyLoss.limit);
                chips.push(chip(rules.dailyLoss.ok, "fa-solid fa-shield-halved", `${rules.dailyLoss.usedPct.toFixed(0)}%/${rules.dailyLoss.limit}%`, title));
            }
            if (!chips.length) return "";
            const rulesLabel = (typeof window.t === "function") ? window.t("card.rules", "Reglas") : "Reglas";
            return `<div class="flex items-center gap-1 overflow-x-auto whitespace-nowrap no-scrollbar pt-0.5"><span class="text-[9px] uppercase tracking-wide text-gray-500 font-bold shrink-0">${rulesLabel}:</span>${chips.join("")}</div>`;
        }

        function buildAccountGoalMiniHtml(account) {
            const stage = getAccountStage(account);
            let label = "", detail = "", progress = null, fill = "bg-gray-500";
            if (stage === "prueba") {
                const status = getPruebaGoalStatus(account);
                if (status.targetAmount > 0) {
                    const phasePrefix = (typeof window.t === "function") ? window.t("card.phase_short", "F") : "F";
                    const phaseSuffix = status.phases === 2 ? ` · ${phasePrefix}${status.phase}` : "";
                    const targetLabel = (typeof window.t === "function") ? window.t("card.target", "Objetivo") : "Objetivo";
                    label = `${targetLabel} ${status.currentTargetPct}%${phaseSuffix}`;
                    detail = `${status.profitPct >= 0 ? "+" : ""}${status.profitPct.toFixed(2)}% / ${status.currentTargetPct}%`;
                    progress = status.targetProgress;
                    fill = status.targetReached ? "bg-emerald-500" : "bg-blue-500";
                } else if (status.ddLimit !== null) {
                    const maxDdLabel = (typeof window.t === "function") ? window.t("card.max_dd", "DD máx") : "DD máx";
                    const usedLabel = (typeof window.t === "function") ? window.t("card.used", "usado") : "usado";
                    label = `${maxDdLabel} ${status.config.maxDDPct}%`;
                    detail = `${status.ddUsedPct.toFixed(0)}% ${usedLabel}`;
                    progress = status.ddUsedPct;
                    fill = status.ddUsedPct >= 80 ? "bg-red-500" : (status.ddUsedPct >= 50 ? "bg-amber-500" : "bg-emerald-500");
                }
            } else if (stage === "real") {
                const status = getRealGoalStatus(account);
                if (status.hasMeta) {
                    const goalLabel = (typeof window.t === "function") ? window.t("card.goal", "Meta") : "Meta";
                    label = `${goalLabel} ${status.config.mode === "percent" ? `${status.config.value}%` : formatBalanceHistoryMoney(status.target)}`;
                    detail = `${Math.round(status.progress)}%`;
                    progress = status.progress;
                    fill = status.reached ? "bg-emerald-500" : "bg-teal-500";
                }
            } else if (stage === "fondeada") {
                const status = getFondeadaGoalStatus(account);
                label = (typeof window.t === "function") ? window.t("card.withdrawable", "Retirable") : "Retirable";
                detail = formatBalanceHistoryMoney(status.yourShare);
                progress = status.progress;
                fill = status.readyToWithdraw ? "bg-emerald-500" : "bg-indigo-500";
            } else {
                const status = getInstantGoalStatus(account);
                label = (typeof window.t === "function") ? window.t("card.withdrawable", "Retirable") : "Retirable";
                detail = formatBalanceHistoryMoney(status.yourShare);
                progress = status.progress;
                fill = status.readyToWithdraw ? "bg-emerald-500" : "bg-purple-500";
            }
            const rulesHtml = buildAccountRulesMiniHtml(account);
            if (progress === null && !rulesHtml) return "";
            const progressHtml = progress === null ? "" : `<div class="space-y-1">
                <div class="flex items-center justify-between gap-2 text-[10px] font-semibold"><span class="text-gray-500">${label}</span><span class="text-gray-300">${detail}</span></div>
                <div class="h-1.5 w-full overflow-hidden rounded-full bg-gray-800"><div class="h-full rounded-full ${fill}" style="width:${Math.max(0, Math.min(100, progress)).toFixed(1)}%"></div></div>
            </div>`;
            return `<div class="space-y-1.5">${progressHtml}${rulesHtml}</div>`;
        }

        function toggleAccountStageFields() {
            const stageInput = document.getElementById("inputAccountStage");
            if (!stageInput) return;
            const stage = stageInput.value;
            document.getElementById("accountGoalFieldsPrueba").classList.toggle("hidden", stage !== "prueba");
            document.getElementById("accountGoalFieldsReal").classList.toggle("hidden", stage !== "real");
            document.getElementById("accountGoalFieldsFondeada").classList.toggle("hidden", stage !== "fondeada");
            document.getElementById("accountGoalFieldsInstant").classList.toggle("hidden", stage !== "instant");
            document.getElementById("accountRulesSection").classList.toggle("hidden", stage === "real");
            togglePruebaPhaseFields();
            toggleAccountRuleInputs();
        }

        function togglePruebaPhaseFields() {
            const phasesSelect = document.getElementById("inputPruebaPhases");
            const phase2Field = document.getElementById("pruebaPhase2Field");
            if (!phasesSelect || !phase2Field) return;
            phase2Field.classList.toggle("hidden", phasesSelect.value !== "2");
        }

        function toggleAccountRuleInputs() {
            const master = document.getElementById("inputRulesEnabled");
            const fields = document.getElementById("accountRulesFields");
            const rulesEnabled = !master || master.checked;
            if (fields) fields.classList.toggle("hidden", !rulesEnabled);
            const pairs = [
                ["inputRuleConsistency", "inputRuleConsistencyPct"],
                ["inputRuleMinTradingDays", "inputRuleMinTradingDaysValue"],
                ["inputRuleMinProfitableDays", "inputRuleMinProfitableDaysValue"],
                ["inputRuleDailyLoss", "inputRuleDailyLossPct"]
            ];
            pairs.forEach(([checkboxId, valueId]) => {
                const checkbox = document.getElementById(checkboxId);
                const input = document.getElementById(valueId);
                if (!checkbox || !input) return;
                input.disabled = !rulesEnabled || !checkbox.checked;
                input.classList.toggle("opacity-40", input.disabled);
            });
        }

        function fillAccountStageForm(account) {
            const config = getAccountGoalConfig(account);
            document.getElementById("inputAccountStage").value = getAccountStage(account);
            const setValue = (id, value) => { document.getElementById(id).value = value === null || value === undefined || value === 0 ? "" : value; };
            setValue("inputAccountGoalTargetPct", config.prueba.targetPct);
            setValue("inputAccountGoalMaxDD", config.prueba.maxDDPct);
            document.getElementById("inputPruebaPhases").value = config.prueba.phases === 2 ? "2" : "1";
            setValue("inputPruebaTarget2", config.prueba.target2Pct);
            document.getElementById("inputAccountGoalMode").value = config.real.mode === "percent" ? "percent" : "amount";
            setValue("inputAccountGoalValue", config.real.value);
            setValue("inputAccountSplitPct", config.fondeada.splitPct);
            setValue("inputAccountBufferPct", config.fondeada.bufferPct);
            setValue("inputAccountMinWithdrawal", config.fondeada.minWithdrawal);
            setValue("inputAccountInstantSplitPct", config.instant.splitPct);
            setValue("inputAccountInstantBufferPct", config.instant.bufferPct);
            setValue("inputAccountInstantMinWithdrawal", config.instant.minWithdrawal);
            document.getElementById("inputAccountInstantMinWithdrawalMode").value = config.instant.minWithdrawalMode === "percent" ? "percent" : "amount";
            setValue("inputAccountInstantMaxDD", config.instant.maxDDPct);
            document.getElementById("inputAccountInstantDDType").value = config.instant.ddType === "trailing" ? "trailing" : "static";
            const setRule = (checkboxId, valueId, value) => {
                document.getElementById(checkboxId).checked = value > 0;
                document.getElementById(valueId).value = value > 0 ? value : "";
            };
            setRule("inputRuleConsistency", "inputRuleConsistencyPct", config.rules.consistencyPct);
            setRule("inputRuleMinTradingDays", "inputRuleMinTradingDaysValue", config.rules.minTradingDays);
            setRule("inputRuleMinProfitableDays", "inputRuleMinProfitableDaysValue", config.rules.minProfitableDays);
            setRule("inputRuleDailyLoss", "inputRuleDailyLossPct", config.rules.maxDailyLossPct);
            document.getElementById("inputRulesEnabled").checked = config.rules.consistencyPct > 0 || config.rules.minTradingDays > 0 || config.rules.minProfitableDays > 0 || config.rules.maxDailyLossPct > 0;
            const mt5LoginInput = document.getElementById("inputAccountMt5Login");
            if (mt5LoginInput) mt5LoginInput.value = account && account.mt5Login ? String(account.mt5Login) : "";
            toggleAccountStageFields();
        }

        function mt5LoginFromForm() {
            const input = document.getElementById("inputAccountMt5Login");
            return input ? input.value.trim() : "";
        }

        function readAccountStageForm(existing) {
            const num = (id, fallback) => {
                const raw = document.getElementById(id).value;
                const value = parseFloat(raw);
                if (raw === "" || !Number.isFinite(value)) return fallback;
                return Math.max(0, value);
            };
            const stageValue = document.getElementById("inputAccountStage").value;
            const stage = ACCOUNT_STAGES.includes(stageValue) ? stageValue : "real";
            const previous = getAccountGoalConfig(existing);
            const readRule = (checkboxId, valueId, fallback, max) => {
                const master = document.getElementById("inputRulesEnabled");
                if (master && !master.checked) return 0;
                const checkbox = document.getElementById(checkboxId);
                if (!checkbox || !checkbox.checked) return 0;
                const value = num(valueId, fallback);
                if (!(value > 0)) return fallback;
                return Math.min(max, value);
            };
            return {
                stage,
                mt5Login: mt5LoginFromForm(),
                goal: {
                    prueba: {
                        targetPct: num("inputAccountGoalTargetPct", 0),
                        maxDDPct: num("inputAccountGoalMaxDD", 0),
                        phases: document.getElementById("inputPruebaPhases").value === "2" ? 2 : 1,
                        target2Pct: num("inputPruebaTarget2", previous.prueba.target2Pct || 5),
                        // El avance de fases no se reinicia al editar la cuenta.
                        phase: Math.min(Math.max(1, previous.prueba.phase || 1), document.getElementById("inputPruebaPhases").value === "2" ? 2 : 1),
                        phaseStartDate: previous.prueba.phaseStartDate,
                        celebratedPhase: previous.prueba.celebratedPhase
                    },
                    real: {
                        mode: document.getElementById("inputAccountGoalMode").value === "percent" ? "percent" : "amount",
                        value: num("inputAccountGoalValue", 0)
                    },
                    fondeada: {
                        splitPct: Math.min(100, num("inputAccountSplitPct", previous.fondeada.splitPct)),
                        bufferPct: num("inputAccountBufferPct", 0),
                        minWithdrawal: num("inputAccountMinWithdrawal", 0)
                    },
                    instant: {
                        splitPct: Math.min(100, num("inputAccountInstantSplitPct", previous.instant.splitPct)),
                        bufferPct: num("inputAccountInstantBufferPct", 0),
                        minWithdrawal: num("inputAccountInstantMinWithdrawal", 0),
                        minWithdrawalMode: document.getElementById("inputAccountInstantMinWithdrawalMode").value === "percent" ? "percent" : "amount",
                        maxDDPct: num("inputAccountInstantMaxDD", 0),
                        ddType: document.getElementById("inputAccountInstantDDType").value === "trailing" ? "trailing" : "static"
                    },
                    rules: {
                        consistencyPct: readRule("inputRuleConsistency", "inputRuleConsistencyPct", 30, 100),
                        minTradingDays: readRule("inputRuleMinTradingDays", "inputRuleMinTradingDaysValue", 5, 365),
                        minProfitableDays: readRule("inputRuleMinProfitableDays", "inputRuleMinProfitableDaysValue", 3, 365),
                        maxDailyLossPct: readRule("inputRuleDailyLoss", "inputRuleDailyLossPct", 5, 100)
                    }
                }
            };
        }

        function getActiveGoalAccount() {
            if (currentMode !== "real" || isGlobalMetricsView || !activeRealAccountId) return null;
            return realAccounts.find(item => String(item.id) === String(activeRealAccountId)) || null;
        }

        function hasActiveAccountGoals() {
            if (isGlobalMetricsView) return false;
            if (currentMode === "backtesting") return false;
            const account = getActiveGoalAccount();
            if (!account) return false;
            const stage = getAccountStage(account);
            const goals = getAccountGoalConfig(account);
            const rules = getAccountRulesStatus(account);
            const rulesEnabled = Boolean(
                (rules.consistency && rules.consistency.enabled) ||
                (rules.tradingDays && rules.tradingDays.enabled) ||
                (rules.profitableDays && rules.profitableDays.enabled) ||
                (rules.dailyLoss && rules.dailyLoss.enabled)
            );

            if (stage === "prueba") {
                const p = goals.prueba || {};
                return Boolean((p.targetPct && p.targetPct > 0) || (p.maxDDPct && p.maxDDPct > 0) || rulesEnabled);
            }
            if (stage === "real") {
                const r = goals.real || {};
                return Boolean(r.value && r.value > 0);
            }
            if (stage === "fondeada") {
                const f = goals.fondeada || {};
                return Boolean((f.splitPct && f.splitPct > 0) || (f.minWithdrawal && f.minWithdrawal > 0) || rulesEnabled);
            }
            if (stage === "instant") {
                const i = goals.instant || {};
                return Boolean((i.splitPct && i.splitPct > 0) || (i.minWithdrawal && i.minWithdrawal > 0) || (i.maxDDPct && i.maxDDPct > 0) || rulesEnabled);
            }
            return false;
        }

        function updateGoalsTabVisibility() {
            const btn = document.getElementById("tab-btn-goals");
            if (!btn) return;
            // Si el usuario está en selección de cuentas ("Tus Cuentas"), en seguimiento de balances o en métricas globales, nunca mostrar Metas
            if (currentTabName === "sessions" || currentTabName === "balance-history" || isGlobalMetricsView) {
                btn.classList.add("hidden");
                return;
            }
            const isInsideAccount = currentMode === "backtesting" ? Boolean(activeSessionId) : Boolean(activeRealAccountId);
            const hasGoals = isInsideAccount && hasActiveAccountGoals();
            btn.classList.toggle("hidden", !hasGoals);

            // Si el usuario está parado en Metas pero la cuenta no tiene metas fijadas, redirigir al dashboard
            const sectionGoals = document.getElementById("section-goals");
            if (!hasGoals && sectionGoals && !sectionGoals.classList.contains("hidden")) {
                switchTab("dashboard");
            }
        }

        function renderAccountGoalPanel() {
            const panel = document.getElementById("account-goal-panel");
            if (!panel) return;
            const account = getActiveGoalAccount();
            if (!account) {
                panel.classList.add("hidden");
                panel.innerHTML = "";
                return;
            }
            panel.classList.remove("hidden");
            panel.innerHTML = buildAccountGoalPanelHtml(account);
            panel.querySelectorAll("[data-goal-action]").forEach(button => button.addEventListener("click", () => {
                const action = button.dataset.goalAction;
                if (action === "edit") editGroup(account.id);
                if (action === "withdraw") openWithdrawalModal(account.id);
                if (action === "delete-withdrawal") deleteAccountWithdrawal(account.id, button.dataset.withdrawalId);
                if (action === "advance-phase") advancePruebaPhase(account.id);
            }));
            maybeCelebratePruebaPhase(account);
        }

        // ===================== CELEBRACIÓN DE FASE SUPERADA =====================

        let celebrationAccountId = null;
        let confettiAnimationId = null;
        let confettiParticles = [];
        let confettiStopAt = 0;

        function prefersReducedMotion() {
            return typeof window.matchMedia === "function" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        }

        // Confeti propio sobre canvas (sin dependencias) para celebrar la fase superada.
        function launchConfetti() {
            const canvas = document.getElementById("confettiCanvas");
            if (!canvas) return;
            stopConfetti();
            if (prefersReducedMotion()) return;
            const ctx = canvas.getContext && canvas.getContext("2d");
            if (!ctx || typeof ctx.clearRect !== "function" || typeof ctx.fillRect !== "function") return;
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            canvas.width = Math.floor(window.innerWidth * dpr);
            canvas.height = Math.floor(window.innerHeight * dpr);
            canvas.classList.remove("hidden");
            const colors = ["#6366f1", "#10b981", "#f59e0b", "#ef4444", "#3b82f6", "#a855f7", "#22d3ee"];
            confettiParticles = Array.from({ length: 150 }, () => ({
                x: Math.random() * canvas.width,
                y: -30 * dpr - Math.random() * canvas.height * 0.35,
                vx: (Math.random() - 0.5) * 2.4 * dpr,
                vy: (1.8 + Math.random() * 2.8) * dpr,
                size: (5 + Math.random() * 6) * dpr,
                rotation: Math.random() * Math.PI,
                spin: (Math.random() - 0.5) * 0.28,
                color: colors[Math.floor(Math.random() * colors.length)]
            }));
            confettiStopAt = performance.now() + 3800;
            const step = now => {
                if (!confettiParticles.length) {
                    stopConfetti();
                    return;
                }
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                const remaining = confettiStopAt - now;
                confettiParticles.forEach(particle => {
                    particle.x += particle.vx;
                    particle.y += particle.vy;
                    particle.vy += 0.05 * dpr;
                    particle.rotation += particle.spin;
                    ctx.save();
                    ctx.translate(particle.x, particle.y);
                    ctx.rotate(particle.rotation);
                    ctx.globalAlpha = remaining < 700 ? Math.max(0, remaining / 700) : 1;
                    ctx.fillStyle = particle.color;
                    ctx.fillRect(-particle.size / 2, -particle.size / 2, particle.size, particle.size * 0.62);
                    ctx.restore();
                });
                confettiParticles = confettiParticles.filter(particle => particle.y < canvas.height + 40);
                if (now < confettiStopAt && confettiParticles.length) confettiAnimationId = requestAnimationFrame(step);
                else stopConfetti();
            };
            confettiAnimationId = requestAnimationFrame(step);
        }

        function stopConfetti() {
            if (confettiAnimationId !== null) {
                cancelAnimationFrame(confettiAnimationId);
                confettiAnimationId = null;
            }
            confettiParticles = [];
            const canvas = document.getElementById("confettiCanvas");
            if (!canvas) return;
            const ctx = canvas.getContext && canvas.getContext("2d");
            if (ctx && typeof ctx.clearRect === "function") ctx.clearRect(0, 0, canvas.width, canvas.height);
            canvas.classList.add("hidden");
        }

        // Muestra la celebración una sola vez por fase (queda registrada en la cuenta).
        function maybeCelebratePruebaPhase(account) {
            if (currentMode !== "real" || !account || celebrationAccountId !== null) return;
            if (getAccountStage(account) !== "prueba") return;
            const status = getPruebaGoalStatus(account);
            if (!status.targetReached || status.ddBusted) return;
            if (Number(status.config.celebratedPhase) === status.phase) return;
            const nextAccounts = realAccounts.map(item => String(item.id) === String(account.id)
                ? { ...item, goal: { ...(item.goal || {}), prueba: { ...((item.goal && item.goal.prueba) || {}), celebratedPhase: status.phase } } }
                : item);
            realAccounts = nextAccounts;
            dbSet(STORAGE_KEY_REAL_ACCOUNTS, realAccounts).catch(() => {});
            openPhaseCelebrationModal(account, status);
        }

        function openPhaseCelebrationModal(account, status) {
            const modal = document.getElementById("phaseCelebrationModal");
            if (!modal) return;
            celebrationAccountId = String(account.id);
            const toPhase2 = status.nextAction === "fase2";
            document.getElementById("phaseCelebrationTitle").innerHTML = `<i class="fa-solid fa-trophy text-amber-400 mr-2"></i>¡Felicidades! Superaste la fase ${status.phase}`;
            document.getElementById("phaseCelebrationAccount").textContent = account.name || "Cuenta";
            document.getElementById("phaseCelebrationSummary").innerHTML = [
                `Objetivo alcanzado: <strong class="text-white">${formatBalanceHistoryMoney(status.targetAmount)}</strong> (${status.currentTargetPct}% del inicial).`,
                `Mejor balance visto: <strong class="text-emerald-400">${formatBalanceHistoryMoney(status.bestBalance)}</strong>.`,
                toPhase2
                    ? `Si aceptás, el balance vuelve al inicial y arranca la <strong class="text-white">fase 2</strong> con un objetivo de ${status.config.target2Pct}%.`
                    : `Si aceptás, la cuenta pasa a tipo <strong class="text-white">Fondeada</strong> y el balance vuelve al inicial.`
            ].join("<br>");
            document.getElementById("btn-phase-celebration-continue").textContent = toPhase2 ? "Sí, pasar a fase 2" : "Sí, convertir a Fondeada";
            modal.classList.remove("hidden");
            launchConfetti();
        }

        function closePhaseCelebrationModal() {
            const modal = document.getElementById("phaseCelebrationModal");
            if (modal) modal.classList.add("hidden");
            stopConfetti();
            celebrationAccountId = null;
        }

        function resolvePhaseCelebration(accept) {
            const accountId = celebrationAccountId;
            closePhaseCelebrationModal();
            if (accept && accountId !== null) advancePruebaPhase(accountId);
        }

        async function advancePruebaPhase(accountId) {
            const account = realAccounts.find(item => String(item.id) === String(accountId));
            if (!account || getAccountStage(account) !== "prueba") return;
            const status = getPruebaGoalStatus(account);
            if (!status.targetReached || status.ddBusted) return;
            const toFondeada = !(status.phases === 2 && status.phase === 1);
            const nextPhase = status.phase + 1;
            const today = getLocalDateISO();
            const now = new Date();
            // Captura automática completa con el balance logrado, antes de resetear la cuenta.
            const snapshot = buildBalanceSnapshot(account.id, status.balance, today, now);
            const nextAccounts = realAccounts.map(item => {
                if (String(item.id) !== String(account.id)) return item;
                const goal = { ...(item.goal || {}) };
                const prueba = { ...(goal.prueba || {}), phaseStartDate: today };
                if (!toFondeada) prueba.phase = nextPhase;
                goal.prueba = prueba;
                return {
                    ...item,
                    stage: toFondeada ? "fondeada" : item.stage,
                    balanceActual: status.initial,
                    balanceActualAt: now.toISOString(),
                    goal
                };
            });
            const nextHistory = [...realBalanceHistory, snapshot];
            await dbSetMany([
                [STORAGE_KEY_REAL_ACCOUNTS, nextAccounts],
                [STORAGE_KEY_REAL_BALANCE_HISTORY, nextHistory]
            ]);
            realAccounts = nextAccounts;
            realBalanceHistory = nextHistory;
            renderGroups();
            if (activeRealAccountId) renderAll();
            renderRealBalanceHistory();
            await autoSaveJSONToFolder(true);
            showToast(toFondeada ? "Cuenta convertida a Fondeada: balance reiniciado" : `Fase ${nextPhase} iniciada: balance reiniciado`);
        }

        function buildAccountGoalPanelHtml(account) {
            const stage = getAccountStage(account);
            const isEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            const stageBadge = `<span class="rounded-full border px-3 py-1 text-xs font-bold ${ACCOUNT_STAGE_BADGES[stage]}"><i class="${ACCOUNT_STAGE_ICONS[stage]} mr-1"></i>${getAccountStageLabel(stage)}</span>`;
            const toneText = { ok: "text-emerald-400", warn: "text-amber-300", bad: "text-red-400", info: "text-blue-300", muted: "text-gray-300" };
            const toneFill = { ok: "bg-emerald-500", warn: "bg-amber-500", bad: "bg-red-500", info: "bg-blue-500", muted: "bg-gray-500" };
            const usageTone = pct => (pct >= 80 ? "bad" : (pct >= 50 ? "warn" : "ok"));
            const card = (title, value, sub, pct = null, tone = "muted") => `
                <div class="rounded-lg border border-main bg-gray-900/60 p-3">
                    <p class="text-[11px] font-semibold uppercase tracking-wide text-gray-400">${title}</p>
                    <p class="mt-1 text-lg font-bold ${toneText[tone]}">${value}</p>
                    ${pct === null ? "" : `<div class="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-gray-800"><div class="h-full rounded-full ${toneFill[tone]}" style="width:${Math.max(0, Math.min(100, pct)).toFixed(1)}%"></div></div>`}
                    <p class="mt-1.5 text-xs text-gray-500">${sub}</p>
                </div>`;
            const emptyHint = message => `
                <div class="rounded-lg border border-dashed border-main bg-gray-900/40 p-4 md:col-span-2">
                    <p class="text-sm font-semibold text-gray-300"><i class="fa-solid fa-bullseye mr-2 text-teal-400"></i>${message}</p>
                    <button type="button" data-goal-action="edit" class="mt-3 rounded-lg border border-main bg-gray-800 px-3 py-1.5 text-xs font-bold text-gray-200 transition hover:bg-gray-700"><i class="fa-solid fa-pen mr-1"></i>Configurar meta</button>
                </div>`;

            const editButton = `<button type="button" data-goal-action="edit" class="rounded-lg border border-main bg-gray-800 px-3 py-1.5 text-xs font-bold text-gray-200 transition hover:bg-gray-700"><i class="fa-solid fa-pen mr-1"></i>${isEn ? "Configure goal" : "Configurar meta"}</button>`;
            const withdrawButton = (stage === "fondeada" || stage === "instant")
                ? `<button type="button" data-goal-action="withdraw" class="rounded-lg border border-emerald-800 bg-emerald-900/40 px-3 py-1.5 text-xs font-bold text-emerald-300 transition hover:bg-emerald-700 hover:text-white"><i class="fa-solid fa-hand-holding-dollar mr-1"></i>${isEn ? "Log withdrawal" : "Registrar retiro"}</button>`
                : "";

            const cards = [];
            let headerHint = "";
            let headerHintLabel = "";
            let extraHtml = "";
            let advanceHeaderButton = "";

            if (stage === "prueba") {
                const status = getPruebaGoalStatus(account);
                headerHint = getBalanceProjectionHint(status);
                headerHintLabel = getBalanceHintLabel(status);
                const profitTone = status.profit > 0 ? "ok" : (status.profit < 0 ? "bad" : "muted");
                cards.push(card(
                    isEn ? "Effective Balance" : "Balance efectivo",
                    formatBalanceHistoryMoney(status.balance),
                    `${isEn ? "Initial" : "Inicial"} ${formatBalanceHistoryMoney(status.initial)} · ${status.profit >= 0 ? "+" : ""}${formatBalanceHistoryMoney(status.profit)} (${status.profitPct >= 0 ? "+" : ""}${status.profitPct.toFixed(2)}%)${getBalanceBaseLabel(status)}`,
                    null,
                    profitTone
                ));
                if (status.targetAmount > 0) {
                    const progressText = status.targetReached ? (isEn ? "Reached!" : "¡Alcanzado!") : `${Math.min(100, status.targetProgress).toFixed(0)}%`;
                    const reachedProfit = Math.max(status.profit, status.bestBalance - status.initial);
                    const subText = status.targetReached
                        ? (isEn ? `+${formatBalanceHistoryMoney(reachedProfit)} above target of ${formatBalanceHistoryMoney(status.targetAmount)} (${status.currentTargetPct}%)` : `+${formatBalanceHistoryMoney(reachedProfit)} sobre el objetivo de ${formatBalanceHistoryMoney(status.targetAmount)} (${status.currentTargetPct}%)`)
                        : (isEn ? `${formatBalanceHistoryMoney(status.targetRemaining)} remaining to ${formatBalanceHistoryMoney(status.targetAmount)} (${status.currentTargetPct}% of initial)` : `Faltan ${formatBalanceHistoryMoney(status.targetRemaining)} para ${formatBalanceHistoryMoney(status.targetAmount)} (${status.currentTargetPct}% del inicial)`);
                    const phaseTitle = status.phases === 2 ? (isEn ? ` · Phase ${status.phase} of ${status.phases}` : ` · Fase ${status.phase} de ${status.phases}`) : "";
                    cards.push(card(`${isEn ? "Profit Target" : "Objetivo de beneficio"}${phaseTitle}`, progressText, subText, status.targetProgress, status.targetReached ? "ok" : "info"));
                }
                if (status.nextAction) {
                    const advanceLabel = status.nextAction === "fase2" ? (isEn ? "Advance to Phase 2" : "Pasar a fase 2") : (isEn ? "Advance to Funded" : "Convertir a Fondeada");
                    advanceHeaderButton = `<button type="button" data-goal-action="advance-phase" class="rounded-lg border border-amber-600 bg-amber-900/40 px-3 py-1.5 text-xs font-bold text-amber-300 transition hover:bg-amber-600 hover:text-white"><i class="fa-solid fa-flag-checkered mr-1"></i>${advanceLabel}</button>`;
                }
                if (status.ddLimit !== null) {
                    const tone = usageTone(status.ddUsedPct);
                    const subText = status.ddBusted
                        ? (isEn ? `Drawdown breached (limit ${status.config.maxDDPct}%)` : `Drawdown agotado (límite ${status.config.maxDDPct}%)`)
                        : (isEn ? `Remaining cushion ${formatBalanceHistoryMoney(status.ddRemaining)} · limit ${status.config.maxDDPct}%` : `Colchón restante ${formatBalanceHistoryMoney(status.ddRemaining)} · límite ${status.config.maxDDPct}%`);
                    cards.push(card(isEn ? "Max Drawdown" : "Drawdown máximo", `${formatBalanceHistoryMoney(status.ddUsed)} / ${formatBalanceHistoryMoney(status.ddLimit)}`, subText, status.ddUsedPct, status.ddBusted ? "bad" : tone));
                }
                if (status.targetAmount === 0 && status.ddLimit === null) {
                    cards.push(emptyHint(isEn ? "Set up your challenge target to track progress" : "Configura el objetivo de tu challenge para seguir el avance"));
                }
            } else if (stage === "real") {
                const status = getRealGoalStatus(account);
                headerHint = getBalanceProjectionHint(status);
                headerHintLabel = getBalanceHintLabel(status);
                cards.push(card(
                    isEn ? "Effective Balance" : "Balance efectivo",
                    formatBalanceHistoryMoney(status.balance),
                    `${isEn ? "Initial" : "Inicial"} ${formatBalanceHistoryMoney(status.initial)} · ${status.profit >= 0 ? "+" : ""}${formatBalanceHistoryMoney(status.profit)}${getBalanceBaseLabel(status)}`,
                    null,
                    status.profit > 0 ? "ok" : (status.profit < 0 ? "bad" : "muted")
                ));
                if (status.hasMeta) {
                    const subText = status.reached
                        ? (isEn ? `Goal reached! ${formatBalanceHistoryMoney(status.balance)} of ${formatBalanceHistoryMoney(status.target)}` : `¡Meta alcanzada! ${formatBalanceHistoryMoney(status.balance)} de ${formatBalanceHistoryMoney(status.target)}`)
                        : (isEn ? `${formatBalanceHistoryMoney(status.remaining)} remaining to ${formatBalanceHistoryMoney(status.target)}${status.targetPct !== null ? ` (+${status.targetPct.toFixed(2)}% of initial)` : ""}` : `Faltan ${formatBalanceHistoryMoney(status.remaining)} para ${formatBalanceHistoryMoney(status.target)}${status.targetPct !== null ? ` (+${status.targetPct.toFixed(2)}% del inicial)` : ""}`);
                    cards.push(card(isEn ? "Personal Goal" : "Meta personal", status.reached ? (isEn ? "Achieved!" : "¡Cumplida!") : `${Math.round(status.progress)}%`, subText, status.progress, status.reached ? "ok" : "info"));
                } else {
                    cards.push(emptyHint(isEn ? "Set a personal goal for this account" : "Fija una meta personal para esta cuenta"));
                }
            } else if (stage === "fondeada") {
                const status = getFondeadaGoalStatus(account);
                headerHint = getBalanceProjectionHint(status);
                headerHintLabel = getBalanceHintLabel(status);
                cards.push(card(
                    isEn ? "Effective Balance" : "Balance efectivo",
                    formatBalanceHistoryMoney(status.balance),
                    `${isEn ? "Initial" : "Inicial"} ${formatBalanceHistoryMoney(status.initial)}${getBalanceBaseLabel(status)}`,
                    null,
                    status.balance >= status.initial ? "ok" : "muted"
                ));
                cards.push(card(
                    isEn ? "Withdrawable share" : "Tu parte retirable",
                    formatBalanceHistoryMoney(status.yourShare),
                    `${isEn ? "Withdrawable profit" : "Beneficio retirable"} ${formatBalanceHistoryMoney(status.availableProfit)} · Split ${status.config.splitPct}% · ${isEn ? "Buffer" : "Colchón"} ${formatBalanceHistoryMoney(status.buffer)}`,
                    null,
                    status.yourShare > 0 ? "ok" : "muted"
                ));
                if (status.minWithdrawal > 0) {
                    const subText = status.readyToWithdraw
                        ? (isEn ? `Ready: your share ${formatBalanceHistoryMoney(status.yourShare)} exceeds minimum of ${formatBalanceHistoryMoney(status.minWithdrawal)}` : `Listo: tu parte ${formatBalanceHistoryMoney(status.yourShare)} supera el mínimo de ${formatBalanceHistoryMoney(status.minWithdrawal)}`)
                        : (isEn ? `${formatBalanceHistoryMoney(status.missingForMin)} remaining for minimum of ${formatBalanceHistoryMoney(status.minWithdrawal)}` : `Faltan ${formatBalanceHistoryMoney(status.missingForMin)} para el mínimo de ${formatBalanceHistoryMoney(status.minWithdrawal)}`);
                    cards.push(card(isEn ? "Next Withdrawal" : "Próximo retiro", status.readyToWithdraw ? (isEn ? "Ready to withdraw" : "Listo para retirar") : `${Math.round(status.progress)}%`, subText, status.progress, status.readyToWithdraw ? "ok" : "info"));
                }
                cards.push(card(
                    isEn ? "Total withdrawn" : "Total retirado",
                    formatBalanceHistoryMoney(status.totalWithdrawn),
                    `${status.withdrawals.length} ${status.withdrawals.length === 1 ? (isEn ? "withdrawal logged" : "retiro registrado") : (isEn ? "withdrawals logged" : "retiros registrados")}`,
                    null,
                    status.totalWithdrawn > 0 ? "ok" : "muted"
                ));
                if (status.withdrawals.length) {
                    const rows = [...status.withdrawals]
                        .sort((a, b) => String(b.fecha || "").localeCompare(String(a.fecha || "")))
                        .map(item => `
                            <div class="flex items-center justify-between gap-2 rounded border border-main bg-gray-900/60 px-2.5 py-1.5 text-xs">
                                <span class="text-gray-400">${formatFondeoDate(item.fecha)}</span>
                                <span class="font-semibold text-white">${formatBalanceHistoryMoney(item.amount)}</span>
                                <button type="button" data-goal-action="delete-withdrawal" data-withdrawal-id="${escapeGalleryHtml(item.id)}" class="text-gray-500 transition hover:text-red-400" title="Eliminar retiro"><i class="fa-solid fa-trash"></i></button>
                            </div>`).join("");
                    extraHtml = `<div class="border-t border-main pt-3">
                        <p class="mb-2 text-[11px] font-semibold uppercase tracking-wide text-gray-400">${isEn ? "Logged Withdrawals" : "Retiros registrados"}</p>
                        <div class="max-h-40 space-y-1 overflow-y-auto pr-1">${rows}</div>
                    </div>`;
                }
            } else {
                const status = getInstantGoalStatus(account);
                headerHint = getBalanceProjectionHint(status);
                headerHintLabel = getBalanceHintLabel(status);
                cards.push(card(
                    isEn ? "Effective Balance" : "Balance efectivo",
                    formatBalanceHistoryMoney(status.balance),
                    `${isEn ? "Initial" : "Inicial"} ${formatBalanceHistoryMoney(status.initial)}${getBalanceBaseLabel(status)}`,
                    null,
                    status.balance >= status.initial ? "ok" : "muted"
                ));
                cards.push(card(
                    isEn ? "Withdrawable share" : "Tu parte retirable",
                    formatBalanceHistoryMoney(status.yourShare),
                    `${isEn ? "Withdrawable profit" : "Beneficio retirable"} ${formatBalanceHistoryMoney(status.availableProfit)} · Split ${status.config.splitPct}% · ${isEn ? "Buffer" : "Colchón"} ${formatBalanceHistoryMoney(status.buffer)}`,
                    null,
                    status.yourShare > 0 ? "ok" : "muted"
                ));
                if (status.minWithdrawal > 0) {
                    const minLabel = status.minWithdrawalPctMode
                        ? `${status.config.minWithdrawal}% ${isEn ? "of initial" : "del inicial"} (${formatBalanceHistoryMoney(status.minWithdrawal)})`
                        : formatBalanceHistoryMoney(status.minWithdrawal);
                    const subText = status.readyToWithdraw
                        ? (isEn ? `Ready: your share ${formatBalanceHistoryMoney(status.yourShare)} exceeds minimum of ${minLabel}` : `Listo: tu parte ${formatBalanceHistoryMoney(status.yourShare)} supera el mínimo de ${minLabel}`)
                        : (isEn ? `${formatBalanceHistoryMoney(status.missingForMin)} remaining for minimum of ${minLabel}` : `Faltan ${formatBalanceHistoryMoney(status.missingForMin)} para el mínimo de ${minLabel}`);
                    cards.push(card(isEn ? "Next Withdrawal" : "Próximo retiro", status.readyToWithdraw ? (isEn ? "Ready to withdraw" : "Listo para retirar") : `${Math.round(status.progress)}%`, subText, status.progress, status.readyToWithdraw ? "ok" : "info"));
                }
                if (status.ddLimit !== null) {
                    const tone = usageTone(status.ddUsedPct);
                    const ddTypeLabel = status.trailing ? (isEn ? "trailing from peak" : "trailing sobre el pico") : (isEn ? "fixed from initial" : "fijo sobre el inicial");
                    const subText = status.ddBusted
                        ? (isEn ? `Drawdown breached (${ddTypeLabel}, limit ${status.config.maxDDPct}%)` : `Drawdown agotado (${ddTypeLabel}, límite ${status.config.maxDDPct}%)`)
                        : (isEn ? `Remaining cushion ${formatBalanceHistoryMoney(status.ddRemaining)} · ${ddTypeLabel} · limit ${status.config.maxDDPct}%` : `Colchón restante ${formatBalanceHistoryMoney(status.ddRemaining)} · ${ddTypeLabel} · límite ${status.config.maxDDPct}%`);
                    cards.push(card(isEn ? "Max Drawdown" : "Drawdown máximo", `${formatBalanceHistoryMoney(status.ddUsed)} / ${formatBalanceHistoryMoney(status.ddLimit)}`, subText, status.ddUsedPct, status.ddBusted ? "bad" : tone));
                }
                cards.push(card(
                    isEn ? "Total withdrawn" : "Total retirado",
                    formatBalanceHistoryMoney(status.totalWithdrawn),
                    `${status.withdrawals.length} ${status.withdrawals.length === 1 ? (isEn ? "withdrawal logged" : "retiro registrado") : (isEn ? "withdrawals logged" : "retiros registrados")}`,
                    null,
                    status.totalWithdrawn > 0 ? "ok" : "muted"
                ));
                if (status.withdrawals.length) {
                    const rows = [...status.withdrawals]
                        .sort((a, b) => String(b.fecha || "").localeCompare(String(a.fecha || "")))
                        .map(item => `
                            <div class="flex items-center justify-between gap-2 rounded border border-main bg-gray-900/60 px-2.5 py-1.5 text-xs">
                                <span class="text-gray-400">${formatFondeoDate(item.fecha)}</span>
                                <span class="font-semibold text-white">${formatBalanceHistoryMoney(item.amount)}</span>
                                <button type="button" data-goal-action="delete-withdrawal" data-withdrawal-id="${escapeGalleryHtml(item.id)}" class="text-gray-500 transition hover:text-red-400" title="Eliminar retiro"><i class="fa-solid fa-trash"></i></button>
                            </div>`).join("");
                    extraHtml = `<div class="border-t border-main pt-3">
                        <p class="mb-2 text-[11px] font-semibold uppercase tracking-wide text-gray-400">${isEn ? "Logged Withdrawals" : "Retiros registrados"}</p>
                        <div class="max-h-40 space-y-1 overflow-y-auto pr-1">${rows}</div>
                    </div>`;
                }
            }

            // Reglas opcionales: aplican a fase de prueba, fondeada e instant (no a cuentas reales).
            if (stage !== "real") {
                const rules = getAccountRulesStatus(account);
                if (rules.consistency.enabled) {
                    const ratioText = rules.consistency.ratio === null ? "—" : `${rules.consistency.ratio.toFixed(0)}%`;
                    let subText = "";
                    let tone = "muted";
                    if (rules.consistency.state === "sin-operaciones") {
                        subText = isEn ? "Insufficient data to verify yet: account has no trades logged." : "Sin datos suficientes para comprobar ahora: la cuenta todavía no tiene operaciones registradas.";
                    } else if (rules.consistency.state === "en-perdidas") {
                        subText = isEn ? "Account is in drawdown: consistency is evaluated when profitable." : "La cuenta está en pérdidas: la consistencia se evalúa cuando haya beneficio.";
                    } else if (rules.consistency.state === "sin-base") {
                        subText = isEn ? "Insufficient data: trades total less than 1% of initial balance, ratio not yet representative." : "Sin datos suficientes: las operaciones suman menos del 1% del inicial, el ratio no es representativo todavía.";
                    } else {
                        subText = isEn ? `Best day represents ${rules.consistency.ratio.toFixed(0)}% of total profit · limit ${rules.consistency.limit}%` : `El mejor día representa ${rules.consistency.ratio.toFixed(0)}% del beneficio total · límite ${rules.consistency.limit}%`;
                        tone = rules.consistency.ok ? "ok" : "bad";
                    }
                    cards.push(card(isEn ? "Consistency" : "Consistencia", `${ratioText} / ${rules.consistency.limit}%`, subText, null, tone));
                }
                if (rules.tradingDays.enabled) {
                    const pct = Math.min(100, (rules.tradingDays.count / rules.tradingDays.min) * 100);
                    cards.push(card(isEn ? "Trading Days" : "Días de trading", `${rules.tradingDays.count} / ${rules.tradingDays.min}`, isEn ? "Days with trades logged on the account" : "Días con operaciones cargadas en la cuenta", pct, rules.tradingDays.ok ? "ok" : "warn"));
                }
                if (rules.profitableDays.enabled) {
                    const pct = Math.min(100, (rules.profitableDays.count / rules.profitableDays.min) * 100);
                    cards.push(card(isEn ? "Profitable Days" : "Días rentables", `${rules.profitableDays.count} / ${rules.profitableDays.min}`, isEn ? "Days with positive net outcome" : "Días con resultado neto positivo", pct, rules.profitableDays.ok ? "ok" : "warn"));
                }
                if (rules.dailyLoss.enabled) {
                    const pct = rules.dailyLoss.limit > 0 ? Math.min(100, (rules.dailyLoss.usedPct / rules.dailyLoss.limit) * 100) : 0;
                    cards.push(card(isEn ? "Daily Loss Limit" : "Límite de pérdida diaria", `${rules.dailyLoss.usedPct.toFixed(2)}% / ${rules.dailyLoss.limit}%`, isEn ? "Worst day recorded on the account" : "Peor día registrado en la cuenta", null, rules.dailyLoss.ok ? (pct >= 60 ? "warn" : "ok") : "bad"));
                }
            }

            const hintHtml = headerHintLabel
                ? `<span class="rounded-full border border-amber-800 bg-amber-900/30 px-3 py-1 text-[11px] font-semibold text-amber-300" title="${escapeGalleryHtml(headerHint)}"><i class="fa-solid fa-circle-info mr-1"></i>${escapeGalleryHtml(headerHintLabel)}</span>`
                : "";
            return `<div class="space-y-3 rounded-xl border border-main bg-card p-4 shadow">
                <div class="flex flex-wrap items-center justify-between gap-3">
                    <div class="flex flex-wrap items-center gap-2">${stageBadge}${hintHtml}</div>
                    <div class="flex flex-wrap gap-2">${editButton}${advanceHeaderButton}${withdrawButton}</div>
                </div>
                <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">${cards.join("")}</div>
                ${extraHtml}
            </div>`;
        }

        function openWithdrawalModal(accountId) {
            const account = realAccounts.find(item => String(item.id) === String(accountId));
            if (!account) return;
            document.getElementById("withdrawalModalAccount").textContent = account.name || "Cuenta";
            document.getElementById("inputWithdrawalAccountId").value = String(account.id);
            document.getElementById("inputWithdrawalDate").value = getLocalDateISO();
            const status = getAccountStage(account) === "instant" ? getInstantGoalStatus(account) : getFondeadaGoalStatus(account);
            document.getElementById("inputWithdrawalAmount").value = status.yourShare > 0 ? status.yourShare.toFixed(2) : "";
            document.getElementById("inputWithdrawalDeduct").checked = parseOptionalBalance(account.balanceActual) !== null;
            document.getElementById("withdrawalModal").classList.remove("hidden");
        }

        function closeWithdrawalModal() {
            document.getElementById("withdrawalModal").classList.add("hidden");
        }

        async function saveAccountWithdrawal(event) {
            event.preventDefault();
            const accountId = document.getElementById("inputWithdrawalAccountId").value;
            const account = realAccounts.find(item => String(item.id) === String(accountId));
            if (!account) return;
            const amount = parseFloat(document.getElementById("inputWithdrawalAmount").value);
            if (!(amount > 0)) {
                showToast("Ingresa un monto mayor a 0", true);
                return;
            }
            const fecha = document.getElementById("inputWithdrawalDate").value || getLocalDateISO();
            const deduct = document.getElementById("inputWithdrawalDeduct").checked;
            const nextAccounts = realAccounts.map(item => {
                if (String(item.id) !== String(account.id)) return item;
                const updated = {
                    ...item,
                    withdrawals: [...getAccountWithdrawals(item), { id: Date.now(), fecha, amount: Math.round(amount * 100) / 100 }]
                };
                if (deduct) {
                    const actual = parseOptionalBalance(item.balanceActual);
                    if (actual !== null) updated.balanceActual = Math.round((actual - amount) * 100) / 100;
                }
                return updated;
            });
            await dbSet(STORAGE_KEY_REAL_ACCOUNTS, nextAccounts);
            realAccounts = nextAccounts;
            closeWithdrawalModal();
            renderGroups();
            if (activeRealAccountId) renderAll();
            const updatedAccount = realAccounts.find(item => String(item.id) === String(account.id));
            const actualInput = document.getElementById("dashboardBalanceActual");
            if (updatedAccount && actualInput && String(activeRealAccountId) === String(account.id)) {
                const actual = parseOptionalBalance(updatedAccount.balanceActual);
                actualInput.value = actual === null ? "" : actual;
            }
            await autoSaveJSONToFolder();
            if (typeof triggerCloudSave === 'function') triggerCloudSave();
            showToast("Retiro registrado");
        }

        async function deleteAccountWithdrawal(accountId, withdrawalId) {
            const account = realAccounts.find(item => String(item.id) === String(accountId));
            if (!account) return;
            if (!confirm("¿Eliminar este retiro del histórico? El balance de la cuenta no se modificará.")) return;
            const nextAccounts = realAccounts.map(item => String(item.id) === String(accountId)
                ? { ...item, withdrawals: getAccountWithdrawals(item).filter(entry => String(entry.id) !== String(withdrawalId)) }
                : item);
            await dbSet(STORAGE_KEY_REAL_ACCOUNTS, nextAccounts);
            realAccounts = nextAccounts;
            renderGroups();
            if (activeRealAccountId) renderAll();
            await autoSaveJSONToFolder();
            if (typeof triggerCloudSave === 'function') triggerCloudSave();
            showToast("Retiro eliminado del histórico");
        }

        // "Seguimiento de balances" es global: no se muestra dentro de las métricas de una cuenta
        // ni dentro de la vista de un grupo de cuentas (ahí hay panel de balances propio).
        function isBalanceHistoryTabVisible() {
            if (currentMode !== "real") return false;
            if (activeAccountGroupId !== null) return false;
            const inAccountMetrics = Boolean(activeRealAccountId) && !isGlobalMetricsView && currentTabName !== "sessions" && currentTabName !== "balance-history";
            return !inAccountMetrics;
        }

        function updateBalanceHistoryTabVisibility() {
            const button = document.getElementById("tab-btn-balance-history");
            if (!button) return;
            button.classList.toggle("hidden", !isBalanceHistoryTabVisible());
        }

        function switchTab(tab) {
            if (tab !== "sessions" && checkExpiredLockdownBlock()) return;
            if (tab === "goals" && (currentTabName === "sessions" || currentTabName === "balance-history" || isGlobalMetricsView || !hasActiveAccountGoals())) {
                showToast("Esta cuenta no tiene metas configuradas", true);
                switchTab(currentTabName === "sessions" || currentTabName === "balance-history" ? currentTabName : "dashboard");
                return;
            }
            if (tab === "balance-history" && !isBalanceHistoryTabVisible()) {
                showToast(currentMode !== "real" ? "El seguimiento de balances solo está disponible en cuentas reales" : "El seguimiento de balances es global: volvé a Cuentas Reales para verlo", true);
                switchTab("sessions");
                return;
            }
            if (tab === 'sessions') {
                if (isGlobalMetricsView) setGlobalMetricsView(false);
                activeRealAccountId = null;
                activeSessionId = null;
                ['dashboard', 'goals', 'journal', 'monthly', 'calendar', 'gallery'].forEach(t => {
                    const b = document.getElementById(`tab-btn-${t}`);
                    if (b) b.classList.add('hidden');
                });
            }
            ['sessions', 'balance-history', 'dashboard', 'goals', 'journal', 'monthly', 'calendar', 'gallery'].forEach(t => {
                document.getElementById(`section-${t}`).classList.add('hidden');
                const btn = document.getElementById(`tab-btn-${t}`);
                if (btn) {
                    btn.classList.remove('border-green-500', 'border-blue-500', 'text-green-400', 'text-blue-400', 'font-bold');
                    btn.classList.add('border-transparent', 'text-gray-400');
                }
            });
            document.getElementById(`section-${tab}`).classList.remove('hidden');
            const activeBtn = document.getElementById(`tab-btn-${tab}`);
            const isBT = currentMode === 'backtesting';
            activeBtn.classList.remove('border-transparent', 'text-gray-400');
            activeBtn.classList.add(isBT ? 'border-blue-500' : 'border-green-500', isBT ? 'text-blue-400' : 'text-green-400', 'font-bold');
            
            if(tab === 'sessions' || tab === 'balance-history') {
                const badge = document.getElementById('active-account-badge');
                if (badge) badge.classList.add('hidden');
                const btnTrade = document.getElementById('btn-new-trade');
                const btnTradeWrap = document.getElementById('btn-new-trade-wrap');
                if (btnTrade) btnTrade.style.display = 'none';
                if (btnTradeWrap) btnTradeWrap.style.display = 'none';
            } else {
                if (isGlobalMetricsView || activeRealAccountId || activeSessionId) {
                    const badge = document.getElementById('active-account-badge');
                    if (badge) badge.classList.remove('hidden');
                    const btnTrade = document.getElementById('btn-new-trade');
                    const btnTradeWrap = document.getElementById('btn-new-trade-wrap');
                    if (!isGlobalMetricsView && (activeRealAccountId || activeSessionId)) {
                        if (btnTrade) btnTrade.style.display = 'inline-flex';
                        if (btnTradeWrap) btnTradeWrap.style.display = 'block';
                    }
                }
            }
            
            if(tab !== 'sessions' && tab !== 'balance-history' && !isGlobalMetricsView && (!activeRealAccountId && !activeSessionId)) { switchTab('sessions'); showToast("Entra a una cuenta primero", true); return; }
            if (tab === "balance-history") {
                if (currentMode === "real") {
                    setGlobalMetricsView(true);
                    ['dashboard', 'journal', 'monthly', 'calendar', 'gallery'].forEach(t => {
                        const b = document.getElementById(`tab-btn-${t}`);
                        if (b) b.classList.remove('hidden');
                    });
                    syncGlobalMetricsFromTrades().then(() => {
                        renderAll();
                    }).catch(console.error);
                }
                renderRealBalanceHistory();
            }
            if (tab === 'monthly') {
                const root = document.documentElement;
                const previousScrollBehavior = root.style.scrollBehavior;
                root.style.scrollBehavior = "auto";
                window.scrollTo(0, 0);
                root.style.scrollBehavior = previousScrollBehavior;
                requestAnimationFrame(fitMonthlyCalendarGrid);
            }
            if (tab === 'calendar') {
                renderDailyCalendar();
                requestAnimationFrame(fitDailyCalendarGrid);
            }
            if (tab === 'sessions' && groupBalanceChartInstance) {
                requestAnimationFrame(() => { if (groupBalanceChartInstance) groupBalanceChartInstance.resize(); });
            }
            if (tab === 'dashboard' && currentMode === 'backtesting') {
                renderFondeoPanel();
            }
            currentTabName = tab;
            updateBalanceHistoryTabVisibility();
            updateGoalsTabVisibility();
        }

        function configureTradePairField(sessionId = null, fallbackPair = "") {
            const input = document.getElementById("inputPar");
            const label = document.getElementById("tradePairLabel");
            const managerButton = document.getElementById("tradePairManagerButton");
            if (currentMode !== "backtesting") {
                input.disabled = false;
                if (label) {
                    label.textContent = (typeof window.t === "function") ? window.t("modal_trade.pair_label", "Activo / Par") : "Activo / Par";
                    label.setAttribute("data-i18n", "modal_trade.pair_label");
                }
                managerButton.classList.remove("hidden");
                return;
            }

            const session = backtestSessions.find(item => String(item.id) === String(sessionId));
            const pair = String(session?.pair || fallbackPair || "").toUpperCase();
            if (pair && !Array.from(input.options).some(option => option.value === pair)) {
                input.innerHTML += `<option value="${pair}">${pair}</option>`;
            }
            if (pair) input.value = pair;
            input.disabled = true;
            if (label) {
                label.textContent = (typeof window.t === "function") ? window.t("modal_trade.pair_fixed", "Activo / Par (fijo de la sesión)") : "Activo / Par (fijo de la sesión)";
                label.setAttribute("data-i18n", "modal_trade.pair_fixed");
            }
            managerButton.classList.add("hidden");
        }

        function openTradeModal(id = null, latestMultiEntryId = null) {
            if (checkExpiredLockdownBlock()) return;
            editingLatestMultiEntryId = latestMultiEntryId;
            clearEditReplicatedContext();
            isGlobalTradeContext = false;
            sessionFieldManuallyEdited = false;
            
            document.getElementById("tradeForm").reset();
            document.getElementById("tradeId").value = "";
            configureRiskInputForMode();
            const modalTitleEl = document.getElementById("modalTitle");
            const newTitle = (typeof window.t === 'function') ? window.t('modal_trade.title_new', 'Registrar Nueva Operación') : 'Registrar Nueva Operación';
            if (modalTitleEl) modalTitleEl.innerHTML = `<i class="fa-solid fa-pen-to-square ${currentMode === 'backtesting' ? 'text-blue-500' : 'text-green-500'}"></i> <span data-i18n="modal_trade.title_new">${newTitle}</span>`;
            document.getElementById("quickTradeAlert").classList.add('hidden');
            document.getElementById("globalTradeSelectButton").classList.add("hidden");
            document.getElementById("globalTradeAccountPanel").classList.add("hidden");
            updateMt5TradeHint(null);
            currentUploadedImagesAntes = []; currentUploadedImagesDespues = [];
            document.getElementById("imagesPreviewAntes").innerHTML = ""; document.getElementById("imagesPreviewDespues").innerHTML = "";
            const fnA = document.getElementById("fileNameAntes");
            if (fnA) {
                fnA.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                fnA.setAttribute("data-i18n", "modal_trade.no_file_selected");
            }
            const fnD = document.getElementById("fileNameDespues");
            if (fnD) {
                fnD.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                fnD.setAttribute("data-i18n", "modal_trade.no_file_selected");
            }
            document.getElementById("parcialCustomContainer").classList.add("hidden");
            quickTradeContextId = null;
            configureTradePairField();
            configureTradeFondeoPhaseField(quickTradeContextId || activeSessionId, null);

            if (id) {
                const t = latestMultiEntryId
                    ? trades.find(x => String(x.id) === String(id) && x.multiEntryId === latestMultiEntryId)
                    : (getBaseTrades().find(x => String(x.id) === String(id)) || trades.find(x => String(x.id) === String(id)));
                if (t) {
                    document.getElementById("tradeId").value = t.id;
                    const editTitle = (typeof window.t === 'function') ? window.t('modal_trade.title_edit', 'Editar Operación') : 'Editar Operación';
                    if (modalTitleEl) modalTitleEl.innerHTML = `<i class="fa-solid fa-pen-to-square text-amber-500"></i> <span data-i18n="modal_trade.title_edit">${editTitle}</span>`;
                    document.getElementById("inputFecha").value = t.fecha;
                    document.getElementById("inputHora").value = t.hora;
                    
                    const parEl = document.getElementById("inputPar");
                    if(t.par && !Array.from(parEl.options).some(o => o.value === t.par)) {
                        parEl.innerHTML += `<option value="${t.par}">${t.par}</option>`;
                    }
                    parEl.value = t.par || "EURUSD";
                    if (currentMode === "backtesting") {
                        configureTradePairField(t.sessionId, t.par);
                        configureTradeFondeoPhaseField(t.sessionId, t);
                    }
                    
                    document.getElementById("inputSesion").value = normalizeSessionName(t.sesion);
                    document.getElementById("inputTendencia").value = t.tendencia;
                    document.getElementById("inputPipsSL").value = t.pipsSL;
                    document.getElementById("inputPipsTP").value = t.pipsTP;
                    document.getElementById("inputRR").value = t.rr;
                    document.getElementById("inputOrden").value = t.orden;
                    setTradeRiskValue(t.riesgo);
                    document.getElementById("inputEstado").value = t.estado;
                    document.getElementById("inputNotaAntes").value = t.notaAntes || "";
                    document.getElementById("inputNotaDespues").value = t.notaDespues || "";
                    document.getElementById("inputLinkAntes").value = t.linkAntes || "";
                    document.getElementById("inputLinkDespues").value = t.linkDespues || "";
                    updateMt5TradeHint(t.mt5);

                    if(t.estado === 'Parcial' && t.resultadoParcial !== undefined) {
                        document.getElementById("parcialCustomContainer").classList.remove("hidden");
                        document.getElementById("inputResultadoParcial").value = t.resultadoParcial;
                    }
                    if (t.imagenesAntes) { currentUploadedImagesAntes = [...t.imagenesAntes]; renderImagePreviewsAntes(); }
                    if (t.imagenesDespues) { currentUploadedImagesDespues = [...t.imagenesDespues]; renderImagePreviewsDespues(); }

                    const linkedTrades = getEditReplicatedMembers(t);
                    if (linkedTrades.length > 1) {
                        editReplicatedSourceId = String(t.id);
                        editReplicatedMembers = linkedTrades;
                        editReplicatedSelectedIds = latestMultiEntryId
                            ? linkedTrades.map(trade => String(trade.id))
                            : [editReplicatedSourceId];
                        editReplicatedSelectionConfirmed = true;
                        document.getElementById("editReplicatedAlert").classList.remove("hidden");
                        renderEditReplicatedSelector();
                        updateEditReplicatedSummary();
                    }
                }
            } else {
                if (currentMode === "backtesting") {
                    document.getElementById("inputFecha").value = getBacktestEntryReferenceDate(activeSessionId) || new Date().toISOString().split('T')[0];
                    document.getElementById("inputHora").value = "09:00";
                    applyBacktestSessionSuggestion();
                } else {
                    setRealTradeTimeDefaults();
                }
                
                const list = currentMode === 'real' ? realAccounts : backtestSessions;
                const item = list.find(x => x.id === (currentMode === 'real' ? activeRealAccountId : activeSessionId));
                if (item && item.pair) document.getElementById("inputPar").value = item.pair;
                if (currentMode === "backtesting") {
                    configureTradePairField(activeSessionId, item?.pair);
                    configureTradeFondeoPhaseField(activeSessionId, null);
                }
            }
            calculateRR();
            calculatePositionSize();
            document.getElementById("tradeModal").classList.remove("hidden");
        }

        function closeTradeModal() { 
            document.getElementById("tradeModal").classList.add("hidden"); 
            isGlobalTradeContext = false;
            editingLatestMultiEntryId = null;
            globalMetricsEditingEntryId = null;
            clearEditReplicatedContext();
        }

        function toggleParcialInput() { document.getElementById("parcialCustomContainer").classList.toggle("hidden", document.getElementById("inputEstado").value !== "Parcial"); }

        function getTradeRiskValue() {
            const selectedRisk = document.getElementById("inputRiesgo").value;
            const riskValue = currentMode === "real" && selectedRisk === "custom"
                ? parseFloat(document.getElementById("inputRiesgoPersonalizado").value)
                : parseFloat(selectedRisk);
            return Number.isFinite(riskValue) ? riskValue : 0;
        }

        function handleRiskSelection() {
            const isCustomRisk = currentMode === "real" && document.getElementById("inputRiesgo").value === "custom";
            const customContainer = document.getElementById("customRiskContainer");
            const customInput = document.getElementById("inputRiesgoPersonalizado");
            customContainer.classList.toggle("hidden", !isCustomRisk);
            customInput.required = isCustomRisk;
            calculatePositionSize();
        }

        function configureRiskInputForMode() {
            const isReal = currentMode === "real";
            const riskSelect = document.getElementById("inputRiesgo");
            document.getElementById("customRiskOption").hidden = !isReal;
            if (!isReal && riskSelect.value === "custom") riskSelect.value = "1.0";
            if (!isReal) document.getElementById("inputRiesgoPersonalizado").value = "";
            handleRiskSelection();
        }

        function setTradeRiskValue(value) {
            const riskSelect = document.getElementById("inputRiesgo");
            const customInput = document.getElementById("inputRiesgoPersonalizado");
            const parsedRisk = Number(value);
            const matchingOption = Array.from(riskSelect.options).find(option => Number(option.value) === parsedRisk);
            if (currentMode === "real" && parsedRisk > 0 && !matchingOption) {
                riskSelect.value = "custom";
                customInput.value = parsedRisk;
            } else {
                riskSelect.value = matchingOption ? matchingOption.value : "1.0";
                customInput.value = "";
            }
            handleRiskSelection();
        }

        function calculateRR() {
            const sl = parseFloat(document.getElementById("inputPipsSL").value), tp = parseFloat(document.getElementById("inputPipsTP").value);
            document.getElementById("inputRR").value = (sl > 0 && tp > 0) ? (tp / sl).toFixed(2) : "0.00";
            calculatePositionSize();
        }

        function getPipValuePerLot(pair) {
            const symbol = (pair || "").toUpperCase().replace(/[^A-Z0-9]/g, "");
            const commonValues = {
                EURUSD: 10, GBPUSD: 10, AUDUSD: 10, NZDUSD: 10,
                USDJPY: 6.7, GBPJPY: 6.7, USDCAD: 7.4, USDCHF: 11.2,
                XAUUSD: 1, US30: 1, US100: 1, BTCUSD: 1
            };
            if (commonValues[symbol]) return commonValues[symbol];
            if (symbol.endsWith("USD") && symbol.length === 6) return 10;
            return null;
        }

        function getEntrySizingBalance(groupId = null) {
            const selectedId = groupId || quickTradeContextId || (currentMode === "real" ? activeRealAccountId : activeSessionId);
            const groups = currentMode === "real" ? realAccounts : backtestSessions;
            const group = groups.find(item => item.id === selectedId);
            if (!group) return getActiveInitialBalance();
            // El riesgo (%) siempre se calcula sobre el Balance Inicial, nunca sobre el Balance Actual.
            return currentMode === "real" ? getRealInitialBalance(group) : (parseFloat(group.balance) || 10000);
        }

        function calculateLotSize(pair, stopPips, riskPct, balance) {
            const sl = parseFloat(stopPips), risk = parseFloat(riskPct), accountBalance = parseFloat(balance);
            const pipValue = getPipValuePerLot(pair);
            if (!pipValue || !(sl > 0) || !(risk > 0) || !(accountBalance > 0)) return null;
            const rawLots = (accountBalance * (risk / 100)) / (sl * pipValue);
            const roundedLots = Math.floor((rawLots + 1e-9) * 100) / 100;
            return roundedLots >= 0.01 ? roundedLots : null;
        }

        function calculatePositionSize() {
            const output = document.getElementById("inputLotajeCalc");
            const help = document.getElementById("inputLotajeHelp");
            if (!output || !help) return null;
            if (isGlobalTradeContext) {
                output.textContent = (typeof window.t === "function") ? window.t("modal_trade.calc_per_account", "Por cuenta") : "Por cuenta";
                help.textContent = (typeof window.t === "function") ? window.t("modal_trade.calc_per_account_help", "La cantidad se calcula por separado usando el balance de cada cuenta.") : "La cantidad se calcula por separado usando el balance de cada cuenta.";
                return null;
            }
            const pair = document.getElementById("inputPar").value;
            const sl = parseFloat(document.getElementById("inputPipsSL").value);
            const risk = getTradeRiskValue();
            const balance = getEntrySizingBalance();
            const pipValue = getPipValuePerLot(pair);
            const lotSize = calculateLotSize(pair, sl, risk, balance);
            if (!pipValue) {
                output.textContent = (typeof window.t === "function") ? window.t("modal_trade.calc_na", "N/D") : "N/D";
                help.textContent = (typeof window.t === "function") ? window.t("modal_trade.calc_no_spec", "No hay una especificación automática para este activo.") : "No hay una especificación automática para este activo.";
            } else if (!(sl > 0)) {
                output.textContent = "—";
                help.textContent = (typeof window.t === "function") ? window.t("modal_trade.calc_enter_sl", "Ingresa el stop loss para calcular el tamaño.") : "Ingresa el stop loss para calcular el tamaño.";
            } else if (!lotSize) {
                output.textContent = "< 0.01";
                const minLotHelp = (typeof window.t === "function") ? window.t("modal_trade.calc_min_lots", "El tamaño mínimo calculado es menor a 0.01 lotes. Riesgo: $") : "El tamaño mínimo calculado es menor a 0.01 lotes. Riesgo: $";
                help.textContent = `${minLotHelp}${(balance * risk / 100).toFixed(2)}.`;
            } else {
                const lotsUnit = (typeof window.t === "function") ? window.t("modal_trade.calc_lots", "lotes") : "lotes";
                const riskApprox = (typeof window.t === "function") ? window.t("modal_trade.calc_risk_approx", "Riesgo aprox.") : "Riesgo aprox.";
                const pipValText = (typeof window.t === "function") ? window.t("modal_trade.calc_pip_value", "valor pip asumido:") : "valor pip asumido:";
                const perLot = (typeof window.t === "function") ? window.t("modal_trade.calc_per_lot", "/lote") : "/lote";
                output.textContent = `${lotSize.toFixed(2)} ${lotsUnit}`;
                help.textContent = `${riskApprox} $${(balance * risk / 100).toFixed(2)} · ${pipValText} $${pipValue}${perLot}.`;
            }
            return lotSize;
        }

        async function previewImagesAntes(e) {
            const files = e.target.files;
            for (let f of files) { const comp = await compressImage(f); currentUploadedImagesAntes.push(comp); }
            renderImagePreviewsAntes();
            const fnA = document.getElementById("fileNameAntes");
            if (fnA) {
                if (currentUploadedImagesAntes.length === 0) {
                    fnA.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                    fnA.setAttribute("data-i18n", "modal_trade.no_file_selected");
                } else if (currentUploadedImagesAntes.length === 1) {
                    fnA.textContent = files[0] ? files[0].name : "1 file";
                    fnA.removeAttribute("data-i18n");
                } else {
                    const selText = (typeof window.t === "function") ? window.t("modal_trade.files_selected", "archivos seleccionados") : "archivos seleccionados";
                    fnA.textContent = `${currentUploadedImagesAntes.length} ${selText}`;
                    fnA.removeAttribute("data-i18n");
                }
            }
        }
        function renderImagePreviewsAntes() {
            document.getElementById("imagesPreviewAntes").innerHTML = currentUploadedImagesAntes.map((src, i) => `
                <div class="relative inline-block mt-2 group">
                    <img src="${escapeGalleryHtml(src)}" class="w-16 h-16 object-cover rounded border border-gray-600 cursor-pointer" onclick="openLightbox(this.src)">
                    <button type="button" onclick="removeImgAntes(${i})" class="absolute -top-2 -right-2 bg-red-600 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs opacity-0 group-hover:opacity-100 transition"><i class="fa-solid fa-xmark"></i></button>
                </div>
            `).join('');
        }
        function removeImgAntes(i) {
            currentUploadedImagesAntes.splice(i, 1);
            renderImagePreviewsAntes();
            const fnA = document.getElementById("fileNameAntes");
            if (fnA && currentUploadedImagesAntes.length === 0) {
                fnA.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                fnA.setAttribute("data-i18n", "modal_trade.no_file_selected");
            }
        }

        async function previewImagesDespues(e) {
            const files = e.target.files;
            for (let f of files) { const comp = await compressImage(f); currentUploadedImagesDespues.push(comp); }
            renderImagePreviewsDespues();
            const fnD = document.getElementById("fileNameDespues");
            if (fnD) {
                if (currentUploadedImagesDespues.length === 0) {
                    fnD.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                    fnD.setAttribute("data-i18n", "modal_trade.no_file_selected");
                } else if (currentUploadedImagesDespues.length === 1) {
                    fnD.textContent = files[0] ? files[0].name : "1 file";
                    fnD.removeAttribute("data-i18n");
                } else {
                    const selText = (typeof window.t === "function") ? window.t("modal_trade.files_selected", "archivos seleccionados") : "archivos seleccionados";
                    fnD.textContent = `${currentUploadedImagesDespues.length} ${selText}`;
                    fnD.removeAttribute("data-i18n");
                }
            }
        }
        function renderImagePreviewsDespues() {
            document.getElementById("imagesPreviewDespues").innerHTML = currentUploadedImagesDespues.map((src, i) => `
                <div class="relative inline-block mt-2 group">
                    <img src="${escapeGalleryHtml(src)}" class="w-16 h-16 object-cover rounded border border-gray-600 cursor-pointer" onclick="openLightbox(this.src)">
                    <button type="button" onclick="removeImgDespues(${i})" class="absolute -top-2 -right-2 bg-red-600 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs opacity-0 group-hover:opacity-100 transition"><i class="fa-solid fa-xmark"></i></button>
                </div>
            `).join('');
        }
        function removeImgDespues(i) {
            currentUploadedImagesDespues.splice(i, 1);
            renderImagePreviewsDespues();
            const fnD = document.getElementById("fileNameDespues");
            if (fnD && currentUploadedImagesDespues.length === 0) {
                fnD.textContent = (typeof window.t === "function") ? window.t("modal_trade.no_file_selected", "Ningún archivo seleccionado") : "Ningún archivo seleccionado";
                fnD.setAttribute("data-i18n", "modal_trade.no_file_selected");
            }
        }

        async function saveTrade(e) {
            e.preventDefault();
            if (checkExpiredLockdownBlock()) return;
            const wasGlobalTradeContext = isGlobalTradeContext;
            const finishingLatestMultiEntryId = editingLatestMultiEntryId;
            const list = currentMode === 'real' ? realAccounts : backtestSessions;
            const selectedAccounts = wasGlobalTradeContext
                ? list.filter(account => globalTradeAccountIds.some(id => String(id) === String(account.id)))
                : [];
            if (wasGlobalTradeContext && !globalTradeSelectionConfirmed) {
                document.getElementById("globalTradeAccountPanel").classList.remove("hidden");
                showToast("Acepta la selección de cuentas antes de guardar", true);
                return;
            }
            if (wasGlobalTradeContext && selectedAccounts.length === 0) {
                document.getElementById("globalTradeAccountPanel").classList.remove("hidden");
                showToast("Selecciona al menos una cuenta para replicar la entrada", true);
                return;
            }
            const idVal = document.getElementById("tradeId").value;
            const existingTradeForPair = idVal ? trades.find(trade => String(trade.id) === String(idVal)) : null;
            const mt5KeepMeta = existingTradeForPair && existingTradeForPair.mt5 && existingTradeForPair.mt5.auto ? existingTradeForPair.mt5 : null;
            if (mt5KeepMeta) {
                // Los datosMT2 son la verdad para estas operaciones: el usuario solo
                // edita análisis/capturas, el registro conserva lotaje/pips/precios reales.
                if (mt5KeepMeta.par) baseTrade.par = mt5KeepMeta.par;
                if (mt5KeepMeta.orden) baseTrade.orden = mt5KeepMeta.orden;
                if (Number(mt5KeepMeta.lotaje) > 0) baseTrade.lotaje = Number(mt5KeepMeta.lotaje);
                if (Number.isFinite(Number(mt5KeepMeta.pipsSL))) baseTrade.pipsSL = Number(mt5KeepMeta.pipsSL);
                if (Number.isFinite(Number(mt5KeepMeta.pipsTP))) baseTrade.pipsTP = Number(mt5KeepMeta.pipsTP);
                if (Number.isFinite(Number(mt5KeepMeta.rr))) baseTrade.rr = Number(mt5KeepMeta.rr);
                if (Number.isFinite(Number(mt5KeepMeta.riesgo))) baseTrade.riesgo = Number(mt5KeepMeta.riesgo);
                if (mt5KeepMeta.fecha) baseTrade.fecha = mt5KeepMeta.fecha;
                if (mt5KeepMeta.hora) baseTrade.hora = mt5KeepMeta.hora;
            }
            const backtestSessionId = existingTradeForPair?.sessionId || quickTradeContextId || activeSessionId;
            const backtestPair = currentMode === "backtesting"
                ? String(backtestSessions.find(session => String(session.id) === String(backtestSessionId))?.pair || "").toUpperCase()
                : "";
            if (currentMode === "backtesting" && !backtestPair) {
                showToast("Selecciona un activo al crear la sesión antes de registrar operaciones", true);
                return;
            }
            const isReplicatedEdit = !wasGlobalTradeContext && Boolean(idVal) && editReplicatedSourceId === String(idVal) && editReplicatedMembers.length > 1;
            const selectedReplicatedTrades = isReplicatedEdit
                ? trades.filter(trade => editReplicatedSelectedIds.includes(String(trade.id)))
                : [];
            if (isReplicatedEdit && !editReplicatedSelectionConfirmed) {
                document.getElementById("editReplicatedPanel").classList.remove("hidden");
                showToast("Acepta la selección de copias antes de guardar", true);
                return;
            }
            
            const baseTrade = {
                fecha: document.getElementById("inputFecha").value,
                hora: document.getElementById("inputHora").value,
                par: currentMode === "backtesting" ? backtestPair : document.getElementById("inputPar").value.toUpperCase(),
                sesion: normalizeSessionName(document.getElementById("inputSesion").value),
                tendencia: document.getElementById("inputTendencia").value,
                pipsSL: parseFloat(document.getElementById("inputPipsSL").value),
                pipsTP: parseFloat(document.getElementById("inputPipsTP").value),
                rr: parseFloat(document.getElementById("inputRR").value),
                orden: document.getElementById("inputOrden").value,
                riesgo: getTradeRiskValue(),
                estado: document.getElementById("inputEstado").value,
                lotaje: calculatePositionSize(),
                notaAntes: document.getElementById("inputNotaAntes").value,
                notaDespues: document.getElementById("inputNotaDespues").value,
                linkAntes: document.getElementById("inputLinkAntes").value.trim(),
                linkDespues: document.getElementById("inputLinkDespues").value.trim(),
            };
            if(baseTrade.estado === 'Parcial') baseTrade.resultadoParcial = parseFloat(document.getElementById("inputResultadoParcial").value) || 0;
            if (currentMode === "backtesting" && !wasGlobalTradeContext) {
                const fondeoSession = backtestSessions.find(s => String(s.id) === String(backtestSessionId));
                if (isFondeoSession(fondeoSession)) {
                    const phaseSelect = document.getElementById("inputFondeoPhase");
                    const parsedPhase = phaseSelect ? parseInt(phaseSelect.value, 10) : NaN;
                    if (Number.isFinite(parsedPhase) && parsedPhase >= 1) {
                        baseTrade.fondeoPhase = parsedPhase;
                    } else if (existingTradeForPair && existingTradeForPair.fondeoPhase) {
                        baseTrade.fondeoPhase = Number(existingTradeForPair.fondeoPhase);
                    } else {
                        baseTrade.fondeoPhase = simulateFondeo(fondeoSession).phase.index + 1;
                    }
                }
            }

            if (globalMetricsEditingEntryId !== null) {
                const globalIndex = globalMetricsEntries.findIndex(entry => Number(entry.globalId) === Number(globalMetricsEditingEntryId));
                if (globalIndex === -1) {
                    globalMetricsEditingEntryId = null;
                    closeTradeModal();
                    showToast("No se encontró la copia global", true);
                    return;
                }
                const existingGlobalEntry = globalMetricsEntries[globalIndex];
                const updatedGlobalEntry = {
                    ...existingGlobalEntry,
                    ...baseTrade,
                    id: existingGlobalEntry.id,
                    accountId: existingGlobalEntry.accountId,
                    sessionId: existingGlobalEntry.sessionId,
                    lotaje: existingGlobalEntry.lotaje,
                    globalId: existingGlobalEntry.globalId,
                    sourceKey: existingGlobalEntry.sourceKey,
                    globalEdited: true,
                    imagenesAntes: [...currentUploadedImagesAntes],
                    imagenesDespues: [...currentUploadedImagesDespues]
                };
                if (baseTrade.estado !== "Parcial") delete updatedGlobalEntry.resultadoParcial;
                globalMetricsEntries[globalIndex] = updatedGlobalEntry;
                await saveGlobalMetricsStore();
                globalMetricsEditingEntryId = null;
                closeTradeModal();
                renderAll();
                showToast("Copia global actualizada sin cambiar las cuentas de origen");
                return;
            }

            let replicatedEditCount = 0;
            if (wasGlobalTradeContext) {
                const baseId = Date.now();
                const multiEntryId = `multi-${baseId}`;
                
                selectedAccounts.forEach((account, index) => {
                    const newTrade = {
                        ...baseTrade,
                        id: baseId + index,
                        multiEntryId,
                        multiEntryCreatedAt: baseId,
                        multiEntryEditCompleted: false,
                        accountId: currentMode === 'real' ? account.id : null,
                        sessionId: currentMode === 'backtesting' ? account.id : null,
                        lotaje: calculateLotSize(baseTrade.par, baseTrade.pipsSL, baseTrade.riesgo, getEntrySizingBalance(account.id)),
                        imagenesAntes: [...currentUploadedImagesAntes],
                        imagenesDespues: [...currentUploadedImagesDespues]
                    };
                    trades.push(newTrade);
                });
            } else {
                const existingTrade = idVal ? trades.find(trade => String(trade.id) === String(idVal)) : null;
                const hasSelectedCopies = isReplicatedEdit && selectedReplicatedTrades.some(trade => String(trade.id) !== editReplicatedSourceId);

                if (hasSelectedCopies && existingTrade) {
                    const multiEntryId = existingTrade.multiEntryId || `multi-${Date.now()}-${existingTrade.id}`;
                    selectedReplicatedTrades.forEach(target => {
                        const idx = trades.findIndex(trade => String(trade.id) === String(target.id));
                        if (idx === -1) return;
                        const current = trades[idx];
                        const targetGroupId = currentMode === "real" ? current.accountId : current.sessionId;
                        const updatedTrade = {
                            ...current,
                            ...baseTrade,
                            id: current.id,
                            multiEntryId,
                            accountId: current.accountId,
                            sessionId: current.sessionId,
                            lotaje: calculateLotSize(baseTrade.par, baseTrade.pipsSL, baseTrade.riesgo, getEntrySizingBalance(targetGroupId)),
                            imagenesAntes: [...currentUploadedImagesAntes],
                            imagenesDespues: [...currentUploadedImagesDespues]
                        };
                        if (baseTrade.estado === "Parcial") updatedTrade.resultadoParcial = baseTrade.resultadoParcial;
                        else delete updatedTrade.resultadoParcial;
                        trades[idx] = updatedTrade;
                    });
                    // En operaciones antiguas sin identificador, vincula las copias que se seleccionaron.
                    editReplicatedMembers.forEach(member => {
                        if (!editReplicatedSelectedIds.includes(String(member.id))) return;
                        const idx = trades.findIndex(trade => String(trade.id) === String(member.id));
                        if (idx !== -1) trades[idx].multiEntryId = multiEntryId;
                    });
                    replicatedEditCount = selectedReplicatedTrades.length;
                } else {
                    const newTrade = {
                        ...(existingTrade || {}),
                        ...baseTrade,
                        id: existingTrade ? existingTrade.id : (idVal ? parseInt(idVal) : Date.now()),
                        accountId: existingTrade ? existingTrade.accountId : (currentMode === 'real' ? (quickTradeContextId || activeRealAccountId) : null),
                        sessionId: existingTrade ? existingTrade.sessionId : (currentMode === 'backtesting' ? (quickTradeContextId || activeSessionId) : null),
                        imagenesAntes: [...currentUploadedImagesAntes],
                        imagenesDespues: [...currentUploadedImagesDespues]
                    };
                    if (baseTrade.estado !== "Parcial") delete newTrade.resultadoParcial;

                    if (idVal) {
                        const idx = trades.findIndex(t => String(t.id) === String(newTrade.id));
                        if (idx !== -1) trades[idx] = newTrade;
                    } else {
                        trades.push(newTrade);
                    }
                }
            }

            if (finishingLatestMultiEntryId) {
                const latestGroupMembers = trades.filter(trade => trade.multiEntryId === finishingLatestMultiEntryId);
                const allCopiesSelected = latestGroupMembers.length === 1
                    ? String(latestGroupMembers[0].id) === String(idVal)
                    : isReplicatedEdit && latestGroupMembers.length > 1 && latestGroupMembers.every(trade => editReplicatedSelectedIds.includes(String(trade.id)));
                if (allCopiesSelected) latestGroupMembers.forEach(trade => { trade.multiEntryEditCompleted = true; });
            }

            await saveToStorage();
            closeTradeModal();
            showToast(wasGlobalTradeContext
                ? `Entrada múltiple guardada en ${selectedAccounts.length} cuentas`
                : (replicatedEditCount > 1 ? `Cambios aplicados a ${replicatedEditCount} operaciones` : "Operación Guardada"));
            
            if (wasGlobalTradeContext || (quickTradeContextId && ((currentMode === 'real' && !activeRealAccountId) || (currentMode === 'backtesting' && !activeSessionId)))) {
                renderGroups(); 
            }
        }

        async function deleteTrade(id) {
            if (checkExpiredLockdownBlock()) return;
            if (confirm(window.i18n && window.i18n.getLanguage() === "en" ? "Are you sure you want to delete this trade?" : "¿Estás seguro de eliminar esta operación?")) {
                const removedTrade = trades.find(trade => String(trade.id) === String(id));
                trades = trades.filter(t => t.id !== id);
                addMt5TombstoneFromTrade(removedTrade);
                await saveMt5Runtime();
                if (typeof deleteFromCloud === "function") deleteFromCloud("trade", id);
                await saveToStorage();
                showToast("Operación Eliminada");
            }
        }

        function getTradeOutcome(t) {
            const r = parseFloat(t.riesgo) || 1.0, rr = parseFloat(t.rr) || 0;
            // Prioridad: P/L neto real medido por MT5 (profit + comisiones + swap)
            // sobre Balance Inicial. Cubre Full TP, SL, Parcial y Cierre manual.
            const mt5Outcome = t && t.mt5 ? parseFloat(t.mt5.resultPct) : NaN;
            if (Number.isFinite(mt5Outcome) && ["Full TP", "SL", "BE", "Parcial", "Cierre manual"].includes(t.estado)) {
                return mt5Outcome;
            }
            if (t.estado === "Full TP") return r * rr;
            if (t.estado === "SL") return -r;
            if (t.estado === "Cierre manual") return 0;
            if (t.estado === "Parcial") {
                const partialOutcome = t.resultadoParcial !== undefined ? parseFloat(t.resultadoParcial) : 1.0;
                return Number.isFinite(partialOutcome) ? partialOutcome : 0.0;
            }
            return 0.0;
        }

        function isResolvedTrade(t) {
            return ["Full TP", "SL", "BE", "Parcial", "Cierre manual"].includes(t.estado);
        }

        function populatePairDropdowns() {
            const configuredPairs = currentMode === "backtesting" ? backtestPairsList : customPairsList;
            const activeSessionPair = currentMode === "backtesting" && activeSessionId
                ? backtestSessions.find(session => String(session.id) === String(activeSessionId))?.pair
                : "";
            const allPairs = [...new Set([...configuredPairs, ...getBaseTrades().map(t => (t.par || "EURUSD").toUpperCase()), activeSessionPair].filter(Boolean))].sort();
            
            const filter = document.getElementById("filterPar"), currentF = filter.value;
            const allAssetsLabel = (typeof window.t === 'function') ? window.t('table.filter_all_pairs', 'Todos los Activos') : 'Todos los Activos';
            filter.innerHTML = `<option value="ALL" data-i18n="table.filter_all_pairs">${allAssetsLabel}</option>` + allPairs.map(p => `<option value="${p}">${p}</option>`).join('');
            if(allPairs.includes(currentF) || currentF === "ALL") filter.value = currentF;

            const input = document.getElementById("inputPar"), currentI = input ? input.value : "";
            if (input) {
                input.innerHTML = allPairs.map(p => `<option value="${p}">${p}</option>`).join('');
                input.value = allPairs.includes(currentI) ? currentI : (allPairs.includes("EURUSD") ? "EURUSD" : allPairs[0]);
            }
        }

        function populateSessionPairDropdown(selectedPair = "") {
            const input = document.getElementById("inputSessionPair");
            if (!input) return;
            const selected = String(selectedPair || input.value || "").toUpperCase();
            const pairs = [...new Set([...backtestPairsList, selected].filter(Boolean))].sort();
            input.innerHTML = pairs.map(pair => `<option value="${pair}">${pair}</option>`).join('');
            input.value = pairs.includes(selected) ? selected : (pairs.includes("EURUSD") ? "EURUSD" : pairs[0] || "");
            input.disabled = false;
        }

        function applyFilters() { renderTable(); }

        // ACTUALIZACIÓN DE MÉTRICAS Y GRÁFICOS (Reglas de % y Saldo Exacto)
        function updateMetricsAndCharts() {
                        const type = document.getElementById("dashboardPeriodType").value;
            const yearVal = document.getElementById("dashboardPeriodYear").value;
            const monthVal = document.getElementById("dashboardPeriodMonth").value;
            const subVal = document.getElementById("dashboardPeriodSub").value;
            const activeTrades = getBaseTrades().filter(t => isResolvedTrade(t) && checkPeriodMatch(t.fecha, type, yearVal, monthVal, subVal));
            const isGlobal = isGlobalMetricsView;

            let initialBalance = isGlobal ? 0 : getActiveInitialBalance();
            const activeRealAccount = !isGlobal && currentMode === 'real' && activeRealAccountId
                ? realAccounts.find(account => String(account.id) === String(activeRealAccountId))
                : null;
            const effectiveStatus = activeRealAccount ? getAccountEffectiveBalance(activeRealAccount) : null;
            
            let calculatedCurrentBalance = initialBalance;
            let totalAcumPct = 0;
            
            let wins = 0, losses = 0, breakeven = 0;
            let grossProfit = 0, grossLoss = 0;
            let peak = initialBalance;
            let maxDrawdownDollar = 0;
            let peakReturnPct = 0;
            let maxDrawdownGlobalPct = 0;
            let bestPct = -Infinity, worstPct = Infinity;
            let totalRR = 0, countRR = 0;
            
            let equityData = [initialBalance];
            let equityLabels = [(typeof window.t === "function") ? window.t("chart.start", "Inicio") : "Inicio"];
            
            let pairsData = {}, daysData = {}, sessionsData = {}, trendsData = {};
            // Efectividad: ganadoras / operaciones cerradas, incluyendo los BE en el denominador.
            const addBreakdown = (data, key, outcomePct) => {
                const label = (key == null || String(key).trim() === "") ? "N/A" : String(key).trim();
                if (!data[label]) data[label] = { wins: 0, losses: 0, breakeven: 0, total: 0 };
                const item = data[label];
                item.total++;
                if (outcomePct > 0) item.wins++;
                else if (outcomePct < 0) item.losses++;
                else item.breakeven++;
            };

            activeTrades.forEach(t => {
                let outcomePct = getTradeOutcome(t);
                totalAcumPct += outcomePct;
                
                let plDollar = initialBalance * (outcomePct / 100);
                if (isGlobal) {
                    calculatedCurrentBalance = totalAcumPct;
                    peakReturnPct = Math.max(peakReturnPct, calculatedCurrentBalance);
                    maxDrawdownGlobalPct = Math.max(maxDrawdownGlobalPct, peakReturnPct - calculatedCurrentBalance);
                } else {
                    calculatedCurrentBalance += plDollar;
                    if (calculatedCurrentBalance > peak) peak = calculatedCurrentBalance;
                    let ddDollar = peak - calculatedCurrentBalance;
                    if (ddDollar > maxDrawdownDollar) maxDrawdownDollar = ddDollar;
                }

                if (outcomePct > bestPct) bestPct = outcomePct;
                if (outcomePct < worstPct) worstPct = outcomePct;

                if (outcomePct > 0) wins++;
                else if (outcomePct < 0) losses++;
                else breakeven++;
                if (outcomePct > 0) grossProfit += outcomePct;
                else if (outcomePct < 0) grossLoss += Math.abs(outcomePct);

                if (t.rr > 0) { totalRR += t.rr; countRR++; }

                equityData.push(isGlobal ? totalAcumPct : calculatedCurrentBalance);
                equityLabels.push(t.fecha);

                // Acumulación en Porcentajes para las listas
                addBreakdown(pairsData, (t.par || "N/A").toUpperCase(), outcomePct);

                let d = new Date(t.fecha+"T00:00:00").getDay();
                const _dayNamesArr = (typeof window.i18n !== "undefined") ? window.i18n.getI18nDayNames() : ["Lun","Mar","Mié","Jue","Vie","Sáb","Dom"];
                let dayName = _dayNamesArr[(d + 6) % 7];
                addBreakdown(daysData, dayName, outcomePct);

                addBreakdown(sessionsData, normalizeSessionName(t.sesion), outcomePct);

                addBreakdown(trendsData, t.tendencia, outcomePct);
            });

            // Cuenta real sin filtro de periodo: retorno del balance efectivo contra el inicial.
            const useEffectiveBalance = !isGlobal && currentMode === 'real' && effectiveStatus && type === 'ALL';
            let finalReturnPct = useEffectiveBalance
                ? calculateAccountReturnPct(effectiveStatus.initial, effectiveStatus.balance)
                : totalAcumPct;

            // El balance efectivo se añade como último punto de la gráfica.
            if (useEffectiveBalance && Math.abs(effectiveStatus.balance - calculatedCurrentBalance) > 0.01) {
                equityData.push(effectiveStatus.balance);
                equityLabels.push((typeof window.t === "function") ? window.t("chart.effective_balance", "Balance efectivo") : "Balance efectivo");
            }

            let maxDrawdownPct = isGlobal ? maxDrawdownGlobalPct : (peak > 0 ? (maxDrawdownDollar / peak) * 100 : 0);

            // --- ACTUALIZACIÓN DE TARJETAS KPI (Todo en % puro) ---
            document.getElementById("kpi-return").textContent = (finalReturnPct > 0 ? "+" : "") + finalReturnPct.toFixed(2) + "%";
            document.getElementById("kpi-return").className = "text-2xl font-bold mt-1 " + (finalReturnPct > 0 ? "text-emerald-400" : (finalReturnPct < 0 ? "text-red-400" : "text-white"));

            let total = activeTrades.length;
            let winRate = total > 0 ? (wins / total) * 100 : 0;
            document.getElementById("kpi-winrate").textContent = winRate.toFixed(1) + "%";
            const _isEnKpi = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            document.getElementById("kpi-trades-count").textContent = `${activeTrades.length} trades · ${wins}${_isEnKpi ? "W" : "G"} / ${losses}${_isEnKpi ? "L" : "P"} / ${breakeven}BE`;

            // Profit Factor = ganancias brutas / pérdidas brutas; los BE no alteran el cociente.
            let avgRR = countRR > 0 ? (totalRR / countRR) : 0;
            const profitFactor = grossLoss > 0 ? grossProfit / grossLoss : (grossProfit > 0 ? Infinity : null);
            const profitFactorEl = document.getElementById("kpi-edge");
            if (profitFactorEl) {
                profitFactorEl.textContent = profitFactor === null ? "—" : (Number.isFinite(profitFactor) ? `${profitFactor.toFixed(2)}x` : "∞");
                profitFactorEl.className = "text-2xl font-bold mt-1 " + (profitFactor === null ? "text-gray-200" : (profitFactor >= 1 ? "text-emerald-400" : "text-red-400"));
            }
            const avgRrEl = document.getElementById("kpi-avg-rr");
            if (avgRrEl) {
                avgRrEl.textContent = "1:" + avgRR.toFixed(1);
            }

            document.getElementById("kpi-drawdown").textContent = maxDrawdownPct.toFixed(2) + "%";
            document.getElementById("kpi-drawdown-dollar").textContent = ""; // Se eliminó la etiqueta de dólares del drawdown

            document.getElementById("kpi-best-trade").textContent = bestPct !== -Infinity ? "+" + bestPct.toFixed(2) + "%" : "0.00%";
            const _lblWorst = (typeof window.t === "function") ? window.t("metrics.worst","Peor:") : "Peor:";
            document.getElementById("kpi-worst-trade").textContent = `${_lblWorst} ${worstPct !== Infinity ? worstPct.toFixed(2) + "%" : "0.00%"}`;

            // --- ACTUALIZACIÓN DE TARJETA: OBJETIVOS ALCANZADOS & DISTRIBUCIÓN ---
            let tp1Count = 0, tp2Count = 0, tp3Count = 0, slCount = 0;
            activeTrades.forEach(t => {
                const outcome = getTradeOutcome(t);
                const isLoss = outcome < -0.001 || t.estado === "SL";
                const isWin = outcome > 0.001 || t.estado === "Full TP" || (t.estado === "Parcial" && outcome > 0);
                if (isLoss) {
                    slCount++;
                } else if (isWin) {
                    tp1Count++;
                    const r = parseFloat(t.riesgo) || 1.0;
                    const effR = r > 0 ? (outcome / r) : (parseFloat(t.rr) || 1.0);
                    const rawRR = parseFloat(t.rr) || 0;
                    const effVal = Math.max(effR, rawRR);
                    if (effVal >= 1.8) tp2Count++;
                    if (effVal >= 2.8) tp3Count++;
                }
            });

            const totalResolved = activeTrades.length;
            const winPct = totalResolved > 0 ? (wins / totalResolved) * 100 : 0;
            const bePct = totalResolved > 0 ? (breakeven / totalResolved) * 100 : 0;
            const lossPct = totalResolved > 0 ? (losses / totalResolved) * 100 : 0;

            const tp1Pct = totalResolved > 0 ? Math.round((tp1Count / totalResolved) * 100) : 0;
            const tp2Pct = totalResolved > 0 ? Math.round((tp2Count / totalResolved) * 100) : 0;
            const tp3Pct = totalResolved > 0 ? Math.round((tp3Count / totalResolved) * 100) : 0;
            const slPct = totalResolved > 0 ? Math.round((slCount / totalResolved) * 100) : 0;

            const elTargetOps = document.getElementById("target-stat-ops");
            const elTargetPf = document.getElementById("target-stat-pf");
            const elTargetRr = document.getElementById("target-stat-rr");
            if (elTargetOps) elTargetOps.textContent = totalResolved;
            if (elTargetPf) {
                elTargetPf.textContent = profitFactor === null ? "—" : (Number.isFinite(profitFactor) ? profitFactor.toFixed(2) : "∞");
            }
            if (elTargetRr) elTargetRr.textContent = `1:${avgRR.toFixed(2)}`;

            const barWin = document.getElementById("target-bar-win");
            const barBe = document.getElementById("target-bar-be");
            const barLoss = document.getElementById("target-bar-loss");
            if (barWin) barWin.style.width = `${winPct}%`;
            if (barBe) barBe.style.width = `${bePct}%`;
            if (barLoss) barLoss.style.width = `${lossPct}%`;

            const cntWin = document.getElementById("target-count-win");
            const cntBe = document.getElementById("target-count-be");
            const cntLoss = document.getElementById("target-count-loss");
            if (cntWin) cntWin.textContent = wins;
            if (cntBe) cntBe.textContent = breakeven;
            if (cntLoss) cntLoss.textContent = losses;

            const bTp1 = document.getElementById("target-bar-tp1");
            const bTp2 = document.getElementById("target-bar-tp2");
            const bTp3 = document.getElementById("target-bar-tp3");
            const bSl = document.getElementById("target-bar-sl");
            if (bTp1) bTp1.style.width = `${tp1Pct}%`;
            if (bTp2) bTp2.style.width = `${tp2Pct}%`;
            if (bTp3) bTp3.style.width = `${tp3Pct}%`;
            if (bSl) bSl.style.width = `${slPct}%`;

            const lTp1 = document.getElementById("target-label-tp1");
            const lTp2 = document.getElementById("target-label-tp2");
            const lTp3 = document.getElementById("target-label-tp3");
            const lSl = document.getElementById("target-label-sl");
            if (lTp1) lTp1.textContent = `${tp1Count} · ${tp1Pct}%`;
            if (lTp2) lTp2.textContent = `${tp2Count} · ${tp2Pct}%`;
            if (lTp3) lTp3.textContent = `${tp3Count} · ${tp3Pct}%`;
            if (lSl) lSl.textContent = `${slCount} · ${slPct}%`;

            // Función para renderizar listas en %
            function renderList(dataObj, elementId) {
                let html = "";
                const sorted = Object.keys(dataObj).sort((a, b) => {
                    const aN = dataObj[a].total;
                    const bN = dataObj[b].total;
                    const aRate = aN ? dataObj[a].wins / aN : -1;
                    const bRate = bN ? dataObj[b].wins / bN : -1;
                    return bRate - aRate || dataObj[b].total - dataObj[a].total;
                });
                sorted.forEach(k => {
                    const item = dataObj[k];
                    const rate = item.total ? (item.wins / item.total) * 100 : 0;
                    const color = item.wins + item.losses === 0 ? "text-amber-300" : (rate >= 50 ? "text-emerald-400" : "text-red-400");
                    html += `<div class="flex justify-between items-center gap-3 bg-gray-900/60 border border-main rounded-lg px-4 py-2.5 text-sm">
                                <span class="font-semibold text-gray-200 truncate">${k}</span>
                                <span class="flex items-center gap-3 shrink-0 text-right"><span class="text-xs text-gray-500">${item.wins}${typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en" ? "W" : "G"}/${item.losses}${typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en" ? "L" : "P"}${item.breakeven ? `/${item.breakeven}BE` : ''} · ${item.total} ${(typeof window.t === "function") ? window.t("calendar.ops","ops") : "ops"}</span><strong class="font-mono ${color}">${rate.toFixed(1)}%</strong></span>
                             </div>`;
                });
                document.getElementById(elementId).innerHTML = html || `<div class="text-xs text-gray-500">${(typeof window.t === "function") ? window.t("metrics.no_trades_period","Sin operaciones en este periodo") : "Sin operaciones en este periodo"}</div>`;
            }

            const pairMetricsTitle = document.getElementById("metrics-pair-title");
            const pairMetricsList = document.getElementById("metrics-pair-list");
            if (currentMode === "backtesting" && !isGlobal) {
                const activeSession = backtestSessions.find(session => String(session.id) === String(activeSessionId));
                const fixedPair = String(activeSession?.pair || "Sin definir").toUpperCase();
                pairMetricsTitle.innerHTML = '<i class="fa-solid fa-lock text-blue-400"></i> ' + ((typeof window.t === "function") ? window.t("metrics.fixed_session_pair", "Activo fijo de la sesión") : "Activo fijo de la sesión");
                pairMetricsList.innerHTML = `
                    <div class="rounded-lg border border-blue-900/50 bg-blue-950/20 px-3 py-2">
                        <div class="text-[10px] uppercase tracking-wide text-blue-300">${(typeof window.t === "function") ? window.t("metrics.bt_pair", "Par de backtesting") : "Par de backtesting"}</div>
                        <div class="mt-1 text-base font-bold text-white">${escapeGalleryHtml(fixedPair)}</div>
                    </div>
                    <p class="text-xs leading-relaxed text-gray-500">${(typeof window.t === "function") ? window.t("metrics.bt_pair_desc", "Las métricas corresponden a este único activo; no se compara un “mejor par”.") : "Las métricas corresponden a este único activo; no se compara un “mejor par”."}</p>`;
            } else {
                pairMetricsTitle.innerHTML = '<i class="fa-solid fa-coins text-yellow-400"></i> ' + ((typeof window.t === "function") ? window.t("metrics.effectiveness_by_pair", "Efectividad por Activo / Par") : "Efectividad por Activo / Par");
                renderList(pairsData, "metrics-pair-list");
            }
            renderList(daysData, "metrics-day-list");
            renderList(sessionsData, "metrics-session-list");
            renderList(trendsData, "metrics-trend-list");

            // Gráfico mantenido en dólares como excepción solicitada
            const chartColors = getChartThemeColors();
            if(equityChartInstance) equityChartInstance.destroy();
            const ctxEq = document.getElementById('equityChart').getContext('2d');
            equityChartInstance = new Chart(ctxEq, {
                type: 'line',
                data: { labels: equityLabels, datasets: [{ label: isGlobal ? 'Retorno acumulado (%)' : 'Balance ($)', data: equityData, borderColor: '#10b981', backgroundColor: 'rgba(16, 185, 129, 0.1)', fill: true, tension: 0.3 }] },
                options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { ticks: { color: chartColors.tick, callback: value => isGlobal ? `${Number(value).toFixed(1)}%` : value }, grid: { color: chartColors.grid } }, x: { ticks: { color: chartColors.tick, maxTicksLimit: 10 }, grid: { display: false } } } }
            });

            if(outcomesChartInstance) outcomesChartInstance.destroy();
            const canvasOut = document.getElementById('outcomesChart');
            if (canvasOut) {
                const ctxOut = canvasOut.getContext('2d');
                outcomesChartInstance = new Chart(ctxOut, {
                    type: 'doughnut',
                    data: { labels: ['Ganadas', 'Perdidas', 'BE'], datasets: [{ data: [wins, losses, breakeven], backgroundColor: ['#10b981', '#ef4444', '#6b7280'], borderWidth: 0 }] },
                    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom', labels: { color: chartColors.tick } } }, cutout: '75%' }
                });
            }
        }

        function fitMonthlyCalendarGrid() {
            const section = document.getElementById("section-monthly");
            const grid = document.getElementById("monthly-grid");
            if (!section || !grid || section.classList.contains("hidden")) return;

            grid.style.removeProperty("width");
            grid.style.removeProperty("height");
            grid.style.removeProperty("aspect-ratio");
            if (!window.matchMedia("(min-width: 1024px)").matches) {
                return;
            }

            // Ancho del contenedor para aprovechar el espacio horizontal de la pantalla
            const parentWidth = grid.parentElement ? grid.parentElement.getBoundingClientRect().width : 1200;
            const availableWidth = Math.min(parentWidth, 1400);

            const gridTop = grid.getBoundingClientRect().top + window.scrollY;
            const bottomReserve = 36; // Margen de resguardo inferior seguro para evitar scroll
            const availableHeight = Math.max(0, document.documentElement.clientHeight - gridTop - bottomReserve);

            // Relación de aspecto adaptable para que los cuadros crezcan tanto a lo ancho como a lo alto llenando la pantalla
            const idealRatio = availableHeight > 0 ? Math.min(2.45, Math.max(1.95, availableWidth / availableHeight)) : 2.1;
            const width = Math.min(availableWidth, availableHeight * idealRatio);
            const height = Math.min(availableHeight, width / idealRatio);

            grid.style.width = `${Math.round(width)}px`;
            grid.style.height = `${Math.round(height)}px`;
            grid.style.aspectRatio = "auto";
        }

function renderMonthlyPerformance() {
            const yearSelect = document.getElementById("monthlyYear");
            if (!yearSelect) return;
            const previousYear = yearSelect.value;
            const backtestStartDate = currentMode === "backtesting" ? getBacktestStartDate() : null;
            const backtestSessionContextId = backtestStartDate ? String(activeSessionId) : null;
            const shouldUseBacktestStartYear = Boolean(backtestStartDate) && monthlyCalendarSessionContextId !== backtestSessionContextId;
            const years = getAvailableYears();
            yearSelect.innerHTML = years.map(year => `<option value="${year}">${year}</option>`).join("");
            yearSelect.value = shouldUseBacktestStartYear
                ? String(backtestStartDate.getFullYear())
                : (years.includes(parseInt(previousYear, 10)) ? previousYear : String(new Date().getFullYear()));
            monthlyCalendarSessionContextId = backtestSessionContextId;
            const year = parseInt(yearSelect.value, 10);
            const months = monthNames.map(name => ({
                name, wins: 0, losses: 0, breakeven: 0, total: 0, netPct: 0,
                grossProfit: 0, grossLoss: 0, dailyStats: {}, sessionStats: {}, bestTrade: null
            }));

            getBaseTrades().forEach(trade => {
                if (!isResolvedTrade(trade) || !trade.fecha) return;
                const date = new Date(trade.fecha + "T00:00:00");
                if (Number.isNaN(date.getTime()) || date.getFullYear() !== year) return;
                const month = months[date.getMonth()];
                const outcome = getTradeOutcome(trade);
                month.total++;
                month.netPct += outcome;
                if (outcome > 0) {
                    month.wins++;
                    month.grossProfit += outcome;
                } else if (outcome < 0) {
                    month.losses++;
                    month.grossLoss += Math.abs(outcome);
                } else month.breakeven++;

                if (!month.bestTrade || outcome > month.bestTrade.outcome) month.bestTrade = { trade, outcome };

                const dayKey = trade.fecha;
                if (!month.dailyStats[dayKey]) month.dailyStats[dayKey] = { total: 0, netPct: 0 };
                month.dailyStats[dayKey].total++;
                month.dailyStats[dayKey].netPct += outcome;

                const sessionKey = normalizeSessionName(trade.sesion) || "Sin sesión";
                if (!month.sessionStats[sessionKey]) month.sessionStats[sessionKey] = { total: 0, wins: 0, losses: 0, breakeven: 0, netPct: 0 };
                const session = month.sessionStats[sessionKey];
                session.total++;
                session.netPct += outcome;
                if (outcome > 0) session.wins++;
                else if (outcome < 0) session.losses++;
                else session.breakeven++;
            });

            const tradedMonths = months.filter(month => month.total > 0);
            const hasEnoughMonths = tradedMonths.length >= 3;
            let bestMonth = hasEnoughMonths ? tradedMonths.reduce((best, month) => month.netPct > best.netPct ? month : best) : null;
            let worstMonth = hasEnoughMonths ? tradedMonths.reduce((worst, month) => month.netPct < worst.netPct ? month : worst) : null;
            if (bestMonth === worstMonth) {
                bestMonth = null;
                worstMonth = null;
            }
            const now = new Date();
            const highlightedYear = backtestStartDate ? backtestStartDate.getFullYear() : now.getFullYear();
            const highlightedMonthIndex = backtestStartDate ? backtestStartDate.getMonth() : now.getMonth();
            const formatPct = value => `${value > 0 ? "+" : ""}${value.toFixed(2)}%`;

            document.getElementById("monthly-grid").innerHTML = months.map((month, monthIndex) => {
                const isMonthBE = month.total > 0 && Math.abs(month.netPct) < 0.005;
                const isBest = month === bestMonth;
                const isWorst = month === worstMonth;
                const isCurrentFallback = (!hasEnoughMonths || !bestMonth || !worstMonth) && year === highlightedYear && monthIndex === highlightedMonthIndex;
                const cardTone = isBest ? "monthly-month-best" : (isWorst ? "monthly-month-worst" : (isCurrentFallback ? "monthly-month-current" : (isMonthBE ? "monthly-month-be" : "monthly-month-empty")));
                const badge = (text, color) => `<span class="rounded-full border px-2 py-1 text-xs font-bold ${color}">${text}</span>`;
                let badges = "";
                if (isMonthBE) badges += badge(window.t('calendar.month_be','Mes BE'), "border-amber-500/50 text-amber-300 bg-amber-900/30");
                const rate = month.total ? (month.wins / month.total) * 100 : 0;
                const netColor = month.netPct > 0.004 ? "text-emerald-400" : (month.netPct < -0.004 ? "text-red-400" : "text-amber-300");
                const netValue = month.total ? formatPct(month.netPct) : "—";
                const profitFactor = month.grossLoss > 0 ? month.grossProfit / month.grossLoss : (month.grossProfit > 0 ? Infinity : null);
                const profitFactorLabel = profitFactor === null ? "—" : (Number.isFinite(profitFactor) ? `${profitFactor.toFixed(2)}x` : "∞");
                const bestDay = Object.entries(month.dailyStats).reduce((best, [date, stats]) => !best || stats.netPct > best.stats.netPct ? { date, stats } : best, null);
                const bestSession = Object.entries(month.sessionStats).reduce((best, [name, stats]) => !best || stats.netPct > best.stats.netPct || (stats.netPct === best.stats.netPct && stats.total > best.stats.total) ? { name, stats } : best, null);
                const bestTradeValue = month.bestTrade ? formatPct(month.bestTrade.outcome) : "—";
                const bestTradeAsset = month.bestTrade && currentMode !== "backtesting" ? `${escapeGalleryHtml(month.bestTrade.trade.par || "Activo")} · ` : "";
                const _mLang = (typeof window.i18n !== "undefined") ? window.i18n.getLanguage() : "es";
                const _mLocale = _mLang === "en" ? "en-US" : "es-AR";
                const bestTradeDate = month.bestTrade ? new Date(month.bestTrade.trade.fecha + "T00:00:00").toLocaleDateString(_mLocale, { day: "2-digit", month: "short" }) : "";
                const bestTradeColor = month.bestTrade && month.bestTrade.outcome > 0 ? "text-emerald-300" : (month.bestTrade && month.bestTrade.outcome < 0 ? "text-red-300" : "text-amber-300");
                const bestDayLabel = bestDay ? new Date(bestDay.date + "T00:00:00").toLocaleDateString(_mLocale, { day: "2-digit", month: "short" }) : "—";
                const bestSessionName = bestSession ? escapeGalleryHtml(bestSession.name) : "—";
                const bestSessionRate = bestSession && bestSession.stats.total ? (bestSession.stats.wins / bestSession.stats.total) * 100 : 0;
                return `<article onclick="goToJournalMonth(${monthIndex}, ${year})" tabindex="0" aria-label="${month.name}: ${month.total} operaciones, retorno ${netValue}, efectividad ${rate.toFixed(1)} por ciento" class="monthly-month-card flex min-h-0 flex-col justify-between ${cardTone} border rounded-xl p-3 shadow-sm focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400">

                    <div class="flex min-h-5 items-start justify-between gap-1.5 mb-1">
                        <h3 class="whitespace-nowrap text-base sm:text-lg font-bold text-white tracking-tight">${month.name}</h3>
                        <div class="flex max-w-[55%] flex-wrap justify-end gap-1">${badges}</div>
                    </div>
                    <div class="monthly-primary-metrics w-full mt-auto border-t border-gray-800/80 pt-1.5 pb-0.5">
                        <div class="grid grid-cols-2 gap-x-2 gap-y-1">
                            <div class="min-w-0">
                                <p class="text-[10px] sm:text-xs uppercase tracking-wider text-gray-400 font-semibold leading-none mb-1">${window.t('calendar.return','Retorno')}</p>
                                <p class="monthly-primary-value truncate text-lg sm:text-xl md:text-2xl font-bold leading-tight ${netColor}">${netValue}</p>
                            </div>
                            <div class="min-w-0 text-right">
                                <p class="text-[10px] sm:text-xs uppercase tracking-wider text-gray-400 font-semibold leading-none mb-1">${window.t('metrics.win_rate_short','Efectividad')}</p>
                                <p class="monthly-secondary-value truncate text-sm sm:text-base md:text-lg font-bold leading-tight text-white">${month.total ? `${rate.toFixed(1)}%` : "—"}</p>
                            </div>
                            <div class="flex items-center justify-between gap-1 text-[11px] sm:text-xs text-gray-400 pt-0.5">
                                <span class="text-gray-400">${window.t('metrics.operations','Operaciones')}</span><strong class="text-gray-200 font-semibold">${month.total}</strong>
                            </div>
                            <div class="flex items-center justify-end gap-1.5 text-[11px] sm:text-xs text-gray-400 pt-0.5">
                                <span class="text-gray-400">PF</span><strong class="${profitFactor === null ? "text-gray-400" : "text-gray-200"} font-semibold">${profitFactorLabel}</strong>
                            </div>
                        </div>
                    </div>
                    <div class="monthly-month-details text-sm text-gray-300">
                        <div class="grid grid-cols-2 gap-3">
                            <div class="rounded-lg border border-gray-700 bg-gray-950 p-3">
                                <span class="block text-xs uppercase tracking-wide text-gray-500 font-semibold">${window.t('calendar.best_trade','Mejor trade')}</span>
                                <strong class="block truncate text-base ${bestTradeColor}">${bestTradeValue}</strong>
                                <span class="block truncate text-xs text-gray-400">${bestTradeDate ? `${bestTradeAsset}${bestTradeDate} · ${escapeGalleryHtml(month.bestTrade.trade.estado || "")}` : window.t('calendar.no_trades','Sin operaciones')}</span>
                            </div>
                            <div class="rounded-lg border border-gray-700 bg-gray-950 p-3">
                                <span class="block text-xs uppercase tracking-wide text-gray-500 font-semibold">${window.t('calendar.best_day','Mejor dia')}</span>
                                <strong class="block truncate text-base ${bestDay && bestDay.stats.netPct < 0 ? "text-red-300" : "text-emerald-300"}">${bestDay ? formatPct(bestDay.stats.netPct) : "—"}</strong>
                                <span class="block truncate text-xs text-gray-400">${bestDay ? `${bestDayLabel} · ${bestDay.stats.total} ${window.t('calendar.ops','ops')}` : window.t('calendar.no_trades','Sin operaciones')}</span>
                            </div>
                            <div class="rounded-lg border border-gray-700 bg-gray-950 p-3">
                                <span class="block text-xs uppercase tracking-wide text-gray-500 font-semibold">${window.t('monthly.best_session','Mejor sesion')}</span>
                                <strong class="block truncate text-base text-indigo-200">${bestSessionName}</strong>
                                <span class="block truncate text-xs text-gray-400">${bestSession ? `${formatPct(bestSession.stats.netPct)} · ${bestSessionRate.toFixed(0)}% ${window.t('monthly.effectiveness_short','efect.')}` : window.t('calendar.no_trades','Sin operaciones')}</span>
                            </div>
                            <div class="rounded-lg border border-gray-700 bg-gray-950 p-3">
                                <span class="block text-xs uppercase tracking-wide text-gray-500 font-semibold">${window.t('metrics.distribution','Distribucion')}</span>
                                <strong class="block truncate text-base"><span class="text-emerald-400">${month.wins}G</span> / <span class="text-red-400">${month.losses}P</span> / <span class="text-amber-300">${month.breakeven}BE</span></strong>
                                <span class="block truncate text-xs text-gray-400">${month.total} ${window.t('monthly.closed_trades','operaciones cerradas')}</span>
                            </div>
                        </div>
                    </div>
                </article>`;
            }).join("");
            requestAnimationFrame(fitMonthlyCalendarGrid);
        }

        window.addEventListener("resize", fitMonthlyCalendarGrid, { passive: true });

        let balanceHistoryResizeTimer = null;
        window.addEventListener("resize", () => {
            const section = document.getElementById("section-balance-history");
            if (!realBalanceHistory.length || !section || section.classList.contains("hidden")) return;
            clearTimeout(balanceHistoryResizeTimer);
            balanceHistoryResizeTimer = setTimeout(() => renderRealBalanceHistory(), 120);
        }, { passive: true });

                function goToJournalMonth(monthIndex, year) {
            document.getElementById("filterPeriodoType").value = "MONTH";
            onJournalPeriodTypeChange();
            document.getElementById("filterPeriodoYear").value = year;
            document.getElementById("filterPeriodoMonth").value = monthIndex;
            applyFilters();
            switchTab('journal');
            showToast(`Mostrando operaciones de ${monthNames[monthIndex]} ${year}`);
        }

        function renderAll() {

            trades.sort((a, b) => new Date(a.fecha + "T" + a.hora) - new Date(b.fecha + "T" + b.hora));
            const currentActiveItem = currentMode === "real"
                ? realAccounts.find(item => item.id === activeRealAccountId)
                : backtestSessions.find(item => item.id === activeSessionId);
            if (isGlobalMetricsView) {
                updateActiveAccountBadgeName((typeof window.t === 'function') ? window.t('tabs.global_metrics', 'Métricas globales') : 'Métricas globales', 'tabs.global_metrics');
            } else if (currentActiveItem) {
                updateActiveAccountBadgeName(currentActiveItem.name);
            }
            renderTable(); renderGallery(); updateMetricsAndCharts(); renderMonthlyPerformance(); renderDailyCalendar();
            renderFondeoPanel();
            renderAccountGoalPanel();
            updateGoalsTabVisibility();
            updateLatestMultiEntryButton();
        }

        // ===================== SIMULACIÓN DE FONDEO (solo backtesting) =====================
        const FONDEO_DEFAULTS = {
            phases: 2, target1: 8, target2: 5,
            dailyDD: 5, monthlyDD: null, maxDD: 10, riskPerTrade: null, ddType: "static",
            minTradingDays: 4, minProfitDays: 0,
            consistency: false, consistencyPct: 30,
            profitSplit: 80
        };

        function isFondeoSession(session) {
            return Boolean(session) && session.mode === "fondeo";
        }

        function getFondeoRules(session) {
            return { ...FONDEO_DEFAULTS, ...(session?.fondeo || {}) };
        }

        function getSelectedSessionMode() {
            const checked = document.querySelector('input[name="sessionMode"]:checked');
            return checked ? checked.value : "libre";
        }

        function toggleFondeoRules() {
            const isFondeo = getSelectedSessionMode() === "fondeo";
            document.getElementById("fondeoRulesContainer").classList.toggle("hidden", !isFondeo);
            document.getElementById("fondeoTarget2Container").classList.toggle("hidden", document.getElementById("inputFondeoPhases").value !== "2");
            document.getElementById("inputFondeoConsistencyPct").disabled = !document.getElementById("inputFondeoConsistency").checked;
        }

        function fillFondeoForm(session) {
            const rules = getFondeoRules(session);
            const setValue = (id, value) => { document.getElementById(id).value = value === null || value === undefined ? "" : value; };
            const mode = isFondeoSession(session) ? "fondeo" : "libre";
            document.querySelectorAll('input[name="sessionMode"]').forEach(input => { input.checked = input.value === mode; });
            setValue("inputFondeoPhases", String(rules.phases));
            setValue("inputFondeoSplit", rules.profitSplit);
            setValue("inputFondeoTarget1", rules.target1);
            setValue("inputFondeoTarget2", rules.target2);
            setValue("inputFondeoDailyDD", rules.dailyDD);
            setValue("inputFondeoMonthlyDD", rules.monthlyDD);
            setValue("inputFondeoMaxDD", rules.maxDD);
            setValue("inputFondeoRiskPerTrade", rules.riskPerTrade);
            setValue("inputFondeoDDType", rules.ddType);
            setValue("inputFondeoMinDays", rules.minTradingDays);
            setValue("inputFondeoMinProfitDays", rules.minProfitDays);
            document.getElementById("inputFondeoConsistency").checked = Boolean(rules.consistency);
            setValue("inputFondeoConsistencyPct", rules.consistencyPct);
            toggleFondeoRules();
        }

        function readFondeoForm() {
            const num = (id, fallback) => {
                const raw = document.getElementById(id).value;
                const value = parseFloat(raw);
                return raw === "" || !Number.isFinite(value) ? fallback : value;
            };
            const optionalLimit = id => {
                const value = num(id, null);
                return value !== null && value > 0 ? value : null;
            };
            return {
                phases: document.getElementById("inputFondeoPhases").value === "1" ? 1 : 2,
                target1: Math.max(0, num("inputFondeoTarget1", FONDEO_DEFAULTS.target1)),
                target2: Math.max(0, num("inputFondeoTarget2", FONDEO_DEFAULTS.target2)),
                dailyDD: optionalLimit("inputFondeoDailyDD"),
                monthlyDD: optionalLimit("inputFondeoMonthlyDD"),
                maxDD: optionalLimit("inputFondeoMaxDD"),
                riskPerTrade: optionalLimit("inputFondeoRiskPerTrade"),
                ddType: document.getElementById("inputFondeoDDType").value === "trailing" ? "trailing" : "static",
                minTradingDays: Math.max(0, Math.round(num("inputFondeoMinDays", 0))),
                minProfitDays: Math.max(0, Math.round(num("inputFondeoMinProfitDays", 0))),
                consistency: document.getElementById("inputFondeoConsistency").checked,
                consistencyPct: Math.min(100, Math.max(1, num("inputFondeoConsistencyPct", FONDEO_DEFAULTS.consistencyPct))),
                profitSplit: Math.min(100, Math.max(0, num("inputFondeoSplit", FONDEO_DEFAULTS.profitSplit)))
            };
        }

        function applyFondeoFormToSession(newItem, existing) {
            // Conserva el estado de la simulación (retiros, reinicios, celebraciones) al editar la sesión
            ["withdrawals", "celebratedPhases", "fondeoStartAfter", "notifiedFailureKey"].forEach(key => {
                if (existing && existing[key] !== undefined) newItem[key] = existing[key];
            });
            newItem.mode = getSelectedSessionMode();
            if (newItem.mode === "fondeo") {
                newItem.fondeo = readFondeoForm();
                if (!existing || !isFondeoSession(existing)) newItem.celebratedPhases = 0;
            }
        }

        function configureTradeFondeoPhaseField(sessionId = activeSessionId, trade = null) {
            const container = document.getElementById("tradeFondeoPhaseContainer");
            const select = document.getElementById("inputFondeoPhase");
            if (!container || !select) return;
            if (currentMode !== "backtesting" || isGlobalTradeContext) {
                container.classList.add("hidden");
                return;
            }
            const session = backtestSessions.find(item => String(item.id) === String(sessionId));
            if (!isFondeoSession(session)) {
                container.classList.add("hidden");
                return;
            }
            const rules = getFondeoRules(session);
            const _isEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            const options = [];
            for (let i = 0; i <= rules.phases; i++) {
                const label = getFondeoPhaseLabel(i, rules);
                options.push(`<option value="${i + 1}">${label}</option>`);
            }
            select.innerHTML = options.join("");
            const sim = simulateFondeo(session);
            const inferredPhase = trade
                ? (Number(trade.fondeoPhase) || sim.phaseByTradeId[String(trade.id)] || (sim.phase.index + 1))
                : (sim.phase.index + 1);
            const clampedPhase = Math.min(rules.phases + 1, Math.max(1, inferredPhase));
            select.value = String(clampedPhase);
            container.classList.remove("hidden");
        }

        function fondeoEventKey(fecha, hora) {
            return `${fecha || ""}T${hora || "00:00"}`;
        }

        function formatFondeoMoney(value) {
            return `$${(Number(value) || 0).toLocaleString("es-AR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
        }

        function formatFondeoDate(fecha) {
            if (!fecha) return "—";
            const date = new Date(`${fecha}T00:00:00`);
            const _fdLang = (typeof window.i18n !== "undefined") ? window.i18n.getLanguage() : "es";
            const _fdLoc = _fdLang === "en" ? "en-US" : "es-AR";
            return Number.isNaN(date.getTime()) ? fecha : date.toLocaleDateString(_fdLoc, { day: "2-digit", month: "short", year: "numeric" });
        }

        function getFondeoPhaseLabel(index, rules) {
            const _pEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            return index < rules.phases ? (_pEn ? `Phase ${index + 1}` : `Fase ${index + 1}`) : (_pEn ? "Funded" : "Fondeada");
        }

        // Reproduce las operaciones de la sesión en orden cronológico respetando el aislamiento entre fases.
        function simulateFondeo(session) {
            const rules = getFondeoRules(session);
            const base = Number(session.balance) || 10000;
            const startAfter = session.fondeoStartAfter || "";

            const events = [];
            trades.forEach(trade => {
                if (String(trade.sessionId) !== String(session.id) || !isResolvedTrade(trade) || !trade.fecha) return;
                const rawExplicit = trade.fondeoPhase !== undefined && trade.fondeoPhase !== null && trade.fondeoPhase !== ""
                    ? Math.round(Number(trade.fondeoPhase))
                    : NaN;
                const explicitPhaseIdx = Number.isFinite(rawExplicit) && rawExplicit >= 1
                    ? Math.min(rules.phases, Math.max(0, rawExplicit - 1))
                    : null;
                events.push({
                    type: "trade",
                    key: fondeoEventKey(trade.fecha, trade.hora),
                    fecha: trade.fecha,
                    orderId: Number(trade.id) || 0,
                    explicitPhaseIdx,
                    trade,
                    pnl: base * (getTradeOutcome(trade) / 100)
                });
            });
            (Array.isArray(session.withdrawals) ? session.withdrawals : []).forEach(withdrawal => {
                events.push({
                    type: "withdrawal",
                    key: fondeoEventKey(withdrawal.fecha, "23:59:59"),
                    fecha: withdrawal.fecha,
                    orderId: Number(withdrawal.id) || 0,
                    explicitPhaseIdx: null,
                    withdrawal
                });
            });
            events.sort((a, b) => a.key.localeCompare(b.key) || (a.type === "withdrawal") - (b.type === "withdrawal") || (a.orderId - b.orderId));

            const newPhase = (index, fecha = null) => ({ index, balance: base, hwm: base, days: {}, trades: 0, startFecha: fecha });
            let phase = newPhase(0);
            let currentDay = null, dayStartBalance = base, currentMonth = null, monthStartBalance = base;
            let status = "active", failure = null;
            const history = [];
            const withdrawals = [];
            const phaseByTradeId = {};
            const consumed = new Set();

            const getTarget = index => (index === 0 ? rules.target1 : rules.target2);
            const getFloor = () => {
                if (!rules.maxDD) return null;
                const limit = base * rules.maxDD / 100;
                // Trailing: sigue al máximo alcanzado, pero nunca sube por encima del saldo base
                return rules.ddType === "trailing" ? Math.min(phase.hwm - limit, base) : base - limit;
            };
            const evaluate = () => {
                const profit = phase.balance - base;
                const dayValues = Object.values(phase.days);
                const tradingDays = dayValues.length;
                const profitDays = dayValues.filter(value => value > 0.004).length;
                const bestDay = dayValues.length ? Math.max(0, ...dayValues) : 0;
                const consistencyRatio = profit > 0 ? (bestDay / profit) * 100 : null;
                const consistencyOk = !rules.consistency || (consistencyRatio !== null && consistencyRatio <= rules.consistencyPct + 1e-9);
                const isFunded = phase.index >= rules.phases;
                const targetAmount = isFunded ? null : base * getTarget(phase.index) / 100;
                const targetOk = isFunded || profit >= targetAmount - 1e-9;
                const daysOk = tradingDays >= rules.minTradingDays;
                const profitDaysOk = profitDays >= rules.minProfitDays;
                return {
                    profit, profitPct: (profit / base) * 100, targetAmount, targetOk,
                    tradingDays, profitDays, bestDay, consistencyRatio, consistencyOk, daysOk, profitDaysOk,
                    passed: !isFunded && targetOk && daysOk && profitDaysOk && consistencyOk
                };
            };

            let lastEventFecha = null;
            for (let passPhaseIdx = 0; passPhaseIdx <= rules.phases; passPhaseIdx++) {
                if (phase.index !== passPhaseIdx || status !== "active") break;
                let advancedInPass = false;

                for (let idx = 0; idx < events.length; idx++) {
                    if (consumed.has(idx)) continue;
                    const event = events[idx];
                    if (startAfter && event.key <= startAfter) {
                        consumed.add(idx);
                        continue;
                    }

                    if (event.type === "withdrawal") {
                        // Los retiros corresponden al tramo Fondeado (o fallan si no estaba fondeada al evaluar la fecha)
                        if (passPhaseIdx < rules.phases) continue;
                        consumed.add(idx);
                        const item = { ...event.withdrawal, applied: false, reason: "" };
                        const available = phase.balance - base;
                        if (status !== "active") item.reason = "La cuenta estaba quemada";
                        else if (phase.index < rules.phases) item.reason = "La cuenta aún no estaba fondeada";
                        else if (!(item.amount > 0) || item.amount > available + 0.005) item.reason = "Monto mayor al beneficio disponible";
                        else {
                            item.applied = true;
                            phase.balance -= item.amount;
                            phase.hwm = phase.balance;
                            // El retiro no cuenta como pérdida para los drawdowns diario/mensual
                            if (currentDay === event.fecha) dayStartBalance -= item.amount;
                            if (currentMonth === event.fecha.slice(0, 7)) monthStartBalance -= item.amount;
                        }
                        withdrawals.push(item);
                        continue;
                    }

                    // Respetar aislamiento estricto de fase cuando el trade está etiquetado explícitamente
                    if (event.explicitPhaseIdx !== null && event.explicitPhaseIdx !== passPhaseIdx) {
                        continue;
                    }

                    consumed.add(idx);
                    phaseByTradeId[String(event.trade.id)] = passPhaseIdx + 1;
                    lastEventFecha = event.fecha;

                    if (status !== "active") continue;

                    const tradeRisk = Number(event.trade.riesgo) || 0;
                    if (rules.riskPerTrade && tradeRisk > rules.riskPerTrade + 1e-9) {
                        status = "failed";
                        failure = {
                            reason: `Límite de riesgo por trade (${rules.riskPerTrade}%)`,
                            key: event.key,
                            fecha: event.fecha,
                            phaseIndex: phase.index,
                            balance: phase.balance
                        };
                        continue;
                    }

                    if (!phase.startFecha) phase.startFecha = event.fecha;
                    if (event.fecha !== currentDay) { currentDay = event.fecha; dayStartBalance = phase.balance; }
                    const month = event.fecha.slice(0, 7);
                    if (month !== currentMonth) { currentMonth = month; monthStartBalance = phase.balance; }

                    phase.balance += event.pnl;
                    phase.hwm = Math.max(phase.hwm, phase.balance);
                    phase.days[event.fecha] = (phase.days[event.fecha] || 0) + event.pnl;
                    phase.trades++;

                    let reason = null;
                    const floor = getFloor();
                    if (rules.dailyDD && phase.balance <= dayStartBalance - base * rules.dailyDD / 100 + 1e-9) reason = "Drawdown diario";
                    else if (rules.monthlyDD && phase.balance <= monthStartBalance - base * rules.monthlyDD / 100 + 1e-9) reason = "Drawdown mensual";
                    else if (floor !== null && phase.balance <= floor + 1e-9) reason = rules.ddType === "trailing" ? "Drawdown máximo (trailing)" : "Drawdown máximo";
                    if (reason) {
                        status = "failed";
                        failure = { reason, key: event.key, fecha: event.fecha, phaseIndex: phase.index, balance: phase.balance };
                        continue;
                    }

                    const result = evaluate();
                    if (result.passed) {
                        history.push({ index: phase.index, startFecha: phase.startFecha, endFecha: event.fecha, profit: result.profit, profitPct: result.profitPct, tradingDays: result.tradingDays, trades: phase.trades });
                        // Cualquier trade explícitamente fijado en esta fase que haya quedado después cronológicamente pertenece a esta fase y no salta a la siguiente
                        for (let remIdx = idx + 1; remIdx < events.length; remIdx++) {
                            const remEv = events[remIdx];
                            if (!consumed.has(remIdx) && remEv.type === "trade" && remEv.explicitPhaseIdx === passPhaseIdx) {
                                consumed.add(remIdx);
                                phaseByTradeId[String(remEv.trade.id)] = passPhaseIdx + 1;
                            }
                        }
                        phase = newPhase(phase.index + 1);
                        currentDay = null;
                        currentMonth = null;
                        advancedInPass = true;
                        break;
                    }
                }

                if (!advancedInPass) break;
            }

            // Asignar etiqueta de fase a eventos restantes no ejecutados (para mostrar badge correcto en UI)
            events.forEach(ev => {
                if (ev.type === "trade" && !phaseByTradeId[String(ev.trade.id)]) {
                    phaseByTradeId[String(ev.trade.id)] = (ev.explicitPhaseIdx !== null ? ev.explicitPhaseIdx : phase.index) + 1;
                }
            });

            const dailyUsed = currentDay ? Math.max(0, dayStartBalance - phase.balance) : 0;
            const monthlyUsed = currentMonth ? Math.max(0, monthStartBalance - phase.balance) : 0;
            return {
                rules, base, status, failure, history, withdrawals,
                phase, phaseByTradeId, metrics: evaluate(), floor: getFloor(),
                funded: phase.index >= rules.phases,
                currentDay, dailyUsed, currentMonth, monthlyUsed,
                lastFecha: lastEventFecha || (events.length ? events[events.length - 1].fecha : null),
                totalWithdrawn: withdrawals.filter(item => item.applied).reduce((sum, item) => sum + item.amount, 0)
            };
        }

        function renderSessionModeRow(session) {
            if (!isFondeoSession(session)) {
                const _mEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            return `<div class="text-gray-400 font-semibold text-left">${_mEn ? "Mode:" : "Modo:"}</div><div class="text-gray-300 text-right font-medium">${_mEn ? "Free trading" : "Trading libre"}</div>`;
            }
            const sim = simulateFondeo(session);
            const _smEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            const label = sim.status === "failed" ? (_smEn ? "Breached" : "Quemada") : getFondeoPhaseLabel(sim.phase.index, sim.rules);
            const color = sim.status === "failed" ? "text-red-400" : (sim.funded ? "text-emerald-400" : "text-amber-300");
            return `<div class="text-gray-400 font-semibold text-left">${_smEn ? "Mode:" : "Modo:"}</div><div class="${color} text-right font-bold"><i class="fa-solid fa-trophy mr-1"></i>${_smEn ? "Prop Firm" : "Fondeo"} · ${label}</div>`;
        }

        function getActiveFondeoSession() {
            if (currentMode !== "backtesting" || isGlobalMetricsView || !activeSessionId) return null;
            const session = backtestSessions.find(item => String(item.id) === String(activeSessionId));
            return isFondeoSession(session) ? session : null;
        }

        function persistBacktestSessionsQuietly() {
            dbSet(STORAGE_KEY_SESSIONS, backtestSessions).catch(() => {});
        }

        // Felicita al superar una fase y avisa si la cuenta se quema (una sola vez por evento)
        function checkFondeoMilestones(session, sim) {
            let changed = false;
            const passed = sim.history.length;
            if (session.celebratedPhases === undefined) {
                session.celebratedPhases = passed;
                changed = true;
            } else if (passed > session.celebratedPhases) {
                const funded = passed >= sim.rules.phases;
                const last = sim.history[passed - 1];
                showFondeoCelebration(
                    funded ? "¡Cuenta fondeada!" : `¡Fase ${passed} superada!`,
                    funded
                        ? `Superaste todas las fases con +${last.profitPct.toFixed(2)}%. El balance vuelve a ${formatFondeoMoney(sim.base)} y ya puedes simular retiros.`
                        : `Lograste +${last.profitPct.toFixed(2)}% en ${last.tradingDays} ${last.tradingDays === 1 ? "día" : "días"} de trading. Empieza la Fase ${passed + 1} con ${formatFondeoMoney(sim.base)}.`,
                    funded
                );
                session.celebratedPhases = passed;
                changed = true;
            } else if (passed < session.celebratedPhases) {
                session.celebratedPhases = passed;
                changed = true;
            }

            const failureKey = sim.failure ? `${sim.failure.key}|${sim.failure.reason}` : null;
            if (failureKey && session.notifiedFailureKey !== failureKey) {
                showToast(`Cuenta quemada: ${sim.failure.reason} (${formatFondeoDate(sim.failure.fecha)})`, true);
                session.notifiedFailureKey = failureKey;
                changed = true;
            } else if (!failureKey && session.notifiedFailureKey) {
                delete session.notifiedFailureKey;
                changed = true;
            }
            if (changed) persistBacktestSessionsQuietly();
        }

        function showFondeoCelebration(title, message, isFunded) {
            document.querySelectorAll(".fondeo-celebration").forEach(element => element.remove());
            const overlay = document.createElement("div");
            overlay.className = "fondeo-celebration";
            const colors = ["#f59e0b", "#10b981", "#3b82f6", "#a855f7", "#ef4444", "#facc15", "#14b8a6"];
            let confetti = "";
            for (let i = 0; i < 140; i++) {
                const style = [
                    `left:${Math.random() * 100}%`,
                    `background:${colors[i % colors.length]}`,
                    `animation-duration:${2.6 + Math.random() * 2.4}s`,
                    `animation-delay:${Math.random() * 0.9}s`,
                    `--drift:${Math.round(Math.random() * 240 - 120)}px`,
                    `--spin:${Math.round(Math.random() * 1080 - 540)}deg`,
                    `width:${6 + Math.random() * 7}px`,
                    `height:${10 + Math.random() * 10}px`
                ].join(";");
                confetti += `<span class="fondeo-confetti" style="${style}"></span>`;
            }
            overlay.innerHTML = `${confetti}
                <div class="fondeo-celebration-card bg-card w-full max-w-sm rounded-2xl border ${isFunded ? "border-emerald-500/50" : "border-amber-500/50"} p-7 text-center shadow-2xl">
                    <div class="fondeo-celebration-trophy mx-auto mb-4 grid h-20 w-20 place-items-center rounded-full ${isFunded ? "bg-emerald-900/40" : "bg-amber-900/30"}">
                        <i class="fa-solid ${isFunded ? "fa-sack-dollar text-emerald-400" : "fa-trophy text-amber-400"} text-4xl"></i>
                    </div>
                    <h3 class="text-2xl font-bold text-white">${escapeGalleryHtml(title)}</h3>
                    <p class="mt-3 text-sm leading-relaxed text-gray-300">${escapeGalleryHtml(message)}</p>
                    <button type="button" data-fondeo-close class="mt-6 rounded-lg ${isFunded ? "bg-green-600 hover:bg-green-500" : "bg-amber-600 hover:bg-amber-500"} px-6 py-2.5 text-sm font-bold text-white transition">¡Vamos! <i class="fa-solid fa-rocket ml-1"></i></button>
                </div>`;
            const close = () => overlay.remove();
            overlay.addEventListener("click", event => {
                if (event.target === overlay || event.target.closest("[data-fondeo-close]")) close();
            });
            document.body.appendChild(overlay);
            setTimeout(() => overlay.querySelectorAll(".fondeo-confetti").forEach(piece => piece.remove()), 6500);
        }

        function renderFondeoPanel() {
            try {
                const panel = document.getElementById("fondeo-panel");
                if (!panel) return;
                if (currentMode !== "backtesting") {
                    panel.classList.add("hidden");
                    panel.innerHTML = "";
                    return;
                }
                const session = getActiveFondeoSession();
                if (!session || !isFondeoSession(session)) {
                    panel.classList.add("hidden");
                    panel.innerHTML = "";
                    return;
                }
                const sim = simulateFondeo(session);
                checkFondeoMilestones(session, sim);
                panel.classList.remove("hidden");
                panel.innerHTML = buildFondeoPanelHtml(session, sim);
            } catch (err) {
                console.error("Error al renderizar panel de fondeo:", err);
            }
        }

        function buildFondeoPanelHtml(session, sim) {
            const { rules, base, metrics } = sim;
            const toneText = { ok: "text-emerald-400", warn: "text-amber-300", bad: "text-red-400", info: "text-blue-300", muted: "text-gray-300" };
            const toneFill = { ok: "bg-emerald-500", warn: "bg-amber-500", bad: "bg-red-500", info: "bg-blue-500", muted: "bg-gray-500" };
            const usageTone = pct => (pct >= 80 ? "bad" : (pct >= 50 ? "warn" : "ok"));
            const card = (title, value, sub, pct = null, tone = "muted") => `
                <div class="rounded-lg border border-main bg-gray-900/60 p-3">
                    <p class="text-[11px] font-semibold uppercase tracking-wide text-gray-400">${title}</p>
                    <p class="mt-1 text-lg font-bold ${toneText[tone]}">${value}</p>
                    ${pct === null ? "" : `<div class="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-gray-800"><div class="h-full rounded-full ${toneFill[tone]}" style="width:${Math.max(0, Math.min(100, pct)).toFixed(1)}%"></div></div>`}
                    <p class="mt-1.5 text-xs text-gray-500">${sub}</p>
                </div>`;

            const failed = sim.status === "failed";
            const phaseLabel = getFondeoPhaseLabel(sim.phase.index, rules);
            const statusBadge = failed
                ? `<span class="rounded-full border border-red-700 bg-red-900/40 px-3 py-1 text-xs font-bold text-red-400"><i class="fa-solid fa-fire mr-1"></i>${window.t('prop.burned_account','Cuenta quemada')} · ${phaseLabel}</span>`
                : (sim.funded
                    ? `<span class="rounded-full border border-emerald-700 bg-emerald-900/40 px-3 py-1 text-xs font-bold text-emerald-400"><i class="fa-solid fa-sack-dollar mr-1"></i>${window.t('prop.funded','Fondeada')}</span>`
                    : `<span class="rounded-full border border-amber-700 bg-amber-900/30 px-3 py-1 text-xs font-bold text-amber-300"><i class="fa-solid fa-flag-checkered mr-1"></i>${phaseLabel} de ${rules.phases}</span>`);

            const ruleChips = [
                `${rules.phases} ${rules.phases === 1 ? window.t("chip.phase_singular","fase") : window.t("chip.phase_plural","fases")}`,
                `${window.t("chip.target_f1","Objetivo F1")} ${rules.target1}%` + (rules.phases === 2 ? ` · F2 ${rules.target2}%` : ""),
                rules.dailyDD ? `${window.t("chip.daily_dd","DD diario")} ${rules.dailyDD}%` : window.t("chip.no_daily_dd","Sin DD diario"),
                rules.monthlyDD ? `${window.t("chip.monthly_dd","DD mensual")} ${rules.monthlyDD}%` : null,
                rules.maxDD ? `${window.t("chip.max_dd","DD max.")} ${rules.maxDD}% ${rules.ddType === "trailing" ? "trailing" : window.t("chip.static","estatico")}` : window.t("chip.no_max_dd","Sin DD maximo"),
                rules.riskPerTrade ? `${window.t("chip.risk_per_trade","Riesgo/trade")} ≤ ${rules.riskPerTrade}%` : null,
                rules.minTradingDays ? `${window.t("chip.min_days","Min.")} ${rules.minTradingDays} ${window.t("chip.days","dias")}` : null,
                rules.minProfitDays ? `${window.t("chip.min_profit_days","Min.")} ${rules.minProfitDays} ${window.t("chip.profitable_days","dias rentables")}` : null,
                rules.consistency ? `${window.t("chip.consistency","Consistencia")} ≤ ${rules.consistencyPct}%` : null,
                `Split ${rules.profitSplit}%`
            ].filter(Boolean).map(text => `<span class="rounded border border-main bg-gray-900/60 px-2 py-0.5 text-[11px] text-gray-400">${text}</span>`).join("");

            // Tarjetas de métricas de la fase actual
            const cards = [];
            cards.push(card(
                window.t("prop.phase_balance","Balance de la fase"),
                formatFondeoMoney(sim.phase.balance),
                `${metrics.profit >= 0 ? "+" : ""}${formatFondeoMoney(metrics.profit)} (${metrics.profitPct >= 0 ? "+" : ""}${metrics.profitPct.toFixed(2)}%) · base ${formatFondeoMoney(base)}`,
                null,
                metrics.profit > 0 ? "ok" : (metrics.profit < 0 ? "bad" : "muted")
            ));
            if (!sim.funded) {
                const progress = metrics.targetAmount > 0 ? (Math.max(0, metrics.profit) / metrics.targetAmount) * 100 : 100;
                cards.push(card(window.t("prop.profit_target","Objetivo de beneficio"), `${Math.min(100, progress).toFixed(0)}%`, `${formatFondeoMoney(Math.max(0, metrics.profit))} ${window.t("prop.target_amount","de")} ${formatFondeoMoney(metrics.targetAmount)} (${(sim.phase.index === 0 ? rules.target1 : rules.target2)}%)`, progress, metrics.targetOk ? "ok" : "info"));
            } else {
                cards.push(card(window.t("prop.withdrawable_profit","Beneficio retirable"), formatFondeoMoney(Math.max(0, metrics.profit)), `${window.t("prop.your_split","Tu parte")} (${rules.profitSplit}%): ${formatFondeoMoney(Math.max(0, metrics.profit) * rules.profitSplit / 100)}`, null, metrics.profit > 0 ? "ok" : "muted"));
            }
            if (rules.dailyDD) {
                const limit = base * rules.dailyDD / 100;
                const pct = (sim.dailyUsed / limit) * 100;
                cards.push(card(window.t("prop.daily_drawdown","Drawdown diario"), `${formatFondeoMoney(sim.dailyUsed)} / ${formatFondeoMoney(limit)}`, sim.currentDay ? `${window.t("prop.last_traded_day","Ultimo dia operado")}: ${formatFondeoDate(sim.currentDay)}` : window.t("prop.no_trades_phase","Sin operaciones en esta fase"), pct, usageTone(pct)));
            }
            if (rules.monthlyDD) {
                const limit = base * rules.monthlyDD / 100;
                const pct = (sim.monthlyUsed / limit) * 100;
                cards.push(card(window.t("prop.monthly_drawdown","Drawdown mensual"), `${formatFondeoMoney(sim.monthlyUsed)} / ${formatFondeoMoney(limit)}`, sim.currentMonth ? `${window.t("calendar.month","Mes")}: ${sim.currentMonth}` : window.t("prop.no_trades_phase","Sin operaciones en esta fase"), pct, usageTone(pct)));
            }
            if (sim.floor !== null) {
                const limit = base * rules.maxDD / 100;
                const room = Math.max(0, sim.phase.balance - sim.floor);
                const usedPct = ((limit - Math.min(limit, room)) / limit) * 100;
                cards.push(card(`${window.t("prop.max_drawdown","Drawdown maximo")} ${rules.ddType === "trailing" ? "(trailing)" : "("+window.t("chip.static","estatico")+")"}`, `${window.t("funding.margin","Margen")} ${formatFondeoMoney(room)}`, `${window.t("funding.max_limit","Limite de balance")}: ${formatFondeoMoney(sim.floor)}`, usedPct, usageTone(usedPct)));
            }
            // Los requisitos de días y consistencia solo aplican a las fases de evaluación
            if (rules.minTradingDays && !sim.funded) {
                cards.push(card(window.t("prop.trading_days","Dias de trading"), `${metrics.tradingDays} / ${rules.minTradingDays}`, metrics.daysOk ? window.t("funding.req_met","Requisito cumplido") : `${window.t("prop.remaining_days","Faltan")} ${rules.minTradingDays - metrics.tradingDays}`, (metrics.tradingDays / rules.minTradingDays) * 100, metrics.daysOk ? "ok" : "info"));
            }
            if (rules.minProfitDays && !sim.funded) {
                cards.push(card(window.t("prop.profitable_days","Dias rentables"), `${metrics.profitDays} / ${rules.minProfitDays}`, metrics.profitDaysOk ? window.t("funding.req_met","Requisito cumplido") : `${window.t("prop.remaining_days","Faltan")} ${rules.minProfitDays - metrics.profitDays}`, (metrics.profitDays / rules.minProfitDays) * 100, metrics.profitDaysOk ? "ok" : "info"));
            }
            if (rules.consistency && !sim.funded) {
                const ratio = metrics.consistencyRatio;
                cards.push(card(window.t("chip.consistency","Consistencia"), ratio === null ? "—" : `${ratio.toFixed(1)}%`, `${window.t("funding.best_day_label","Mejor dia")} ${formatFondeoMoney(metrics.bestDay)} · ${window.t("funding.max_allowed","maximo permitido")} ${rules.consistencyPct}% ${window.t("funding.of_profit","del beneficio")}`, ratio === null ? null : (ratio / rules.consistencyPct) * 100, ratio === null ? "muted" : (metrics.consistencyOk ? "ok" : "bad")));
            }

            // Historial de fases superadas
            const timeline = sim.history.length
                ? sim.history.map(item => `
                    <div class="flex flex-wrap items-center gap-x-3 gap-y-1 rounded-lg border border-emerald-900/50 bg-emerald-900/20 px-3 py-2 text-xs">
                        <span class="font-bold text-emerald-400"><i class="fa-solid fa-circle-check mr-1"></i>${window.t('funding.phase','Fase')} ${item.index + 1} ${window.t('funding.phase_passed','superada')}</span>
                        <span class="text-gray-400">${formatFondeoDate(item.startFecha)} → ${formatFondeoDate(item.endFecha)}</span>
                        <span class="text-gray-300">+${item.profitPct.toFixed(2)}% · ${item.tradingDays} días · ${item.trades} ops</span>
                    </div>`).join("")
                : `<p class="text-xs text-gray-500">${window.t('funding.no_phase_passed','Aun no superaste ninguna fase')}${session.fondeoStartAfter ? " "+window.t('funding.in_this_attempt','en este intento') : ""}.</p>`;

            const failureBox = failed ? `
                <div class="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-red-900/50 bg-red-900/20 p-3 text-sm">
                    <div>
                        <p class="font-bold text-red-400"><i class="fa-solid fa-triangle-exclamation mr-1"></i>Se incumplió la regla: ${sim.failure.reason}</p>
                        <p class="mt-1 text-xs text-gray-400">${getFondeoPhaseLabel(sim.failure.phaseIndex, rules)} · ${formatFondeoDate(sim.failure.fecha)} · balance ${formatFondeoMoney(sim.failure.balance)}. Las operaciones posteriores no cuentan para este intento.</p>
                    </div>
                    <button type="button" onclick="restartFondeoAttempt()" class="rounded-lg bg-red-600 hover:bg-red-700 px-4 py-2 text-xs font-bold text-white transition"><i class="fa-solid fa-rotate-right mr-1"></i>Nuevo intento desde aquí</button>
                </div>` : "";

            const restartNote = session.fondeoStartAfter ? `
                <p class="text-xs text-gray-500"><i class="fa-solid fa-circle-info mr-1"></i>Intento reiniciado: solo cuentan las operaciones posteriores a ${formatFondeoDate(session.fondeoStartAfter.slice(0, 10))}.
                <button type="button" onclick="undoFondeoRestart()" class="ml-1 font-semibold text-blue-300 hover:text-blue-200">Deshacer reinicio</button></p>` : "";

            // Retiros simulados
            let withdrawalsHtml = "";
            if (sim.funded || sim.withdrawals.length) {
                const available = Math.max(0, metrics.profit);
                const rows = sim.withdrawals.length
                    ? sim.withdrawals.map(item => `
                        <div class="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-main bg-gray-900/60 px-3 py-2 text-xs">
                            <span class="text-gray-400">${formatFondeoDate(item.fecha)}</span>
                            <span class="font-bold ${item.applied ? "text-white" : "text-gray-500 line-through"}">${formatFondeoMoney(item.amount)}</span>
                            <span class="${item.applied ? "text-emerald-400" : "text-red-400"}">${item.applied ? `Recibes ${formatFondeoMoney(item.amount * rules.profitSplit / 100)}` : escapeGalleryHtml(item.reason)}</span>
                            <button type="button" onclick="deleteFondeoWithdrawal(${Number(item.id)})" class="text-gray-500 hover:text-red-400 transition" title="Eliminar retiro"><i class="fa-solid fa-trash"></i></button>
                        </div>`).join("")
                    : `<p class="text-xs text-gray-500">Todavía no simulaste retiros.</p>`;
                const canWithdraw = sim.funded && !failed && available > 0;
                withdrawalsHtml = `
                    <div class="space-y-3 rounded-lg border border-emerald-900/50 bg-emerald-900/20 p-4">
                        <div class="flex flex-wrap items-center justify-between gap-2">
                            <h4 class="text-sm font-bold text-emerald-400"><i class="fa-solid fa-money-bill-transfer mr-1"></i>Retiros simulados</h4>
                            <span class="text-xs text-gray-400">Total retirado: <strong class="text-white">${formatFondeoMoney(sim.totalWithdrawn)}</strong> · cobrado (${rules.profitSplit}%): <strong class="text-emerald-400">${formatFondeoMoney(sim.totalWithdrawn * rules.profitSplit / 100)}</strong></span>
                        </div>
                        <div class="flex flex-wrap items-end gap-2 text-xs">
                            <div>
                                <label class="block font-semibold text-gray-300 mb-1">Fecha</label>
                                <input type="date" id="fondeoWithdrawalDate" value="${sim.lastFecha || new Date().toISOString().split("T")[0]}" ${canWithdraw ? "" : "disabled"} class="bg-gray-900 border border-main rounded-lg px-2 py-1.5 text-white focus:outline-none focus:border-gray-500 disabled:opacity-40">
                            </div>
                            <div>
                                <label class="block font-semibold text-gray-300 mb-1">Monto ($)</label>
                                <input type="number" step="0.01" min="0" id="fondeoWithdrawalAmount" value="${available > 0 ? available.toFixed(2) : ""}" ${canWithdraw ? "" : "disabled"} class="w-32 bg-gray-900 border border-main rounded-lg px-2 py-1.5 text-white focus:outline-none focus:border-gray-500 disabled:opacity-40">
                            </div>
                            <button type="button" onclick="addFondeoWithdrawal()" ${canWithdraw ? "" : "disabled"} class="rounded-lg bg-green-600 hover:bg-green-700 px-4 py-2 font-bold text-white transition disabled:cursor-not-allowed disabled:opacity-40"><i class="fa-solid fa-hand-holding-dollar mr-1"></i>Simular retiro</button>
                            <span class="pb-2 text-gray-500">${canWithdraw ? `Disponible: ${formatFondeoMoney(available)}` : (failed ? "La cuenta está quemada." : (sim.funded ? "No hay beneficio para retirar." : "Disponible al estar fondeada."))}</span>
                        </div>
                        <div class="space-y-2">${rows}</div>
                    </div>`;
            }

            const activePhaseLabel = getFondeoPhaseLabel(sim.phase.index, rules);
            const _fpEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            const phaseButtons = [
                { val: "current", label: `${_fpEn ? "Current" : "Fase actual"} (${activePhaseLabel})` }
            ];
            for (let i = 0; i <= rules.phases; i++) {
                phaseButtons.push({ val: String(i + 1), label: getFondeoPhaseLabel(i, rules) });
            }
            phaseButtons.push({ val: "all", label: _fpEn ? "All phases" : "Todas las fases" });

            const phaseFilterHtml = `
                <div class="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-main/60">
                    <span class="text-[11px] font-semibold uppercase tracking-wide text-gray-400">
                        <i class="fa-solid fa-layer-group mr-1 text-amber-400"></i>${_fpEn ? "Dashboard & Table View:" : "Vista en Métricas y Tabla:"}
                    </span>
                    <div id="fondeo-phase-filter-bar" class="inline-flex flex-wrap gap-1.5">
                        ${phaseButtons.map(btn => {
                            const active = String(fondeoDashboardPhaseFilter) === btn.val;
                            const cls = active
                                ? "bg-amber-500 text-gray-950 border-amber-400 font-bold"
                                : "bg-gray-900/70 text-gray-300 border-main hover:text-white hover:bg-gray-800";
                            return `<button type="button" data-fondeo-filter="${btn.val}" onclick="setFondeoDashboardPhaseFilter('${btn.val}')" class="px-2.5 py-1 rounded-lg border text-[11px] transition cursor-pointer">${btn.label}</button>`;
                        }).join("")}
                    </div>
                </div>`;

            return `
                <div class="bg-card border ${failed ? "border-red-900/50" : (sim.funded ? "border-emerald-900/50" : "border-amber-900/50")} rounded-xl p-5 shadow space-y-4">
                    <div class="flex flex-wrap items-center justify-between gap-3">
                        <h2 class="flex items-center gap-2 text-base font-bold text-white"><i class="fa-solid fa-trophy text-amber-400"></i> ${window.t('funding.title','Simulacion de fondeo')}</h2>
                        ${statusBadge}
                    </div>
                    <div class="flex flex-wrap gap-1.5">${ruleChips}</div>
                    ${failureBox}
                    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">${cards.join("")}</div>
                    <div class="space-y-2">
                        <h4 class="text-xs font-bold uppercase tracking-wide text-gray-400">${window.t('funding.phase_progress','Progreso de fases')}</h4>
                        ${timeline}
                        ${restartNote}
                    </div>
                    ${withdrawalsHtml}
                    ${phaseFilterHtml}
                </div>`;
        }

        async function addFondeoWithdrawal() {
            const session = getActiveFondeoSession();
            if (!session) return;
            const sim = simulateFondeo(session);
            const amount = parseFloat(document.getElementById("fondeoWithdrawalAmount").value);
            const fecha = document.getElementById("fondeoWithdrawalDate").value;
            const available = Math.max(0, sim.metrics.profit);
            if (!sim.funded || sim.status === "failed") { showToast("Solo puedes retirar con la cuenta fondeada", true); return; }
            if (!fecha) { showToast("Elige la fecha del retiro", true); return; }
            if (!(amount > 0)) { showToast("Ingresa un monto válido", true); return; }
            if (amount > available + 0.005) { showToast(`El máximo disponible es ${formatFondeoMoney(available)}`, true); return; }
            if (sim.lastFecha && fecha < sim.lastFecha) { showToast("La fecha no puede ser anterior a la última operación", true); return; }
            session.withdrawals = [...(Array.isArray(session.withdrawals) ? session.withdrawals : []), { id: Date.now(), fecha, amount: Math.round(amount * 100) / 100 }];
            await saveToStorage();
            showToast(`Retiro simulado: recibes ${formatFondeoMoney(amount * sim.rules.profitSplit / 100)} (${sim.rules.profitSplit}%)`);
        }

        async function deleteFondeoWithdrawal(id) {
            const session = getActiveFondeoSession();
            if (!session || !confirm("¿Eliminar este retiro simulado?")) return;
            session.withdrawals = (session.withdrawals || []).filter(item => Number(item.id) !== Number(id));
            await saveToStorage();
            showToast("Retiro eliminado");
        }

        async function restartFondeoAttempt() {
            const session = getActiveFondeoSession();
            if (!session) return;
            const sim = simulateFondeo(session);
            if (!sim.failure) return;
            if (!confirm("¿Empezar un nuevo intento desde la Fase 1? Las operaciones anteriores se conservan, pero no contarán para la simulación.")) return;
            session.fondeoStartAfter = sim.failure.key;
            session.celebratedPhases = 0;
            await saveToStorage();
            renderFondeoPanel();
            showToast("Nuevo intento iniciado desde la Fase 1");
        }

        async function undoFondeoRestart() {
            const session = getActiveFondeoSession();
            if (!session) return;
            delete session.fondeoStartAfter;
            session.celebratedPhases = simulateFondeo(session).history.length;
            await saveToStorage();
            renderFondeoPanel();
            showToast("Reinicio deshecho");
        }

        function goToGallery(id) {
            switchTab('gallery');
            setTimeout(() => {
                const el = document.getElementById(`gallery-card-${id}`);
                if(el) { el.scrollIntoView({ behavior: 'smooth' }); el.classList.add('ring-2', 'ring-green-500'); setTimeout(() => el.classList.remove('ring-2'), 2000); }
            }, 50);
        }

        function formatTradeTrend(tendencia) {
            if (!tendencia) return "-";
            if (tendencia === "Favor") return (typeof window.t === "function") ? window.t("app_auto.favor", "Favor") : "Favor";
            if (tendencia === "Contra") return (typeof window.t === "function") ? window.t("app_auto.contra", "Contra") : "Contra";
            if (tendencia === "Sin clasificar") return (typeof window.t === "function") ? window.t("app_auto.sin_clasificar_mt5", "Sin clasificar") : "Sin clasificar";
            return escapeGalleryHtml(tendencia);
        }
        const formatTendencia = formatTradeTrend;

        function formatTradeStatus(estado) {
            if (!estado) return (typeof window.t === "function") ? window.t("app_auto.sin_activar", "Sin Activar") : "Sin Activar";
            if (estado === "Full TP" || estado === "SL" || estado === "BE") return estado;
            if (estado === "Parcial") return (typeof window.t === "function") ? window.t("app_auto.parcial", "Parcial") : "Parcial";
            if (estado === "Activa") return (typeof window.t === "function") ? window.t("app_auto.activa", "Activa") : "Activa";
            if (estado === "Cierre manual") return (typeof window.t === "function") ? window.t("app_auto.cierre_manual", "Cierre manual") : "Cierre manual";
            if (estado === "Pendiente") return (typeof window.t === "function") ? window.t("app_auto.pendiente", "Pendiente") : "Pendiente";
            if (estado === "Sin Activar") return (typeof window.t === "function") ? window.t("app_auto.sin_activar", "Sin Activar") : "Sin Activar";
            return estado;
        }

        function renderTable() {
            const tbody = document.getElementById("journal-table-body"); tbody.innerHTML = "";
            const showPairColumn = currentMode !== "backtesting";
            const showBalanceColumn = !isGlobalMetricsView;
            document.getElementById("journal-head-pair").classList.toggle("hidden", !showPairColumn);
            document.getElementById("journal-head-balance").classList.toggle("hidden", !showBalanceColumn);
            document.getElementById("filterParContainer").classList.toggle("hidden", !showPairColumn);
            const emptyRowColspan = 15 - (showPairColumn ? 0 : 1) - (showBalanceColumn ? 0 : 1);
            const textSearch = document.getElementById("filterSearch").value.toLowerCase();
                        const fList = getBaseTrades().filter(t => 
                checkPeriodMatch(t.fecha, document.getElementById("filterPeriodoType").value, 
                    document.getElementById("filterPeriodoYear").value,
                    document.getElementById("filterPeriodoMonth").value,
                    document.getElementById("filterPeriodoSub").value) &&
                (document.getElementById("filterEstado").value === "ALL" || t.estado === document.getElementById("filterEstado").value) &&
                (document.getElementById("filterSesion").value === "ALL" || normalizeSessionName(t.sesion) === document.getElementById("filterSesion").value) &&
                (!showPairColumn || document.getElementById("filterPar").value === "ALL" || (t.par||"").toUpperCase() === document.getElementById("filterPar").value) &&
                (!textSearch || ((t.notaAntes||'')+" "+(t.notaDespues||'')+(showPairColumn ? " "+(t.par||'') : "")).toLowerCase().includes(textSearch))
            );

            if (!fList.length) {
                const emptyMsg = (typeof window.t === "function") ? window.t("table.empty", "No se encontraron operaciones") : "No se encontraron operaciones";
                tbody.innerHTML = `<tr><td colspan="${emptyRowColspan}" class="p-8 text-center text-gray-500"><i class="fa-solid fa-search text-2xl mb-2 block"></i>${emptyMsg}</td></tr>`;
                return;
            }

            // Orden cronológico ascendente para cálculo exacto de acumulados y balances por operación
            const sortedAsc = [...fList].sort((a, b) => new Date((a.fecha || "") + "T" + (a.hora || "00:00")) - new Date((b.fecha || "") + "T" + (b.hora || "00:00")));

            let initialBalance = getActiveInitialBalance();
            let currentBalance = initialBalance;
            let acumPct = 0;

            const computedRows = sortedAsc.map(t => {
                const outcomePct = getTradeOutcome(t);
                const plDollar = initialBalance * (outcomePct / 100);
                currentBalance += plDollar;
                acumPct += outcomePct;
                return {
                    trade: t,
                    outcomePct,
                    plDollar,
                    currentBalance,
                    acumPct
                };
            });

            const activeFondeoForTable = (currentMode === "backtesting" && !isGlobalMetricsView) ? getActiveFondeoSession() : null;
            const activeFondeoSimForTable = activeFondeoForTable ? simulateFondeo(activeFondeoForTable) : null;

            // Mostramos los trades más nuevos primero (orden descendente)
            const rowsHtml = computedRows.reverse().map(({ trade: t, outcomePct, plDollar, currentBalance, acumPct }) => {
                const stColors = {
                    "Full TP":"bg-emerald-900/60 text-emerald-400 border-emerald-700",
                    "SL":"bg-red-900/60 text-red-400 border-red-700",
                    "BE":"bg-gray-800 text-gray-300 border-gray-600",
                    "Parcial":"bg-amber-900/60 text-amber-400 border-amber-700",
                    "Cierre manual":"bg-sky-900/60 text-sky-300 border-sky-700",
                    "Pendiente":"bg-purple-900/60 text-purple-400 border-purple-700",
                    "Activa":"bg-blue-900/60 text-blue-400 border-blue-700"
                };
                const isTableEn = typeof window.i18n !== 'undefined' && window.i18n.getLanguage() === 'en';
                let fondeoPhaseBadge = "";
                if (activeFondeoSimForTable) {
                    const pNum = activeFondeoSimForTable.phaseByTradeId[String(t.id)] || (t.fondeoPhase ? Number(t.fondeoPhase) : null);
                    if (pNum) {
                        const isFundedPhase = pNum > activeFondeoSimForTable.rules.phases;
                        const pShort = isFundedPhase ? (isTableEn ? "Funded" : "Fondeada") : `F${pNum}`;
                        const pCls = isFundedPhase
                            ? "bg-emerald-950/70 text-emerald-300 border-emerald-800"
                            : "bg-amber-950/70 text-amber-300 border-amber-800";
                        fondeoPhaseBadge = `<span class="inline-block ml-1 px-1.5 py-0.5 rounded border text-[9px] font-bold align-middle ${pCls}">${pShort}</span>`;
                    }
                }
                const st = `<span class="inline-block px-2 py-0.5 rounded font-semibold text-[11px] border ${stColors[t.estado] || 'bg-gray-900 text-gray-500 border-gray-800'}">${formatTradeStatus(t.estado)}</span>${fondeoPhaseBadge}${t.mt5 ? `<span class="inline-block ml-1 px-1 py-0.5 rounded bg-blue-950/70 text-blue-300 border border-blue-800 text-[9px] font-bold align-middle" title="Sincronizada con MetaTrader 5">MT5</span>` : ""}`;
                const ord = (t.orden||'').toLowerCase().includes("buy") ? `<span class="text-emerald-400 font-semibold"><i class="fa-solid fa-arrow-trend-up"></i> ${t.orden}</span>` : `<span class="text-red-400 font-semibold"><i class="fa-solid fa-arrow-trend-down"></i> ${t.orden}</span>`;
                
                const outColor = outcomePct > 0 ? "text-emerald-400" : (outcomePct < 0 ? "text-red-400" : "text-gray-400");
                const acumColor = acumPct > 0 ? "text-emerald-400" : (acumPct < 0 ? "text-red-400" : "text-gray-400");

                const dayName = t.fecha
                    ? new Date(`${t.fecha}T00:00:00`).toLocaleDateString(isTableEn ? 'en-US' : 'es-AR', { weekday: 'long' })
                    : '';
                const displayDate = (typeof window.i18n !== 'undefined') ? window.i18n.formatDateForDisplay(t.fecha) : t.fecha;
                const risk = Number(t.riesgo);
                const rr = Number(t.rr);
                const tradeKey = isGlobalMetricsView ? Number(t.globalId) : Number(t.id);
                const safeTendencia = escapeGalleryHtml(formatTradeTrend(t.tendencia));

                return `
                    <tr class="bg-card-hover transition">
                        <td class="px-2 py-2 font-mono whitespace-nowrap">${escapeGalleryHtml(displayDate)}<br><span class="text-gray-500 text-[11px]">${escapeGalleryHtml(t.hora)}</span></td>
                        <td class="px-2 py-2 text-gray-300 capitalize">${escapeGalleryHtml(dayName)}</td>
                        ${showPairColumn ? `<td class="px-2 py-2 font-bold text-white"><span class="bg-gray-800 px-2 py-0.5 rounded border border-main">${escapeGalleryHtml((t.par || '-').toUpperCase())}</span></td>` : ""}
                        <td class="px-2 py-2"><span class="bg-gray-900 text-gray-400 px-2 py-0.5 rounded border border-gray-800">${escapeGalleryHtml(normalizeSessionName(t.sesion) || '-')}</span></td>
                        <td class="px-2 py-2 text-gray-400">${safeTendencia}</td>
                        <td class="px-2 py-2 font-mono whitespace-nowrap"><span class="text-red-400">${escapeGalleryHtml(t.pipsSL)}</span> / <span class="text-emerald-400">${escapeGalleryHtml(t.pipsTP)}</span></td>
                        <td class="px-2 py-2 whitespace-nowrap">${ord}</td>
                        <td class="px-2 py-2 font-bold text-yellow-400 font-mono whitespace-nowrap">1:${Number.isFinite(rr) ? rr.toFixed(1) : '0.0'}</td>
                        <td class="px-2 py-2 font-mono whitespace-nowrap">${Number.isFinite(risk) ? risk.toFixed(1) : '0.0'}%</td>
                        <td class="px-2 py-2">${st}</td>
                        <td class="px-2 py-2 font-mono whitespace-nowrap"><div class="${outColor} font-bold">${outcomePct > 0 ? '+' : ''}${outcomePct.toFixed(2)}%</div></td>
                        <td class="px-2 py-2 font-mono ${acumColor} font-bold whitespace-nowrap">${acumPct >= 0 ? '+' : ''}${acumPct.toFixed(2)}%</td>
                        ${showBalanceColumn ? `<td class="px-2 py-2 font-mono whitespace-nowrap"><div class="font-bold text-white">$${currentBalance.toFixed(2)}</div><div class="${plDollar > 0 ? 'text-emerald-400' : (plDollar < 0 ? 'text-red-400' : 'text-gray-500')} text-[10px]">P/L: $${plDollar.toFixed(2)}</div></td>` : ""}
                        <td class="px-2 py-2 text-center">
                            <button onclick="goToGallery(${tradeKey})" class="text-indigo-400 hover:text-indigo-300 transition" title="Ver Galería y Links"><i class="fa-solid fa-images text-lg"></i></button>
                        </td>
                        <td class="px-2 py-2 text-center whitespace-nowrap">
                            <button onclick="${isGlobalMetricsView ? `editGlobalMetricEntry(${tradeKey})` : `openTradeModal(${tradeKey})`}" class="text-gray-400 hover:text-white p-1 mr-1 transition" title="Editar"><i class="fa-solid fa-pen"></i></button>
                            <button onclick="${isGlobalMetricsView ? `deleteGlobalMetricEntry(${tradeKey})` : `deleteTrade(${tradeKey})`}" class="text-gray-500 hover:text-red-400 p-1 transition" title="Eliminar"><i class="fa-solid fa-trash"></i></button>
                        </td>
                    </tr>`;
            }).join("");

            tbody.innerHTML = rowsHtml;
        }

        // FUNCIONES DE LA GALERÍA Y LIGHTBOX COMPLETADAS
        function escapeGalleryHtml(value) {
            return String(value ?? "").replace(/[&<>"']/g, character => ({
                "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;"
            })[character]);
        }

        function getSafeGalleryUrl(value) {
            try {
                const url = new URL(String(value || "").trim());
                return url.protocol === "http:" || url.protocol === "https:" ? url.href : "";
            } catch (error) {
                return "";
            }
        }

        function getGalleryTradeKey(trade) {
            return isGlobalMetricsView ? Number(trade.globalId) : Number(trade.id);
        }

        function renderGalleryCommentEditor(trade, side) {
            const isBefore = side === "antes";
            const field = isBefore ? "notaAntes" : "notaDespues";
            const note = String(trade[field] || "");
            const galleryKey = getGalleryTradeKey(trade);
            const editorId = `gallery-note-${galleryKey}-${side}`;
            const escapedNote = escapeGalleryHtml(note);
            const buttonColor = isBefore ? "text-blue-300 hover:text-blue-200" : "text-purple-300 hover:text-purple-200";
            const editCommentLabel = (typeof window.t === "function") ? window.t("gallery.edit_comment", "Editar comentario") : "Editar comentario";
            const addCommentLabel = (typeof window.t === "function") ? window.t("gallery.add_comment", "Añadir comentario") : "Añadir comentario";
            const noCommentLabel = (typeof window.t === "function") ? window.t("gallery.no_comment", "Sin comentario todavía.") : "Sin comentario todavía.";
            const commentPlaceholder = (typeof window.t === "function") ? window.t("gallery.write_comment", "Escribe tu comentario...") : "Escribe tu comentario...";
            const cancelLabel = (typeof window.t === "function") ? window.t("btn.cancel", "Cancelar") : "Cancelar";
            const saveLabel = (typeof window.t === "function") ? window.t("btn.save", "Guardar") : "Guardar";
            const buttonText = note ? editCommentLabel : addCommentLabel;

            return `<div class="space-y-2">
                <div id="${editorId}-display" class="space-y-2">
                    ${note ? `<p class="text-xs text-gray-300 bg-gray-900/60 p-3 rounded-lg whitespace-pre-wrap break-words">${escapedNote}</p>` : `<p class="text-xs text-gray-500 italic">${noCommentLabel}</p>`}
                    <button type="button" onclick="toggleGalleryCommentEditor(${galleryKey}, '${side}', true)" class="inline-flex items-center gap-1.5 text-xs font-semibold ${buttonColor}"><i class="fa-solid fa-pen-to-square"></i>${buttonText}</button>
                </div>
                <div id="${editorId}-editor" class="hidden space-y-2">
                    <textarea id="${editorId}-input" rows="3" class="w-full resize-y rounded-lg border border-gray-700 bg-gray-950 p-3 text-xs text-white focus:border-indigo-400 focus:outline-none" placeholder="${commentPlaceholder}">${escapedNote}</textarea>
                    <div class="flex justify-end gap-2">
                        <button type="button" onclick="toggleGalleryCommentEditor(${galleryKey}, '${side}', false)" class="rounded-lg border border-gray-700 px-3 py-1.5 text-xs text-gray-300 hover:bg-gray-800">${cancelLabel}</button>
                        <button type="button" onclick="saveGalleryComment(${galleryKey}, '${side}')" class="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-indigo-500"><i class="fa-solid fa-floppy-disk"></i>${saveLabel}</button>
                    </div>
                </div>
            </div>`;
        }

        function renderTradingViewButton(value, isBefore) {
            const safeUrl = getSafeGalleryUrl(value);
            if (!safeUrl) return "";
            const color = isBefore
                ? "border-blue-500/30 bg-blue-950/50 text-blue-200 hover:bg-blue-900/70"
                : "border-purple-500/30 bg-purple-950/50 text-purple-200 hover:bg-purple-900/70";
            const _tvEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
            const buttonText = currentMode === "backtesting" ? (_tvEn ? "Open chart" : "Abrir gráfico") : (_tvEn ? "Open chart in TradingView" : "Abrir gráfico en TradingView");
            return `<a href="${escapeGalleryHtml(safeUrl)}" target="_blank" rel="noopener noreferrer" class="inline-flex w-fit items-center gap-2 rounded-lg border ${color} px-3 py-2 text-xs font-semibold transition"><i class="fa-solid fa-arrow-up-right-from-square"></i><span>${buttonText}</span></a>`;
        }

        function toggleGalleryCommentEditor(id, side, editing) {
            const trade = isGlobalMetricsView
                ? globalMetricsEntries.find(item => String(item.globalId) === String(id))
                : trades.find(item => String(item.id) === String(id));
            if (!trade || !["antes", "despues"].includes(side)) return;
            const editorId = `gallery-note-${id}-${side}`;
            document.getElementById(`${editorId}-display`).classList.toggle("hidden", editing);
            document.getElementById(`${editorId}-editor`).classList.toggle("hidden", !editing);
            if (!editing) document.getElementById(`${editorId}-input`).value = trade[side === "antes" ? "notaAntes" : "notaDespues"] || "";
        }

        async function saveGalleryComment(id, side) {
            if (!["antes", "despues"].includes(side)) return;
            const trade = isGlobalMetricsView
                ? globalMetricsEntries.find(item => String(item.globalId) === String(id))
                : trades.find(item => String(item.id) === String(id));
            if (!trade) return;

            const field = side === "antes" ? "notaAntes" : "notaDespues";
            const editorId = `gallery-note-${id}-${side}`;
            const note = document.getElementById(`${editorId}-input`).value.trim();
            if (isGlobalMetricsView) {
                trade[field] = note;
                trade.globalEdited = true;
                await saveGlobalMetricsStore();
                renderAll();
                showToast("Comentario actualizado en la copia global");
                return;
            }
            const linkedTrades = getEditReplicatedMembers(trade);
            const multiEntryId = trade.multiEntryId || (linkedTrades.length > 1 ? `multi-${Date.now()}-${trade.id}` : null);

            linkedTrades.forEach(linkedTrade => {
                const linkedIndex = trades.findIndex(item => String(item.id) === String(linkedTrade.id));
                if (linkedIndex === -1) return;
                trades[linkedIndex][field] = note;
                if (multiEntryId) trades[linkedIndex].multiEntryId = multiEntryId;
            });

            await saveToStorage();
            showToast(linkedTrades.length > 1 ? `Comentario actualizado en ${linkedTrades.length} operaciones` : "Comentario actualizado");
        }

        function renderGallery() {
            const container = document.getElementById("gallery-cards-container"); container.innerHTML = "";
            const activeTrades = getBaseTrades().filter(t => t.estado !== "Sin Activar");
            const analysisBeforeLabel = (typeof window.t === "function") ? window.t("gallery.analysis_before", "Análisis ANTES") : "Análisis ANTES";
            const analysisAfterLabel = (typeof window.t === "function") ? window.t("gallery.analysis_after", "Análisis DESPUÉS") : "Análisis DESPUÉS";
            const noTradesWithAnalysisLabel = (typeof window.t === "function") ? window.t("gallery.no_trades", "Aún no hay operaciones registradas con análisis.") : "Aún no hay operaciones registradas con análisis.";

            if (!activeTrades.length) { container.innerHTML = `<p class="text-gray-500 text-sm">${noTradesWithAnalysisLabel}</p>`; return; }

            [...activeTrades].reverse().forEach(t => {
                const out = getTradeOutcome(t);
                const galleryKey = getGalleryTradeKey(t);
                const hasA = t.imagenesAntes && t.imagenesAntes.length > 0;
                const hasD = t.imagenesDespues && t.imagenesDespues.length > 0;
                if(!hasA && !hasD && !t.notaAntes && !t.notaDespues && !t.linkAntes && !t.linkDespues) return;

                const borderColor = out > 0 ? 'border-emerald-900/50' : (out < 0 ? 'border-red-900/50' : 'border-main');
                const badgeColor = out > 0 ? 'bg-emerald-900/40 text-emerald-400 border-emerald-800' : (out < 0 ? 'bg-red-900/40 text-red-400 border-red-800' : 'bg-gray-800 text-gray-300 border-gray-600');

                let html = `<div id="gallery-card-${galleryKey}" class="bg-card border ${borderColor} rounded-xl p-5 shadow-lg relative transition-all">`;
                
                const safeGalTendencia = escapeGalleryHtml(formatTradeTrend(t.tendencia));
                html += `<div class="flex flex-wrap justify-between items-center mb-4 border-b border-main pb-2">
                    <div class="flex items-center gap-3"><span class="font-bold text-white">${escapeGalleryHtml(t.par)}</span><span class="text-xs text-gray-400"><i class="fa-regular fa-clock"></i> ${escapeGalleryHtml(t.fecha)} ${escapeGalleryHtml(t.hora)}</span><span class="text-[10px] bg-gray-800 px-2 py-0.5 rounded text-gray-300 border border-gray-700">${escapeGalleryHtml(normalizeSessionName(t.sesion))} / ${safeGalTendencia}</span></div>
                    <div class="font-bold font-mono px-3 py-1 rounded ${badgeColor}">${out > 0 ? '+' : ''}${out.toFixed(2)}%</div>
                </div>`;
                
                html += `<div class="grid grid-cols-1 md:grid-cols-2 gap-4">`;
                
                // ANTES
                html += `<div class="space-y-2">
                    <h4 class="text-sm font-bold text-gray-300 border-b border-gray-700 pb-1">${analysisBeforeLabel}</h4>
                    ${renderGalleryCommentEditor(t, "antes")}
                    ${renderTradingViewButton(t.linkAntes, true)}
                    <div class="flex flex-wrap gap-2 mt-2">
                        ${(t.imagenesAntes || []).map(src => `<img src="${escapeGalleryHtml(src)}" class="h-24 w-auto rounded cursor-pointer border border-gray-600 hover:border-gray-400 transition" onclick="openLightbox(this.src)">`).join('')}
                    </div>
                </div>`;
                
                // DESPUÉS
                html += `<div class="space-y-2">
                    <h4 class="text-sm font-bold text-gray-300 border-b border-gray-700 pb-1">${analysisAfterLabel}</h4>
                    ${renderGalleryCommentEditor(t, "despues")}
                    ${renderTradingViewButton(t.linkDespues, false)}
                    <div class="flex flex-wrap gap-2 mt-2">
                        ${(t.imagenesDespues || []).map(src => `<img src="${escapeGalleryHtml(src)}" class="h-24 w-auto rounded cursor-pointer border border-gray-600 hover:border-gray-400 transition" onclick="openLightbox(this.src)">`).join('')}
                    </div>
                </div>`;

                html += `</div></div>`;
                container.innerHTML += html;
            });
        }

        function openLightbox(src) {
            document.getElementById("lightboxImg").src = src;
            document.getElementById("imageLightbox").classList.remove("hidden");
        }

        function closeLightbox() {
            document.getElementById("imageLightbox").classList.add("hidden");
            document.getElementById("lightboxImg").src = "";
        }

        /* =========================================================================
           PUENTE META TRADER 5 (opcional, solo lectura)
           Un script Python en `mt5_bridge/` lee posiciones/órdenes del terminal
           MetaTrader 5 abierto y las expone por HTTP local. Esta app pregunta por
           los eventos, los guarda en una bandeja persistente (IndexedDB) y recién
           después los convierte en operaciones. Si el puente está apagado, nada
           cambia: la Bitácora sigue funcionando 100% offline.
           ========================================================================= */

        function defaultMt5Config() {
            return {
                enabled: false,
                endpoint: "http://127.0.0.1:8765",
                token: "",
                symbolMap: {},  // { "US100M": "US100" } mapeo manual símbolo→par
                notifyOpen: true
            };
        }

        function defaultMt5Runtime() {
            return {
                lastEventId: 0,
                inbox: [],          // [{ receivedAt, event: { id, type, account, trade } }]
                newTradeIds: [],    // para el aviso en el chip (no autoabre el modal)
                unmappedLogins: [],
                tombstones: [],     // trades borrados que el puente no debe recrear
                connected: null,    // null = aún sin verificar
                lastError: "",
                lastAccount: null,
                lastSyncAt: null,
                processedCount: 0
            };
        }

        let mt5Config = null;
        let mt5Runtime = null;
        let mt5PollTimer = null;
        let mt5PollInFlight = false;
        let mt5TradeIdCounter = 0;

        function mt5NormalizeConfig(raw) {
            const config = defaultMt5Config();
            if (raw && typeof raw === "object") {
                if (typeof raw.enabled === "boolean") config.enabled = raw.enabled;
                if (typeof raw.endpoint === "string" && raw.endpoint.trim()) config.endpoint = raw.endpoint.trim().replace(/\/+$/, "");
                if (typeof raw.token === "string") config.token = raw.token.trim();
                if (typeof raw.symbolMap === "object" && raw.symbolMap && !Array.isArray(raw.symbolMap)) {
                    Object.entries(raw.symbolMap).forEach(([symbol, pair]) => {
                        if (symbol && pair) config.symbolMap[String(symbol).toUpperCase()] = String(pair).toUpperCase();
                    });
                }
                if (typeof raw.notifyOpen === "boolean") config.notifyOpen = raw.notifyOpen;
            }
            return config;
        }

        function mt5NormalizeRuntime(raw) {
            const runtime = defaultMt5Runtime();
            if (raw && typeof raw === "object") {
                runtime.lastEventId = Math.max(0, parseInt(raw.lastEventId, 10) || 0);
                if (Array.isArray(raw.inbox)) runtime.inbox = raw.inbox;
                if (Array.isArray(raw.newTradeIds)) runtime.newTradeIds = raw.newTradeIds;
                if (Array.isArray(raw.unmappedLogins)) runtime.unmappedLogins = raw.unmappedLogins;
                if (Array.isArray(raw.tombstones)) runtime.tombstones = raw.tombstones;
                if (typeof raw.connected === "boolean" || raw.connected === null) runtime.connected = raw.connected;
                if (typeof raw.lastError === "string") runtime.lastError = raw.lastError;
                if (typeof raw.lastAccount === "object" && raw.lastAccount !== null) runtime.lastAccount = raw.lastAccount;
                if (typeof raw.lastSyncAt === "string") runtime.lastSyncAt = raw.lastSyncAt;
                runtime.processedCount = Math.max(0, parseInt(raw.processedCount, 10) || 0);
            }
            return runtime;
        }

        async function initMt5Bridge() {
            if (mt5Config === null) {
                const storedConfig = await dbGet(STORAGE_KEY_MT5_CONFIG);
                mt5Config = mt5NormalizeConfig(storedConfig);
            }
            if (mt5Runtime === null) {
                const storedRuntime = await dbGet(STORAGE_KEY_MT5_STATE);
                mt5Runtime = mt5NormalizeRuntime(storedRuntime);
            }
            document.addEventListener("visibilitychange", () => {
                if (!document.hidden) requestMt5Poll();
            });
            if (mt5PollTimer === null) {
                mt5PollTimer = setInterval(() => { requestMt5Poll(); }, MT5_POLL_MILLIS);
            }
            await syncMt5AfterModeChange();
        }

        async function syncMt5AfterModeChange() {
            updateMt5HeaderBadge();
            await mt5ProcessInboxPersisted();
        }

        function saveMt5Config() {
            return dbSet(STORAGE_KEY_MT5_CONFIG, mt5Config).catch(() => {});
        }

        function saveMt5Runtime() {
            if (!mt5Runtime) return Promise.resolve();
            // La bandeja puede llegar grande si la app estuvo cerrada unos días:
            // solo se recorta cuando supera el límite razonable.
            if (mt5Runtime.inbox.length > 2000) mt5Runtime.inbox = mt5Runtime.inbox.slice(-2000);
            return dbSet(STORAGE_KEY_MT5_STATE, mt5Runtime).catch(() => {});
        }

        function mt5DescribeFetchError(error) {
            if (!error) return "Error desconocido del puente MT5";
            if (error.name === "AbortError") {
                return "Sin respuesta del puente (timeout de 6 s): revisá que la ventana del puente diga 'HTTP listo'";
            }
            const message = String((error && error.message) || error);
            if (/failed to fetch|networkerror|load failed|network request failed/i.test(message)) {
                return "El navegador bloqueó la conexión: probá el permiso de red local del navegador o abrí la Bitácora en Firefox";
            }
            return message;
        }

        async function mt5Fetch(path, options = {}) {
            if (typeof window.fetch !== "function") return null;
            const endpoint = mt5Config.endpoint || "http://127.0.0.1:8765";
            const controller = new AbortController();
            const timer = setTimeout(() => controller.abort(), 6000);
            try {
                const headers = { "Authorization": `Bearer ${mt5Config.token || ""}` };
                if (options.body) headers["Content-Type"] = "application/json";
                const response = await fetch(`${endpoint}${path}`, {
                    method: options.method || "GET",
                    headers,
                    body: options.body ? JSON.stringify(options.body) : undefined,
                    signal: controller.signal
                });
                if (response.status === 401) throw new Error("Token inválido o ausente en el puente MT5");
                if (!response.ok) throw new Error(`HTTP ${response.status} en el puente MT5`);
                return await response.json();
            } finally {
                clearTimeout(timer);
            }
        }

        async function requestMt5Poll(force = false) {
            if (!mt5Config || !mt5Runtime) return;
            if (!mt5Config.enabled) return;
            if (!force && document.hidden) return; // Sólo pestaña activa sincroniza.
            if (typeof window.fetch !== "function") return;
            if (mt5PollInFlight) return;
            mt5PollInFlight = true;
            try {
                const data = await mt5Fetch(`/events?since=${mt5Runtime.lastEventId}`);
                if (data === null) return;
                const events = Array.isArray(data.events) ? data.events : [];
                mt5Runtime.connected = true;
                mt5Runtime.lastError = "";
                mt5Runtime.lastAccount = data.account || mt5Runtime.lastAccount;
                mt5Runtime.lastSyncAt = new Date().toISOString();
                // 1) Persistimos la bandeja ANTES de ack al puente: nada se pierde.
                if (events.length) {
                    mt5Runtime.lastEventId = Math.max(mt5Runtime.lastEventId, parseInt(data.lastEventId, 10) || 0);
                    mt5Runtime.inbox = mt5Runtime.inbox.concat(events.map(event => ({ receivedAt: new Date().toISOString(), event })));
                    await saveMt5Runtime();
                    await mt5Ack(data.lastEventId);
                    updateMt5HeaderBadge();
                }
                // 2) En modo Real convertimos lo de la bandeja en operaciones.
                await mt5ProcessInboxPersisted();
            } catch (error) {
                mt5Runtime.connected = false;
                mt5Runtime.lastError = mt5DescribeFetchError(error);
                updateMt5HeaderBadge();
            } finally {
                mt5PollInFlight = false;
                if (force) updateMt5HeaderBadge();
            }
        }

        async function mt5Ack(lastEventId) {
            try {
                const payload = { since: parseInt(lastEventId, 10) || 0 };
                await mt5Fetch("/ack", { method: "POST", body: payload });
            } catch (error) {
                // Sin ack, el puente vuelve a enviar los eventos: el apply es
                // idempotente (mezcla por ticket, no duplica).
            }
        }

        function getMt5SymbolMap() {
            const map = {};
            Object.entries((mt5Config && mt5Config.symbolMap) || {}).forEach(([symbol, pair]) => {
                if (symbol && pair) map[String(symbol).toUpperCase()] = String(pair).toUpperCase();
            });
            return map;
        }

        function getMt5ParFromEvent(tradePayload) {
            const symbol = String(tradePayload.mt5Symbol || tradePayload.symbol || "").toUpperCase();
            const overrides = getMt5SymbolMap();
            if (overrides[symbol]) return overrides[symbol];
            const base = String(tradePayload.symbol || symbol).toUpperCase();
            return base.replace(/^(XAU|XAG|EUR|GBP|USD|JPY|CHF|AUD|NZD|CAD)[A-Z]{3}[A-Z0-9]+$/g, "$1");
        }

        function mt5IsoToParts(value, fallback = null) {
            try {
                const date = new Date(value);
                if (!Number.isFinite(date.getTime())) return fallback;
                const pad = n => String(n).padStart(2, "0");
                return {
                    fecha: `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`,
                    hora: `${pad(date.getHours())}:${pad(date.getMinutes())}`
                };
            } catch (error) {
                return fallback;
            }
        }

        function findMt5Account(eventPayload) {
            const login = String(eventPayload.account && (eventPayload.account.login || "") || "");
            if (!login) return null;
            return realAccounts.find(account => String(account.mt5Login || "").trim() === login) || null;
        }

        function findMt5Trade(eventPayload) {
            const info = eventPayload.trade || {};
            const positionId = parseInt(info.mt5PositionId, 10) || 0;
            const orderTicket = parseInt(info.mt5OrderTicket, 10) || 0;
            // Se busca en el array global de trades, no en la vista filtrada por
            // cuenta activa (getBaseTrades): el mapeo debe funcionar aunque esté
            // abierta la vista global o sin cuenta activa.
            return trades.find(trade => {
                const meta = trade.mt5;
                if (!meta) return false;
                if (String(meta.login) !== String(eventPayload.account && eventPayload.account.login || "")) return false;
                if (positionId && parseInt(meta.positionId, 10) === positionId) return true;
                if (orderTicket && parseInt(meta.orderTicket, 10) === orderTicket) return true;
                return false;
            });
        }

        function isMt5EventTombstoned(eventPayload) {
            const info = eventPayload.trade || {};
            const login = String(eventPayload.account && eventPayload.account.login || "");
            const key = `${login}:${parseInt(info.mt5PositionId, 10) || parseInt(info.mt5OrderTicket, 10) || 0}`;
            return mt5Runtime.tombstones.includes(key);
        }

        function addMt5TombstoneFromTrade(trade) {
            if (!trade || !trade.mt5 || !mt5Runtime) return;
            const meta = trade.mt5;
            const key = `${meta.login || ""}:${parseInt(meta.positionId, 10) || parseInt(meta.orderTicket, 10) || 0}`;
            if (!key.endsWith(":0") && !mt5Runtime.tombstones.includes(key)) {
                mt5Runtime.tombstones.push(key);
                // AAC: el corte de los más viejos nunca supera los 200 registros.
                if (mt5Runtime.tombstones.length > 200) mt5Runtime.tombstones = mt5Runtime.tombstones.slice(-200);
            }
        }

        function markMt5UnmappedLogin(eventPayload) {
            const login = String(eventPayload.account && eventPayload.account.login || "");
            if (login && !mt5Runtime.unmappedLogins.includes(login)) {
                mt5Runtime.unmappedLogins.push(login);
                showToast(`MT5: cuenta ${login} sin vincular. Cargale el Login MT5 a una cuenta Real.`, true);
            }
        }

        function mt5EventTradeInfo(eventPayload) {
            return eventPayload && typeof eventPayload.trade === "object" ? eventPayload.trade : {};
        }

        function mt5OrdenLabel(typeName) {
            const normalized = String(typeName || "").trim();
            if (["Buy Limit", "Sell Limit", "Buy Stop", "Sell Stop", "Market Buy", "Market Sell"].includes(normalized)) return normalized;
            if (normalized.toLowerCase() === "buy stop limit") return "Buy Stop";
            if (normalized.toLowerCase() === "sell stop limit") return "Sell Stop";
            return "Market Buy";
        }

        function mt5EstadoForEvent(eventPayload, info, fallbackEstado) {
            if (eventPayload.type === "order_placed") return "Pendiente";
            if (eventPayload.type === "order_filled" || eventPayload.type === "position_opened") return "Activa";
            if (eventPayload.type === "order_cancelled") return "Sin Activar";
            if (eventPayload.type === "position_partial") return "Parcial";
            if (eventPayload.type === "position_closed") {
                const label = String(info.mt5CloseState || "").trim();
                if (label === "Full TP" || label === "SL") return label;
                return "Cierre manual";
            }
            return fallbackEstado || "Activa";
        }

        function buildMt5Trade(eventPayload, account) {
            const info = mt5EventTradeInfo(eventPayload);
            const login = String(eventPayload.account && eventPayload.account.login || "");
            const defaultDate = mt5IsoToParts(new Date().toISOString(), {});
            const { fecha, hora } = { ...defaultDate, ...(mt5IsoToParts(info.mt5OpenedAt, {}) || {}) };
            const estado = mt5EstadoForEvent(eventPayload, info, "Activa");
            const initial = getRealInitialBalance(account);
            const riskMoney = Number(info.riskMoney) || 0;
            const riesgo = riskMoney > 0 && initial > 0 ? Math.round((riskMoney / initial) * 1000) / 10 : 0;
            const base = {
                fecha,
                hora,
                par: getMt5ParFromEvent(info),
                sesion: "Sin clasificar",
                tendencia: "Sin clasificar",
                pipsSL: Number(info.pipsSl) || 0,
                pipsTP: Number(info.pipsTp) || 0,
                rr: Number(info.rr) || 0,
                orden: mt5OrdenLabel(info.mt5OrderType),
                riesgo,
                estado,
                lotaje: Number(info.mt5Volume) > 0 ? Number(info.mt5Volume) : Number(info.mt5VolumeInitial) || 0,
                notaAntes: "",
                notaDespues: "",
                linkAntes: "",
                linkDespues: "",
                imagenesAntes: [],
                imagenesDespues: []
            };
            if (estado === "Parcial") {
                const initialBal = getRealInitialBalance(account);
                const netProfit = (Number(info.mt5Profit) || 0) + (Number(info.mt5Commission) || 0) + (Number(info.mt5Swap) || 0);
                base.resultadoParcial = initialBal > 0 ? Math.round((netProfit / initialBal) * 1000) / 10 : 0;
            }
            base.mt5 = buildMt5Meta(eventPayload, account);
            return base;
        }

        function buildMt5Meta(eventPayload, account) {
            const info = mt5EventTradeInfo(eventPayload);
            const netProfit = (Number(info.mt5Profit) || 0) + (Number(info.mt5Commission) || 0) + (Number(info.mt5Swap) || 0);
            const initial = getRealInitialBalance(account);
            const closeReasonLabel = String(info.mt5CloseState || "").trim() || "Cierre manual";
            return {
                auto: true,
                login: String(eventPayload.account && eventPayload.account.login || ""),
                server: String(eventPayload.account && eventPayload.account.server || ""),
                symbol: info.mt5Symbol || info.symbol || "",
                positionId: parseInt(info.mt5PositionId, 10) || 0,
                orderTicket: parseInt(info.mt5OrderTicket, 10) || 0,
                magic: parseInt(info.mt5Magic, 10) || 0,
                comment: String(info.mt5Comment || ""),
                openedAt: info.mt5OpenedAt || "",
                cierreAt: info.mt5ClosedAt || "",
                status: eventPayload.type === "position_closed" ? "closed" : info.mt5Status || "open",
                entryPrice: Number(info.mt5PriceOpen) || 0,
                slPrice: Number(info.mt5Sl) || 0,
                tpPrice: Number(info.mt5Tp) || 0,
                closePrice: Number(info.mt5ClosePrice) || 0,
                volume: Number(info.mt5Volume) > 0 ? Number(info.mt5Volume) : Number(info.mt5VolumeInitial) || 0,
                netProfit: Math.round(netProfit * 100) / 100,
                grossProfit: Number(info.mt5Profit) || 0,
                commission: Number(info.mt5Commission) || 0,
                swap: Number(info.mt5Swap) || 0,
                closeReason: eventPayload.type === "position_closed" ? closeReasonLabel : "",
                riskMoney: Number(info.riskMoney) || 0,
                resultPct: calculateMt5ResultPct(eventPayload, account)
            };
        }

        function calculateMt5ResultPct(eventPayload, account) {
            if (eventPayload.type !== "position_closed") return null;
            const info = mt5EventTradeInfo(eventPayload);
            const netProfit = (Number(info.mt5Profit) || 0) + (Number(info.mt5Commission) || 0) + (Number(info.mt5Swap) || 0);
            const initial = getRealInitialBalance(account);
            if (!(initial > 0)) return 0;
            return Math.round((netProfit / initial) * 10000) / 100;
        }

        function syncMt5TradeFromEvent(existing, eventPayload, account) {
            const info = mt5EventTradeInfo(eventPayload);
            const initial = getRealInitialBalance(account);
            const eventType = eventPayload.type;
            const gestion = mt5EstadoForEvent(eventPayload, info, existing.estado || "Activa");
            let changed = false;
            // Estado: siempre responde al evento salvo que el trade tenga estado
            // final ya marcado y llegue un update superficial.
            if (existing.estado !== gestion) {
                existing.estado = gestion;
                changed = true;
            }
            if (eventType === "order_filled") {
                const parts = mt5IsoToParts(info.mt5OpenedAt, {}) || {};
                if (parts.fecha) { existing.fecha = parts.fecha; existing.hora = parts.hora || existing.hora; }
            }
            // Datos que el evento completa si el registro no los tenía (duplicado o
            // trade parcialmente construido): nunca pisan datos reales actuales.
            [
                ["pipsSL", Number(info.pipsSl) || 0],
                ["pipsTP", Number(info.pipsTp) || 0],
                ["rr", Number(info.rr) || 0],
                ["lotaje", Number(info.mt5Volume) > 0 ? Number(info.mt5Volume) : Number(info.mt5VolumeInitial) || 0]
            ].forEach(([field, value]) => {
                if (!(value > 0)) return;
                const current = Number(existing[field]);
                if (!Number.isFinite(current) || current === 0) {
                    existing[field] = value;
                    changed = true;
                }
            });
            const riskMoney = Number(info.riskMoney) || 0;
            const riesgoActual = Number(existing.riesgo);
            if (riskMoney > 0 && initial > 0 && (!Number.isFinite(riesgoActual) || riesgoActual === 0)) {
                existing.riesgo = Math.round((riskMoney / initial) * 1000) / 10;
                changed = true;
            }
            if (eventType === "position_partial") {
                const netProfit = (Number(info.mt5Profit) || 0) + (Number(info.mt5Commission) || 0) + (Number(info.mt5Swap) || 0);
                const partialPct = initial > 0 ? Math.round((netProfit / initial) * 1000) / 10 : 0;
                if (existing.resultadoParcial !== partialPct) {
                    existing.resultadoParcial = partialPct;
                    changed = true;
                }
            }
            if (eventType === "position_closed" && "resultadoParcial" in existing) {
                delete existing.resultadoParcial;
                changed = true;
            }
            // El espejo MT5 se refresca con cada evento y conserva nota/links/capturas.
            existing.mt5 = buildMt5Meta(eventPayload, account);
            return true;
        }

        function mt5NewTradeId() {
            mt5TradeIdCounter = (mt5TradeIdCounter + 1) % 1000;
            return Date.now() * 1000 + mt5TradeIdCounter;
        }

        function applyMt5Event(eventPayload, account) {
            const info = mt5EventTradeInfo(eventPayload);
            if (!info || !Object.keys(info).length) return "skipped";
            const existing = findMt5Trade(eventPayload);
            if (existing) {
                const changed = syncMt5TradeFromEvent(existing, eventPayload, account);
                return changed ? "updated" : "skipped";
            }
            if (["order_placed", "position_opened", "position_partial", "position_closed", "order_cancelled"].includes(eventPayload.type)) {
                const built = buildMt5Trade(eventPayload, account);
                const trade = {
                    ...built,
                    id: mt5NewTradeId(),
                    accountId: account.id,
                    sessionId: null
                };
                trades.push(trade);
                return "created";
            }
            // position_updated sobre una fila que no llegó a crearse: no tiene
            // sentido crear una operación a mitad, el user la vería vacía.
            return "skipped";
        }

        function mt5ProcessInbox() {
            if (!mt5Runtime) return 0;
            if (currentMode !== "real" || !mt5Runtime.inbox.length) {
                updateMt5HeaderBadge();
                return 0;
            }
            const stillPending = [];
            const createdIds = [];
            let changedCount = 0;
            for (const item of mt5Runtime.inbox) {
                const eventPayload = item.event || item;
                if (isMt5EventTombstoned(eventPayload)) continue;
                const account = findMt5Account(eventPayload);
                if (!account) {
                    markMt5UnmappedLogin(eventPayload);
                    stillPending.push(item);
                    continue;
                }
                try {
                    const action = applyMt5Event(eventPayload, account);
                    if (action === "created") {
                        changedCount += 1;
                        const info = mt5EventTradeInfo(eventPayload);
                        const created = trades.find(trade => {
                            const meta = trade.mt5;
                            if (!meta) return false;
                            if (String(meta.login) !== String(eventPayload.account && eventPayload.account.login || "")) return false;
                            return parseInt(meta.positionId, 10) === parseInt(info.mt5PositionId, 10) || parseInt(meta.orderTicket, 10) === parseInt(info.mt5OrderTicket, 10);
                        });
                        if (created && !createdIds.includes(Number(created.id))) createdIds.push(Number(created.id));
                    } else if (action === "updated") {
                        changedCount += 1;
                    }
                } catch (error) {
                    console.error("MT5 apply error", error);
                }
            }
            if (changedCount > 0) {
                mt5Runtime.newTradeIds = createdIds.length
                    ? [...mt5Runtime.newTradeIds, ...createdIds].slice(-20)
                    : mt5Runtime.newTradeIds;
            }
            mt5Runtime.inbox = stillPending;
            mt5Runtime.unmappedLogins = Array.from(new Set(
                stillPending
                    .map(item => String((item.event || {}).account && ((item.event || {}).account).login || ""))
                    .filter(Boolean)
            ));
            mt5Runtime.processedCount += changedCount;
            return changedCount;
        }

        // Flujo: apply (sync) → persistir runtime y trades → render → toast.
        async function mt5ProcessInboxPersisted() {
            const changedCount = mt5ProcessInbox();
            await saveMt5Runtime();
            if (changedCount > 0) {
                await saveToStorage();
                showToast(changedCount === 1
                    ? "MT5: 1 operación sincronizada"
                    : `MT5: ${changedCount} operaciones sincronizadas`);
            }
            updateMt5HeaderBadge();
            return changedCount;
        }

        /* --------- UI: chip del header y modal de configuración --------- */

        function updateMt5HeaderBadge() {
            const chip = document.getElementById("btn-mt5-sync");
            const label = document.getElementById("mt5StatusText");
            if (!chip || !label || !mt5Runtime || !mt5Config) return;
            const pending = mt5Runtime.inbox.length;
            const unmapped = mt5Runtime.unmappedLogins.length;
            let text = "MT5";
            let chipClass = "flex items-center gap-1.5 text-xs font-bold rounded-md px-3 py-1.5 border shadow-sm transition-all ";
            if (!mt5Config.enabled) {
                chipClass += "bg-gray-900/60 text-gray-400 border-main hover:bg-gray-800";
            } else if (mt5Runtime.connected === false) {
                text = "MT5!";
                chipClass += "bg-red-950/60 text-red-300 border-red-800 hover:bg-red-900/60";
            } else if (unmapped > 0) {
                text = `MT5 · ${unmapped} sin vincular`;
                chipClass += "bg-amber-950/60 text-amber-300 border-amber-800 hover:bg-amber-900/50";
            } else if (pending > 0) {
                text = `MT5 · ${pending}`;
                chipClass += "bg-blue-950/40 text-blue-300 border-blue-800 hover:bg-blue-900/50";
            } else {
                chipClass += "bg-green-950/50 text-green-300 border-green-800 hover:bg-green-900/40";
            }
            const hints = [];
            if (mt5Runtime.lastAccount) hints.push(`Cuenta MT5: ${mt5Runtime.lastAccount.login} (${mt5Runtime.lastAccount.server})`);
            if (mt5Runtime.lastSyncAt) hints.push(`Últ. sync: ${new Date(mt5Runtime.lastSyncAt).toLocaleString("es-AR")}`);
            if (mt5Runtime.lastError) hints.push(mt5Runtime.lastError);
            label.textContent = text;
            chip.className = chipClass;
            chip.title = hints.length ? hints.join("\n") : "Puente MT5 (solo lectura)";
        }

        function openMt5Modal() {
            if (!mt5Runtime) { showToast("El puente MT5 todavía se está inicializando…", true); return; }
            renderMt5ModalBody();
            document.getElementById("mt5Modal").classList.remove("hidden");
        }

        function closeMt5Modal() {
            document.getElementById("mt5Modal").classList.add("hidden");
        }

        function renderMt5ModalBody() {
            const container = document.getElementById("mt5ModalBody");
            if (!container) return;
            const status = [];
            let statusClass = "text-gray-400";
            if (!mt5Config.enabled) {
                status.push("Puente apagado. La Bitácora sigue funcionando normal.");
            } else if (mt5Runtime.connected === true) {
                statusClass = "text-green-400";
                status.push(mt5Runtime.lastAccount
                    ? `Conectado a MT5: cuenta ${mt5Runtime.lastAccount.login} — ${mt5Runtime.lastAccount.server || "servidor n/d"} (${mt5Runtime.lastAccount.currency || "?"})`
                    : "Conectado al puente MT5.");
            } else if (mt5Runtime.connected === false) {
                statusClass = "text-red-400";
                status.push(`Sin conexión: ${mt5Runtime.lastError || "no responde"}`);
            } else {
                status.push("Estado sin verificar todavía.");
            }
            const accountRows = realAccounts.filter(account => getAccountStage(account) !== "backtest").map(account => `
                    <div class="flex items-center justify-between gap-2 rounded border border-main bg-[#161b22] px-2 py-1.5">
                        <span class="text-xs text-gray-300 truncate">${escapeGalleryHtml(account.name)}</span>
                        <input type="text" inputmode="numeric" data-mt5-login="${account.id}" value="${escapeGalleryHtml(String(account.mt5Login || ""))}" placeholder="Login MT5" class="w-32 bg-gray-900 border border-main rounded p-1.5 text-xs text-white focus:border-blue-500 focus:outline-none">
                    </div>`).join("");
            const eventRows = buildMt5EventLogHtml();
            container.innerHTML = `
                <div class="rounded-lg border border-main bg-gray-900/60 p-3">
                    <p class="text-xs font-semibold ${statusClass}">${escapeGalleryHtml(status.join(" "))}</p>
                    ${mt5Runtime.lastError && !mt5Runtime.lastError.includes("MT5") ? `<p class="mt-1 text-[10px] text-red-400">${escapeGalleryHtml(mt5Runtime.lastError)}</p>` : ""}
                    <p class="mt-1 text-[10px] text-gray-500">Últimos eventos procesados: ${mt5Runtime.processedCount} · Bandeja pendiente: ${mt5Runtime.inbox.length}</p>
                </div>
                <label class="flex items-center gap-2 text-xs font-semibold text-gray-300">
                    <input type="checkbox" id="mt5EnabledInput" ${mt5Config.enabled ? "checked" : ""} class="h-4 w-4 accent-green-500">
                    <span><i class="fa-solid fa-plug-circle-bolt mr-1 text-green-400"></i>Activar puente MT5 (solo lectura)</span>
                </label>
                <div class="grid grid-cols-1 gap-2">
                    <div>
                        <label for="mt5EndpointInput" class="block text-[10px] font-semibold text-gray-400 mb-1">Endpoint del puente</label>
                        <input type="url" id="mt5EndpointInput" value="${escapeGalleryHtml(mt5Config.endpoint)}" class="w-full bg-gray-900 border border-main rounded p-2 text-xs text-white focus:border-blue-500 focus:outline-none" placeholder="http://127.0.0.1:8765">
                    </div>
                    <div>
                        <label for="mt5TokenInput" class="block text-[10px] font-semibold text-gray-400 mb-1">Token (vacío si no configuraste uno)</label>
                        <input type="text" id="mt5TokenInput" value="${escapeGalleryHtml(mt5Config.token)}" class="w-full bg-gray-900 border border-main rounded p-2 text-xs text-white focus:border-blue-500 focus:outline-none" placeholder="clave del config.json del puente">
                    </div>
                    <div>
                        <label for="mt5SymbolMapInput" class="block text-[10px] font-semibold text-gray-400 mb-1">Símbolo MT5 → Par (una línea por mapeo: US100m=US100)</label>
                        <textarea id="mt5SymbolMapInput" rows="3" class="w-full bg-gray-900 border border-main rounded p-2 text-xs text-white focus:border-blue-500 focus:outline-none" placeholder="XAUUSDm=XAUUSD">${escapeGalleryHtml(Object.entries(mt5Config.symbolMap || {}).map(([symbol, pair]) => `${symbol}=${pair}`).join("\n"))}</textarea>
                    </div>
                </div>
                <div class="flex flex-wrap gap-2">
                    <button type="button" onclick="saveMt5ConfigForm()" class="flex-1 bg-green-600 hover:bg-green-700 text-white text-xs font-bold py-2 px-3 rounded-lg transition"><i class="fa-solid fa-floppy-disk mr-1"></i>Guardar configuración</button>
                    <button type="button" onclick="testMt5Connection()" class="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold py-2 px-3 rounded-lg transition"><i class="fa-solid fa-satellite-dish mr-1"></i>Probar conexión</button>
                    <button type="button" onclick="requestMt5Poll(true)" class="bg-gray-800 hover:bg-gray-700 text-gray-300 text-xs font-bold py-2 px-3 rounded-lg transition"><i class="fa-solid fa-rotate mr-1"></i>Sincronizar ahora</button>
                </div>
                <div class="rounded-lg border border-main bg-gray-900/60 p-3">
                    <h4 class="text-xs font-bold text-gray-200 mb-2"><i class="fa-solid fa-link mr-1 text-blue-400"></i>Vincular cuentas Reales con MT5</h4>
                    <p class="text-[10px] text-gray-500 mb-2">El login de MT5 (número de cuenta). Los eventos esperan en la bandeja hasta que esté vinculado.</p>
                    <div class="space-y-1.5">${accountRows || '<p class="text-[10px] text-gray-500">No hay cuentas reales cargadas.</p>'}</div>
                    <button type="button" onclick="saveMt5LoginsPanel()" class="mt-2 w-full bg-blue-600 hover:bg-blue-700 text-white text-[11px] font-bold py-1.5 px-3 rounded-lg transition">Guardar logins MT5</button>
                </div>
                ${unmappedBlockHtml()}
                <div>
                    <h4 class="text-xs font-bold text-gray-200 mb-1"><i class="fa-solid fa-list-check mr-1 text-blue-400"></i>Nuevas operaciones para revisar</h4>
                    <div class="flex flex-wrap gap-1.5">
                        ${(mt5Runtime.newTradeIds.length
                            ? mt5Runtime.newTradeIds.map(tradeId => `<button type="button" onclick="openTradeModal(${Number(tradeId)})" class="bg-blue-950/60 hover:bg-blue-900/60 text-blue-200 text-[11px] font-semibold px-2 py-1 rounded border border-blue-800 transition"><i class="fa-solid fa-eye mr-1"></i>Revisar operación</button>`).join("")
                            : '<p class="text-[10px] text-gray-500">Sin novedades pendientes de revisión.</p>')}
                    </div>
                </div>
                ${eventRows}
                <div class="flex flex-wrap gap-2 pt-1">
                    <button type="button" onclick="importMt5EventsFromButton()" class="bg-gray-800 hover:bg-gray-700 text-gray-300 text-[11px] font-semibold py-1.5 px-3 rounded-lg transition"><i class="fa-solid fa-file-import mr-1"></i>Importar eventos desde archivo</button>
                    <button type="button" onclick="clearMt5Inbox()" class="bg-red-950/60 hover:bg-red-900/60 text-red-300 text-[11px] font-semibold py-1.5 px-3 rounded-lg border border-red-900/60 transition"><i class="fa-solid fa-trash-can mr-1"></i>Vaciar bandeja</button>
                </div>
            `;
        }

        function unmappedBlockHtml() {
            const unmapped = mt5Runtime.unmappedLogins || [];
            if (!unmapped.length) return "";
            return `
                <div class="rounded-lg border border-amber-900/60 bg-amber-950/20 p-3">
                    <h4 class="text-xs font-bold text-amber-300 mb-1.5"><i class="fa-solid fa-id-card-clip mr-1"></i>Cuentas MT5 sin vincular</h4>
                    <p class="text-[10px] text-gray-400">Estos logins llegaron con eventos y no coinciden con ninguna cuenta. Cargales el Login MT5 arriba.</p>
                    <div class="flex flex-wrap gap-1.5 mt-1.5">${unmapped.map(login => `<span class="bg-amber-900/40 text-amber-200 text-[10px] font-mono px-2 py-0.5 rounded border border-amber-800">${escapeGalleryHtml(String(login))}</span>`).join("")}</div>
                </div>`;
        }

        function buildMt5EventLogHtml() {
            // Los últimos 8 eventos de la bandeja sin procesar + info de los procesados.
            const pending = mt5Runtime.inbox.slice(-8).reverse();
            if (!pending.length) return "";
            const rows = pending.map(item => {
                const eventPayload = item.event || item;
                const info = mt5EventTradeInfo(eventPayload);
                const at = mt5IsoToParts(info.mt5OpenedAt || (item.receivedAt || ""), {}) || { fecha: "", hora: "" };
                const account = findMt5Account(eventPayload);
                return `<li class="text-[10px] text-gray-400 truncate">${eventPayload.type || "?"} · ${escapeGalleryHtml(String(info.symbol || ""))} · ${escapeGalleryHtml(String(info.mt5OrderType || ""))} · ${escapeGalleryHtml(at.fecha)} ${escapeGalleryHtml(at.hora)} · ${account ? escapeGalleryHtml(account.name) : `<span class="text-amber-300">cuenta ${escapeGalleryHtml(String(eventPayload.account && eventPayload.account.login || "?"))} sin vincular</span>`}</li>`;
            }).join("");
            return `
                <div>
                    <h4 class="text-xs font-bold text-gray-200 mb-1"><i class="fa-solid fa-inbox mr-1 text-blue-400"></i>Bandeja (eventos sin procesar)</h4>
                    <ul class="space-y-1">${rows}</ul>
                </div>`;
        }

        function saveMt5ConfigForm() {
            const enabled = document.getElementById("mt5EnabledInput").checked;
            const endpoint = (document.getElementById("mt5EndpointInput").value || "").trim().replace(/\/+$/, "");
            const token = (document.getElementById("mt5TokenInput").value || "").trim();
            const mapRaw = (document.getElementById("mt5SymbolMapInput").value || "");
            const nextMap = {};
            mapRaw.split(/\r?\n/).forEach(line => {
                const [mt5, par] = line.split("=");
                if (mt5 && par && par.trim()) nextMap[mt5.trim().toUpperCase()] = par.trim().toUpperCase();
            });
            mt5Config.enabled = enabled;
            mt5Config.endpoint = endpoint || "http://127.0.0.1:8765";
            mt5Config.token = token;
            mt5Config.symbolMap = nextMap;
            if (enabled) mt5Runtime.connected = null;
            saveMt5Config().then(() => {
                showToast("Configuración del puente guardada");
                renderMt5ModalBody();
                updateMt5HeaderBadge();
                requestMt5Poll(true);
            });
        }

        function saveMt5LoginsPanel() {
            const inputs = document.querySelectorAll("[data-mt5-login]");
            let changed = 0;
            inputs.forEach(input => {
                const accountId = input.getAttribute("data-mt5-login");
                const account = realAccounts.find(acc => String(acc.id) === String(accountId));
                const value = (input.value || "").trim();
                if (!account) return;
                const previous = String(account.mt5Login || "");
                if (previous === value) return;
                account.mt5Login = value;
                changed += 1;
            });
            if (changed === 0) { showToast("Sin cambios en los logins MT5"); return; }
            saveToStorage().then(() => {
                showToast(`Logins MT5 guardados (${changed})`);
                requestMt5Poll(true);
            });
        }

        async function testMt5Connection() {
            showToast("Probando conexión con el puente MT5…");
            try {
                const health = await mt5Fetch("/health");
                if (!health) { showToast("fetch no disponible en este entorno", true); return; }
                mt5Runtime.connected = Boolean(health.connected);
                mt5Runtime.lastAccount = health.account || mt5Runtime.lastAccount;
                mt5Runtime.lastError = health.connected ? "" : (health.lastError || "");
                mt5Runtime.lastSyncAt = new Date().toISOString();
                await saveMt5Runtime();
                updateMt5HeaderBadge();
                renderMt5ModalBody();
                showToast(health.connected
                    ? `Conectado al puente. Terminal MT5: cuenta ${health.account ? health.account.login : "?"}`
                    : (health.lastError ? `Puente responde pero MT5 no: ${health.lastError}` : "Conectado al puente (sin MT5 abierto/logueado)"));
            } catch (error) {
                mt5Runtime.connected = false;
                mt5Runtime.lastError = mt5DescribeFetchError(error);
                await saveMt5Runtime();
                updateMt5HeaderBadge();
                renderMt5ModalBody();
                showToast(`No se pudo conectar: ${mt5Runtime.lastError}`, true);
            }
        }

        function importMt5EventsFromButton() {
            const input = document.getElementById("mt5ImportInput");
            if (input) { input.value = ""; input.click(); }
        }

        async function importMt5Events(event) {
            const file = event && event.target && event.target.files && event.target.files[0];
            if (!file) return;
            try {
                const raw = await file.text();
                let parsed = JSON.parse(raw);
                if (!Array.isArray(parsed) && Array.isArray(parsed.events)) parsed = parsed.events;
                if (!Array.isArray(parsed)) throw new Error("El archivo no contiene una lista de eventos");
                const valid = parsed.filter(item => item && typeof item === "object" && item.account && item.trade).map(event => ({ receivedAt: new Date().toISOString(), event }));
                if (!valid.length) throw new Error("Sin eventos válidos en el archivo");
                mt5Runtime.inbox = mt5Runtime.inbox.concat(valid);
                await saveMt5Runtime();
                await mt5ProcessInboxPersisted();
                showToast(`MT5: importados ${valid.length} eventos`);
            } catch (error) {
                showToast(`Archivo inválido: ${(error && error.message) || error}`, true);
            }
        }

        function clearMt5Inbox() {
            if (!mt5Runtime.inbox.length) { showToast("La bandeja ya está vacía"); return; }
            const count = mt5Runtime.inbox.length;
            mt5Runtime.inbox = [];
            saveMt5Runtime().then(() => {
                updateMt5HeaderBadge();
                renderMt5ModalBody();
                showToast(`Bandeja vaciada (${count} eventos descartados)`);
            });
        }

        function updateMt5TradeHint(meta) {
            const container = document.getElementById("mt5TradeHint");
            if (!container) return;
            if (!meta || !meta.auto) {
                container.classList.add("hidden");
                container.innerHTML = "";
                return;
            }
            const estado = String(meta.status || "open").toUpperCase();
            const price = Number(meta.entryPrice) || 0;
            const sl = Number(meta.slPrice) || 0;
            const tp = Number(meta.tpPrice) || 0;
            const net = Number(meta.netProfit);
            container.classList.remove("hidden");
            container.innerHTML = `
                <p class="font-semibold"><i class="fa-solid fa-robot mr-1 text-blue-400"></i>Sincronizada con MT5 (${escapeGalleryHtml(estado)})</p>
                <p class="text-blue-300/80">Entrada ${price || "—"}${sl ? ` · SL ${sl}` : ""}${tp ? ` · TP ${tp}` : ""}${Number(meta.volume) ? ` · ${(Number(meta.volume))} lot` : ""}${Number.isFinite(net) && meta.closeReason ? ` · P/L neto: ${net}` : ""}${meta.closeReason ? ` · ${escapeGalleryHtml(String(meta.closeReason))}` : ""}</p>
                <p class="text-[10px] text-blue-200/70">Al guardar, la Bitácora conserva los datos reales de MT5 (lote, pips, riesgo, RR y fecha/hora). Tu análisis y tus capturas no se tocan.</p>`;
        }

// ==========================================================================
        // Tour Interactivo de Primeros Pasos con Spotlight
        // ==========================================================================
        let currentTourStep = 0;
        let isTourActive = false;
        let tourSavedAccountId = null;
        let tourResizeHandler = null;
        let tourKeyHandler = null;

        const APP_TOUR_STEPS = [
            {
                title: "Tus Cuentas y Metas de Fondeo",
                titleKey: "tour.step1_title",
                icon: "fa-solid fa-wallet",
                desc: "Aquí administras tus cuentas reales o evaluaciones de fondeo. Puedes configurar reglas de consistencia, límites de pérdida diaria y metas automáticas de fase 1 y 2 con avance en un solo clic.",
                descKey: "tour.step1_desc",
                selector: "#tab-btn-sessions",
                fallbackSelector: "#sessions-grid",
                action: () => {
                    switchTab('sessions');
                }
            },
            {
                title: "Registro Inteligente de Operaciones",
                titleKey: "tour.step2_title",
                icon: "fa-solid fa-circle-plus",
                desc: "Al hacer clic aquí puedes registrar tus trades. La Bitácora calcula automáticamente el lotaje exacto según tu porcentaje de riesgo y te permite adjuntar capturas de pantalla antes y después del trade.",
                descKey: "tour.step2_desc",
                selector: "#btn-new-trade",
                fallbackSelector: "#tab-btn-sessions",
                action: () => {
                    if (!activeRealAccountId && Array.isArray(realAccounts) && realAccounts.length > 0) {
                        enterGroup(realAccounts[0].id);
                    }
                    const btn = document.getElementById('btn-new-trade');
                    if (btn) btn.style.display = 'flex';
                }
            },
            {
                title: "Estadísticas y Curva de Capital",
                titleKey: "tour.step3_title",
                icon: "fa-solid fa-gauge-high",
                desc: "Analiza tu rendimiento con métricas clave en vivo: Win Rate, Profit Factor, Ratio Riesgo/Beneficio real y el gráfico interactivo de curva de balance y equidad.",
                descKey: "tour.step3_desc",
                selector: "#tab-btn-dashboard",
                fallbackSelector: "#tab-btn-dashboard",
                action: () => {
                    if (!activeRealAccountId && Array.isArray(realAccounts) && realAccounts.length > 0) {
                        enterGroup(realAccounts[0].id);
                    }
                    switchTab('dashboard');
                }
            },
            {
                title: "Calendario y Consistencia Operativa",
                titleKey: "tour.step4_title",
                icon: "fa-solid fa-calendar-days",
                desc: "Visualiza tus resultados día por día en un mapa de calor financiero. Identifica tus mejores jornadas y mantén el control de tu consistencia operativa mes a mes.",
                descKey: "tour.step4_desc",
                selector: "#tab-btn-monthly",
                fallbackSelector: "#tab-btn-monthly",
                action: () => {
                    if (!activeRealAccountId && Array.isArray(realAccounts) && realAccounts.length > 0) {
                        enterGroup(realAccounts[0].id);
                    }
                    switchTab('monthly');
                }
            }
        ];

        function startAppTour() {
            if (typeof isSubscriptionExpired === 'function' && isSubscriptionExpired()) return;
            const checkoutModal = document.getElementById('checkoutModal');
            if (checkoutModal && !checkoutModal.classList.contains('hidden')) return;
            const overlay = document.getElementById('tourOverlay');
            if (!overlay) return;

            tourSavedAccountId = activeRealAccountId;
            isTourActive = true;
            currentTourStep = 0;

            overlay.classList.remove('hidden');
            overlay.classList.add('tour-active');

            if (!tourResizeHandler) {
                tourResizeHandler = () => {
                    if (isTourActive) updateTourSpotlight();
                };
                window.addEventListener('resize', tourResizeHandler);
                window.addEventListener('scroll', tourResizeHandler, true);
            }

            if (!tourKeyHandler) {
                tourKeyHandler = (e) => {
                    if (!isTourActive) return;
                    if (e.key === 'ArrowRight' || e.key === 'Enter') {
                        e.preventDefault();
                        nextTourStep();
                    } else if (e.key === 'ArrowLeft') {
                        e.preventDefault();
                        prevTourStep();
                    } else if (e.key === 'Escape') {
                        e.preventDefault();
                        closeAppTour();
                    }
                };
                window.addEventListener('keydown', tourKeyHandler);
            }

            const dontShowChk = document.getElementById('tourDontShowAgainCheck');
            if (dontShowChk) {
                dontShowChk.checked = localStorage.getItem(resolveUserStorageKey('journal_tour_never_show')) === 'true';
            }
            renderTourStep(0);
        }

        function renderTourStep(index) {
            if (!isTourActive) return;
            if (index < 0) index = 0;
            if (index >= APP_TOUR_STEPS.length) {
                closeAppTour();
                return;
            }

            currentTourStep = index;
            const step = APP_TOUR_STEPS[index];

            if (typeof step.action === 'function') {
                try { step.action(); } catch (e) { console.warn(e); }
            }

            // Actualizar textos con soporte bilingüe (ES / EN)
            const badge = document.getElementById('tourStepBadge');
            const icon = document.getElementById('tourStepIcon');
            const title = document.getElementById('tourStepTitleText');
            const desc = document.getElementById('tourStepDesc');
            const prevBtn = document.getElementById('tourPrevBtn');
            const nextBtnText = document.getElementById('tourNextBtnText');
            const nextBtnIcon = document.getElementById('tourNextBtnIcon');
            const dotsContainer = document.getElementById('tourStepDots');

            const isEn = window.i18n && window.i18n.getLanguage() === 'en';
            if (badge) {
                badge.textContent = isEn ? `Step ${index + 1} of ${APP_TOUR_STEPS.length}` : `Paso ${index + 1} de ${APP_TOUR_STEPS.length}`;
            }
            if (icon) icon.className = `${step.icon} text-emerald-400`;
            if (title) title.textContent = (step.titleKey && window.t) ? window.t(step.titleKey) : step.title;
            if (desc) desc.textContent = (step.descKey && window.t) ? window.t(step.descKey) : step.desc;

            if (prevBtn) {
                prevBtn.disabled = index === 0;
                prevBtn.innerHTML = `<i class="fa-solid fa-arrow-left text-[10px]"></i> ${isEn ? "Back" : "Anterior"}`;
            }

            if (nextBtnText && nextBtnIcon) {
                if (index === APP_TOUR_STEPS.length - 1) {
                    nextBtnText.textContent = isEn ? "Get Started!" : "¡Comenzar!";
                    nextBtnIcon.className = "fa-solid fa-rocket text-[10px]";
                } else {
                    nextBtnText.textContent = isEn ? "Next" : "Siguiente";
                    nextBtnIcon.className = "fa-solid fa-arrow-right text-[10px]";
                }
            }

            // Renderizar indicadores (dots)
            if (dotsContainer) {
                dotsContainer.innerHTML = APP_TOUR_STEPS.map((_, i) =>
                    `<div class="tour-dot ${i === index ? 'active' : ''}"></div>`
                ).join('');
            }

            setTimeout(() => {
                updateTourSpotlight();
            }, 60);
        }

        function updateTourSpotlight() {
            if (!isTourActive) return;
            const step = APP_TOUR_STEPS[currentTourStep];
            if (!step) return;

            let targetEl = document.querySelector(step.selector);
            if (!targetEl && step.fallbackSelector) {
                targetEl = document.querySelector(step.fallbackSelector);
            }

            const holeRect = document.getElementById('tourHoleRect');
            const ring = document.getElementById('tourHighlightRing');
            const tooltip = document.getElementById('tourTooltip');

            if (!holeRect || !ring || !tooltip) return;

            if (targetEl && targetEl.offsetParent !== null) {
                try {
                    targetEl.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'center' });
                } catch (e) { }

                const rect = targetEl.getBoundingClientRect();
                const pad = 6;
                const x = Math.max(0, rect.left - pad);
                const y = Math.max(0, rect.top - pad);
                const w = Math.min(window.innerWidth, rect.width + pad * 2);
                const h = Math.min(window.innerHeight, rect.height + pad * 2);

                holeRect.setAttribute('x', String(x));
                holeRect.setAttribute('y', String(y));
                holeRect.setAttribute('width', String(w));
                holeRect.setAttribute('height', String(h));
                holeRect.setAttribute('rx', '12');

                ring.style.display = 'block';
                ring.style.left = `${x}px`;
                ring.style.top = `${y}px`;
                ring.style.width = `${w}px`;
                ring.style.height = `${h}px`;

                const tooltipWidth = tooltip.offsetWidth || 360;
                const tooltipHeight = tooltip.offsetHeight || 190;
                const spaceBelow = window.innerHeight - (y + h);

                let tooltipTop;
                if (spaceBelow >= tooltipHeight + 20 || y < tooltipHeight + 20) {
                    tooltipTop = y + h + 14;
                } else {
                    tooltipTop = Math.max(14, y - tooltipHeight - 14);
                }

                let tooltipLeft = x + (w / 2) - (tooltipWidth / 2);
                tooltipLeft = Math.max(12, Math.min(window.innerWidth - tooltipWidth - 12, tooltipLeft));

                tooltip.style.top = `${tooltipTop}px`;
                tooltip.style.left = `${tooltipLeft}px`;
            } else {
                const cx = window.innerWidth / 2;
                const cy = window.innerHeight / 2;
                holeRect.setAttribute('x', String(cx - 50));
                holeRect.setAttribute('y', String(cy - 50));
                holeRect.setAttribute('width', '100');
                holeRect.setAttribute('height', '100');
                holeRect.setAttribute('rx', '50');

                ring.style.display = 'none';

                tooltip.style.top = `${Math.max(20, cy - 100)}px`;
                tooltip.style.left = `${Math.max(12, cx - (tooltip.offsetWidth || 360) / 2)}px`;
            }
        }

        function nextTourStep() {
            if (currentTourStep < APP_TOUR_STEPS.length - 1) {
                renderTourStep(currentTourStep + 1);
            } else {
                closeAppTour();
            }
        }

        function prevTourStep() {
            if (currentTourStep > 0) {
                renderTourStep(currentTourStep - 1);
            }
        }

        function toggleTourDontShowAgain(isChecked) {
            try {
                if (isChecked) {
                    localStorage.setItem(resolveUserStorageKey('journal_tour_completed'), 'true');
                    localStorage.setItem(resolveUserStorageKey('journal_tour_never_show'), 'true');
                } else {
                    localStorage.removeItem(resolveUserStorageKey('journal_tour_never_show'));
                }
            } catch (e) { }
        }

        function toggleLifecycleDontShow(isChecked) {
            try {
                if (isChecked) {
                    localStorage.setItem(resolveUserStorageKey('journal_lifecycle_never_show'), 'true');
                } else {
                    localStorage.removeItem(resolveUserStorageKey('journal_lifecycle_never_show'));
                }
            } catch (e) { }
        }

        function closeAppTour(isFromDismiss = false) {
            isTourActive = false;
            const overlay = document.getElementById('tourOverlay');
            if (overlay) {
                overlay.classList.remove('tour-active');
                overlay.classList.add('hidden');
            }

            try {
                localStorage.setItem(resolveUserStorageKey('journal_tour_completed'), 'true');
                const chk = document.getElementById('tourDontShowAgainCheck');
                if ((chk && chk.checked) || isFromDismiss) {
                    localStorage.setItem(resolveUserStorageKey('journal_tour_never_show'), 'true');
                }
            } catch (e) { }

            if (!tourSavedAccountId) {
                activeRealAccountId = null;
                renderGroups();
                switchTab('sessions');
            } else {
                enterGroup(tourSavedAccountId);
                switchTab('dashboard');
            }

            showToast("¡Listo! Puedes repetir la Guía cuando quieras desde la barra superior");
        }

        function initTourAutoTrigger() {
            try {
                if (typeof window !== 'undefined' && (window.__SMOKE_TEST__ || window.__smokeTestRunning)) return;
                if (localStorage.getItem(resolveUserStorageKey('journal_tour_never_show')) === 'true') return;
                const tourDone = localStorage.getItem(resolveUserStorageKey('journal_tour_completed'));
                if (!tourDone) {
                    setTimeout(() => {
                        startAppTour();
                    }, 900);
                }
            } catch (e) { }
        }


        // ==========================================================================
        // Guía de Entrada y Post-Análisis (Lifecycle Guide)
        // ==========================================================================
        let currentLifecycleStep = 1;

        function toggleGuideMenu() {
            const menu = document.getElementById('guideMenu');
            if (!menu) return;
            menu.classList.toggle('hidden');
        }

        window.addEventListener('click', (e) => {
            const container = document.getElementById('guideDropdownContainer');
            const menu = document.getElementById('guideMenu');
            if (container && menu && !container.contains(e.target)) {
                menu.classList.add('hidden');
            }
        });

        function openTradeLifecycleGuide(initialStep = 1) {
            const modal = document.getElementById('tradeLifecycleModal');
            if (!modal) return;
            modal.classList.remove('hidden');
            const chk = document.getElementById('lifecycleGuideDontShow');
            if (chk) {
                chk.checked = localStorage.getItem(resolveUserStorageKey('journal_lifecycle_never_show')) === 'true';
            }
            setTradeLifecycleStep(initialStep);
        }

        function closeTradeLifecycleGuide() {
            const modal = document.getElementById('tradeLifecycleModal');
            if (modal) modal.classList.add('hidden');
        }

        function setTradeLifecycleStep(stepNumber) {
            const step = Math.max(1, Math.min(3, parseInt(stepNumber, 10) || 1));
            currentLifecycleStep = step;

            for (let i = 1; i <= 3; i++) {
                const tab = document.getElementById(`tl-tab-${i}`);
                const content = document.getElementById(`tl-content-${i}`);
                if (tab) {
                    if (i === step) {
                        tab.className = "py-2 px-3 rounded-xl text-xs font-bold transition flex items-center justify-center gap-2 bg-blue-600 text-white shadow-sm";
                        const dot = tab.querySelector('span:first-child');
                        if (dot) dot.className = "w-5 h-5 rounded-full bg-white/20 flex items-center justify-center text-[10px]";
                    } else {
                        tab.className = "py-2 px-3 rounded-xl text-xs font-semibold text-gray-400 hover:text-gray-200 hover:bg-gray-800/60 transition flex items-center justify-center gap-2";
                        const dot = tab.querySelector('span:first-child');
                        if (dot) dot.className = "w-5 h-5 rounded-full bg-gray-800 flex items-center justify-center text-[10px]";
                    }
                }
                if (content) {
                    content.classList.toggle('hidden', i !== step);
                }
            }

            const isEn = window.i18n && window.i18n.getLanguage() === 'en';
            const prevBtn = document.getElementById('tl-btn-prev');
            const nextBtn = document.getElementById('tl-btn-next');
            if (prevBtn) {
                prevBtn.disabled = step === 1;
                prevBtn.textContent = (typeof window.t === 'function') ? window.t('lifecycle.btn_prev', isEn ? "Back" : "Anterior") : (isEn ? "Back" : "Anterior");
            }
            if (nextBtn) {
                if (step === 3) {
                    nextBtn.textContent = (typeof window.t === 'function') ? window.t('lifecycle.btn_understood', isEn ? "Understood!" : "¡Entendido!") : (isEn ? "Understood!" : "¡Entendido!");
                } else {
                    nextBtn.textContent = (typeof window.t === 'function') ? window.t('lifecycle.btn_next', isEn ? "Next" : "Siguiente") : (isEn ? "Next" : "Siguiente");
                }
            }
        }

        function nextTradeLifecycleStep() {
            if (currentLifecycleStep < 3) {
                setTradeLifecycleStep(currentLifecycleStep + 1);
            } else {
                closeTradeLifecycleGuide();
            }
        }

        function prevTradeLifecycleStep() {
            if (currentLifecycleStep > 1) {
                setTradeLifecycleStep(currentLifecycleStep - 1);
            }
        }

        function startTradeFormSpotlightTour() {
            closeTradeLifecycleGuide();
            const tradeModal = document.getElementById('tradeModal');
            if (!tradeModal || tradeModal.classList.contains('hidden')) {
                openTradeModal();
            }

            const FORM_TOUR_STEPS = [
                {
                    title: "1. Par y Cálculo de Lotaje",
                    titleKey: "tour.form_step1_title",
                    icon: "fa-solid fa-sliders",
                    desc: "Selecciona el par y define los pips de Stop Loss y Take Profit. La Bitácora calcula el ratio R/R y el lotaje exacto para tu riesgo asignado.",
                    descKey: "tour.form_step1_desc",
                    selector: "#inputPar",
                    fallbackSelector: "#tradePairLabel"
                },
                {
                    title: "2. Captura y Análisis (ANTES)",
                    titleKey: "tour.form_step2_title",
                    icon: "fa-solid fa-camera",
                    desc: "En este bloque documentas tu hipótesis técnica al entrar. Presiona Ctrl+V en la pantalla para pegar la captura del gráfico al instante.",
                    descKey: "tour.form_step2_desc",
                    selector: "#inputNotaAntes",
                    fallbackSelector: "#tradeModal"
                },
                {
                    title: "3. Estado Inicial y Cierre",
                    titleKey: "tour.form_step3_title",
                    icon: "fa-solid fa-list-check",
                    desc: "Al crear la orden déjalo en 'Pendiente' o 'Activa'. Cuando la operación termine, cámbialo aquí a 'Full TP', 'SL', 'BE' o 'Parcial'.",
                    descKey: "tour.form_step3_desc",
                    selector: "#inputEstado",
                    fallbackSelector: "#inputEstado"
                },
                {
                    title: "4. Captura y Análisis (DESPUÉS)",
                    titleKey: "tour.form_step4_title",
                    icon: "fa-solid fa-flag-checkered",
                    desc: "Al cerrar el trade, pulsa 'Editar' en la tabla de operaciones y completa aquí tus aprendizajes y la captura final del desarrollo.",
                    descKey: "tour.form_step4_desc",
                    selector: "#inputNotaDespues",
                    fallbackSelector: "#tradeModal"
                }
            ];

            const overlay = document.getElementById('tourOverlay');
            if (!overlay) return;

            let stepIdx = 0;
            overlay.classList.remove('hidden');
            overlay.classList.add('tour-active');

            function showFormStep(idx) {
                stepIdx = idx;
                const step = FORM_TOUR_STEPS[idx];
                const badge = document.getElementById('tourStepBadge');
                const icon = document.getElementById('tourStepIcon');
                const title = document.getElementById('tourStepTitleText');
                const desc = document.getElementById('tourStepDesc');
                const prevBtn = document.getElementById('tourPrevBtn');
                const nextBtnText = document.getElementById('tourNextBtnText');
                const nextBtnIcon = document.getElementById('tourNextBtnIcon');
                const dotsContainer = document.getElementById('tourStepDots');

                const isEn = window.i18n && window.i18n.getLanguage() === 'en';
                if (badge) {
                    badge.textContent = (typeof window.t === 'function')
                        ? window.t('tour.form_step_counter', `Formulario: ${idx + 1} de ${FORM_TOUR_STEPS.length}`).replace('{0}', idx + 1).replace('{1}', FORM_TOUR_STEPS.length)
                        : (isEn ? `Form: ${idx + 1} of ${FORM_TOUR_STEPS.length}` : `Formulario: ${idx + 1} de ${FORM_TOUR_STEPS.length}`);
                }
                if (icon) icon.className = `${step.icon} text-emerald-400`;
                if (title) title.textContent = (step.titleKey && window.t) ? window.t(step.titleKey, step.title) : step.title;
                if (desc) desc.textContent = (step.descKey && window.t) ? window.t(step.descKey, step.desc) : step.desc;
                if (prevBtn) {
                    prevBtn.disabled = idx === 0;
                    prevBtn.innerHTML = `<i class="fa-solid fa-arrow-left text-[10px]"></i> ${(typeof window.t === 'function') ? window.t('lifecycle.btn_prev', isEn ? "Back" : "Anterior") : (isEn ? "Back" : "Anterior")}`;
                }

                if (nextBtnText && nextBtnIcon) {
                    if (idx === FORM_TOUR_STEPS.length - 1) {
                        nextBtnText.textContent = (typeof window.t === 'function') ? window.t('tour.btn_done', isEn ? "Done!" : "¡Listo!") : (isEn ? "Done!" : "¡Listo!");
                        nextBtnIcon.className = "fa-solid fa-check text-[10px]";
                    } else {
                        nextBtnText.textContent = (typeof window.t === 'function') ? window.t('lifecycle.btn_next', isEn ? "Next" : "Siguiente") : (isEn ? "Next" : "Siguiente");
                        nextBtnIcon.className = "fa-solid fa-arrow-right text-[10px]";
                    }
                }

                if (dotsContainer) {
                    dotsContainer.innerHTML = FORM_TOUR_STEPS.map((_, i) =>
                        `<div class="tour-dot ${i === idx ? 'active' : ''}"></div>`
                    ).join('');
                }

                setTimeout(() => {
                    const holeRect = document.getElementById('tourHoleRect');
                    const ring = document.getElementById('tourHighlightRing');
                    const tooltip = document.getElementById('tourTooltip');
                    const targetEl = document.querySelector(step.selector) || document.querySelector(step.fallbackSelector);

                    if (targetEl && targetEl.offsetParent !== null) {
                        try { targetEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); } catch (e) { }
                        const rect = targetEl.getBoundingClientRect();
                        const pad = 6;
                        const x = Math.max(0, rect.left - pad);
                        const y = Math.max(0, rect.top - pad);
                        const w = Math.min(window.innerWidth, rect.width + pad * 2);
                        const h = Math.min(window.innerHeight, rect.height + pad * 2);

                        holeRect.setAttribute('x', String(x));
                        holeRect.setAttribute('y', String(y));
                        holeRect.setAttribute('width', String(w));
                        holeRect.setAttribute('height', String(h));
                        holeRect.setAttribute('rx', '10');

                        ring.style.display = 'block';
                        ring.style.left = `${x}px`;
                        ring.style.top = `${y}px`;
                        ring.style.width = `${w}px`;
                        ring.style.height = `${h}px`;

                        const tooltipWidth = tooltip.offsetWidth || 360;
                        const tooltipHeight = tooltip.offsetHeight || 190;
                        const spaceBelow = window.innerHeight - (y + h);
                        let tooltipTop = (spaceBelow >= tooltipHeight + 15 || y < tooltipHeight + 15) ? (y + h + 12) : Math.max(12, y - tooltipHeight - 12);
                        let tooltipLeft = Math.max(12, Math.min(window.innerWidth - tooltipWidth - 12, x + (w / 2) - (tooltipWidth / 2)));
                        tooltip.style.top = `${tooltipTop}px`;
                        tooltip.style.left = `${tooltipLeft}px`;
                    }
                }, 60);
            }

            const nextBtn = document.getElementById('tourNextBtn');
            const prevBtn = document.getElementById('tourPrevBtn');
            const origNext = nextBtn ? nextBtn.onclick : null;
            const origPrev = prevBtn ? prevBtn.onclick : null;

            if (nextBtn) {
                nextBtn.onclick = () => {
                    if (stepIdx < FORM_TOUR_STEPS.length - 1) {
                        showFormStep(stepIdx + 1);
                    } else {
                        overlay.classList.remove('tour-active');
                        overlay.classList.add('hidden');
                        if (nextBtn) nextBtn.onclick = origNext;
                        if (prevBtn) prevBtn.onclick = origPrev;
                        showToast("¡Excelente! Ahora ya sabes cómo documentar antes y después de cada trade");
                    }
                };
            }

            if (prevBtn) {
                prevBtn.onclick = () => {
                    if (stepIdx > 0) {
                        showFormStep(stepIdx - 1);
                    }
                };
            }

            showFormStep(0);
        }



        /* =========================================================================
           CALENDARIO DIARIO (Vista Semanal & Análisis de Operaciones)
           ========================================================================= */
        let dailyCalendarSelectedYear = null;
        let dailyCalendarSelectedMonth = null;
        let currentDailyAnalysisTrades = [];
        let currentDailyAnalysisIndex = 0;

        function formatSignedDollar(amount) {
            const abs = Math.abs(amount).toFixed(2);
            return amount > 0.001 ? `+$${abs}` : (amount < -0.001 ? `-$${abs}` : `$0.00`);
        }

        function renderDailyCalendar() {
            try {
                const section = document.getElementById("section-calendar");
                if (!section) return;

                const monthSelect = document.getElementById("dailyCalendarMonth");
                const yearSelect = document.getElementById("dailyCalendarYear");
                const gridContainer = document.getElementById("daily-calendar-grid");
                const titleEl = document.getElementById("dailyCalendarTitle");
                const summaryEl = document.getElementById("dailyCalendarMonthSummary");
                if (!monthSelect || !yearSelect || !gridContainer) return;

                const now = new Date();
                const availableYears = getAvailableYears();

                // 1. Asegurar opciones del mes (12 meses)
                const currentCalLang = typeof window.i18n !== 'undefined' ? window.i18n.getLanguage() : 'es';
                if (monthSelect.children.length !== 12 || monthSelect.getAttribute('data-i18n-lang') !== currentCalLang) {
                    const prevCalVal = monthSelect.value;
                    monthSelect.setAttribute('data-i18n-lang', currentCalLang);
                    monthSelect.innerHTML = monthNames.map((m, idx) => `<option value="${idx}">${m}</option>`).join("");
                    if (prevCalVal !== "") monthSelect.value = prevCalVal;
                }

                // 2. Sincronizar select de año con los años disponibles
                const currentYearOpts = Array.from(yearSelect.options).map(o => o.value).join(",");
                const targetYearOpts = availableYears.map(y => String(y)).join(",");
                if (currentYearOpts !== targetYearOpts) {
                    const prevYearVal = yearSelect.value || String(now.getFullYear());
                    yearSelect.innerHTML = availableYears.map(y => `<option value="${y}">${y}</option>`).join("");
                    if (availableYears.includes(parseInt(prevYearVal, 10))) {
                        yearSelect.value = prevYearVal;
                    }
                }

                // 3. Selección contextual independiente para Backtesting vs Cuentas Reales
                if (currentMode === "backtesting") {
                    const currentContext = activeSessionId ? String(activeSessionId) : null;
                    if (currentContext && dailyCalendarSessionContextId !== currentContext) {
                        dailyCalendarSessionContextId = currentContext;
                        const refDateStr = getBacktestEntryReferenceDate(activeSessionId);
                        if (refDateStr && typeof refDateStr === "string" && refDateStr.includes("-")) {
                            const parts = refDateStr.split("-").map(Number);
                            const targetYear = parts[0];
                            const targetMonth = parts[1] - 1; // 0-indexed (0=Enero ... 11=Diciembre)
                            if (Number.isFinite(targetYear) && Number.isFinite(targetMonth) && targetMonth >= 0 && targetMonth <= 11) {
                                if (!Array.from(yearSelect.options).some(o => o.value === String(targetYear))) {
                                    yearSelect.innerHTML = `<option value="${targetYear}">${targetYear}</option>` + yearSelect.innerHTML;
                                }
                                yearSelect.value = String(targetYear);
                                monthSelect.value = String(targetMonth);
                            }
                        }
                    }
                    if (!yearSelect.value) yearSelect.value = String(now.getFullYear());
                    if (!monthSelect.value) monthSelect.value = String(now.getMonth());
                } else {
                    // Modo Cuentas Reales: completamente aislado
                    const currentContext = activeRealAccountId ? String(activeRealAccountId) : "global";
                    if (dailyCalendarRealAccountContextId !== currentContext) {
                        dailyCalendarRealAccountContextId = currentContext;
                        yearSelect.value = String(now.getFullYear());
                        monthSelect.value = String(now.getMonth());
                    }
                    if (!yearSelect.value || !availableYears.includes(parseInt(yearSelect.value, 10))) {
                        yearSelect.value = String(now.getFullYear());
                    }
                    if (!monthSelect.value) {
                        monthSelect.value = String(now.getMonth());
                    }
                }

                const rawYear = parseInt(yearSelect.value, 10);
                const rawMonth = parseInt(monthSelect.value, 10);
                const year = Number.isFinite(rawYear) ? rawYear : now.getFullYear();
                const month = (Number.isFinite(rawMonth) && rawMonth >= 0 && rawMonth <= 11) ? rawMonth : now.getMonth();
                dailyCalendarSelectedYear = year;
                dailyCalendarSelectedMonth = month;

                // Actualizar título con el mes y año completos
                if (titleEl && monthNames[month]) {
                    titleEl.textContent = `${monthNames[month]} ${year}`;
                }

                // Trades resueltos de la cuenta activa
                const allTrades = getBaseTrades().filter(t => isResolvedTrade(t) && t.fecha);
                const initialBalance = getActiveInitialBalance();

                const tradesByDate = {};
                let monthTotalTrades = 0;
                let monthNetPct = 0;

                allTrades.forEach(t => {
                    const d = new Date(t.fecha + "T00:00:00");
                    if (!Number.isNaN(d.getTime()) && d.getFullYear() === year && d.getMonth() === month) {
                        monthTotalTrades++;
                        monthNetPct += getTradeOutcome(t);
                    }
                    if (!tradesByDate[t.fecha]) tradesByDate[t.fecha] = [];
                    tradesByDate[t.fecha].push(t);
                });

                // Resumen superior del mes
                if (summaryEl) {
                    const lblReturn = (typeof window.t === 'function') ? window.t('calendar.return', 'Retorno') : 'Retorno';
                    const lblOps = (typeof window.t === 'function') ? window.t('calendar.ops', 'ops') : 'ops';
                    if (monthTotalTrades > 0) {
                        const monthNetDollar = initialBalance * (monthNetPct / 100);
                        const netColor = monthNetPct > 0 ? "text-emerald-400" : (monthNetPct < 0 ? "text-red-400" : "text-gray-300");
                        summaryEl.innerHTML = `${lblReturn}: <strong class="${netColor} font-mono">${formatSignedDollar(monthNetDollar)} (${monthNetPct >= 0 ? '+' : ''}${monthNetPct.toFixed(2)}%)</strong> · <span class="text-gray-400 font-normal">${monthTotalTrades} ${lblOps}</span>`;
                    } else {
                        const lblNoTrades = (typeof window.t === 'function') ? window.t('calendar.no_trades_month', 'Sin operaciones en este mes') : 'Sin operaciones en este mes';
                        summaryEl.innerHTML = `<span class="text-gray-500 font-normal text-xs">${lblNoTrades}</span>`;
                    }
                }

                // Cálculos del calendario ISO (Lunes=0 ... Domingo=6)
                const firstDay = new Date(year, month, 1);
                const firstDayIso = (firstDay.getDay() + 6) % 7;
                const daysInMonth = new Date(year, month + 1, 0).getDate();
                const daysInPrevMonth = new Date(year, month, 0).getDate();

                const totalSlots = firstDayIso + daysInMonth;
                const totalWeeks = Math.ceil(totalSlots / 7);

                const pad2 = n => String(n).padStart(2, "0");

                let gridHtml = "";

                for (let w = 0; w < totalWeeks; w++) {
                    let weekTrades = [];
                    let weekDaysHtml = "";

                    for (let d = 0; d < 7; d++) {
                        const slotIndex = w * 7 + d;
                        let dayNum = 0;
                        let isCurrentMonth = true;
                        let dateKey = "";

                        if (slotIndex < firstDayIso) {
                            isCurrentMonth = false;
                            dayNum = daysInPrevMonth - (firstDayIso - 1 - slotIndex);
                            const prevM = month === 0 ? 11 : month - 1;
                            const prevY = month === 0 ? year - 1 : year;
                            dateKey = `${prevY}-${pad2(prevM + 1)}-${pad2(dayNum)}`;
                        } else if (slotIndex >= firstDayIso + daysInMonth) {
                            isCurrentMonth = false;
                            dayNum = slotIndex - (firstDayIso + daysInMonth) + 1;
                            const nextM = month === 11 ? 0 : month + 1;
                            const nextY = month === 11 ? year + 1 : year;
                            dateKey = `${nextY}-${pad2(nextM + 1)}-${pad2(dayNum)}`;
                        } else {
                            dayNum = slotIndex - firstDayIso + 1;
                            dateKey = `${year}-${pad2(month + 1)}-${pad2(dayNum)}`;
                        }

                        const dayTrades = tradesByDate[dateKey] || [];
                        if (isCurrentMonth) {
                            weekTrades.push(...dayTrades);
                        }

                        // En backtesting se omite la etiqueta "Hoy" (simulación histórica)
                        const isToday = currentMode !== "backtesting" && isCurrentMonth && now.getFullYear() === year && now.getMonth() === month && now.getDate() === dayNum;

                        let dayContentHtml = "";
                        let dayCellClasses = "daily-day-cell rounded-lg flex flex-col justify-between transition-all relative overflow-hidden ";

                        if (!isCurrentMonth) {
                            dayCellClasses += "bg-[#0b0e14]/40 border border-gray-900/60 opacity-30 select-none";
                            dayContentHtml = `
                                <div class="flex justify-between items-start leading-none">
                                    <span class="text-[10px] sm:text-[11px] font-semibold text-gray-600">${dayNum}</span>
                                </div>
                                <div class="flex-grow"></div>
                            `;
                        } else if (dayTrades.length > 0) {
                            const netPct = dayTrades.reduce((acc, t) => acc + getTradeOutcome(t), 0);
                            const netDollar = initialBalance * (netPct / 100);
                            const isWin = netPct > 0.001;
                            const isLoss = netPct < -0.001;

                            let cardBg = "bg-indigo-950/20 border-indigo-500/40 text-indigo-300";
                            let textDollarColor = "text-indigo-300";
                            let textPctColor = "text-indigo-400";
                            if (isWin) {
                                cardBg = "bg-emerald-950/30 border-emerald-500/40 text-emerald-400 hover:border-emerald-400 hover:bg-emerald-900/30";
                                textDollarColor = "text-emerald-400";
                                textPctColor = "text-emerald-300";
                            } else if (isLoss) {
                                cardBg = "bg-red-950/30 border-red-500/40 text-red-400 hover:border-red-400 hover:bg-red-900/30";
                                textDollarColor = "text-red-400";
                                textPctColor = "text-red-300";
                            }

                            dayCellClasses += "bg-[#111622] border border-gray-800 shadow-sm";
                            dayContentHtml = `
                                <div class="flex justify-between items-center leading-none mb-0.5">
                                    <span class="text-[10px] sm:text-[11px] font-bold ${isToday ? 'text-amber-400' : 'text-gray-300'}">${dayNum}</span>
                                    ${isToday ? `<span class="text-[8px] bg-amber-500/20 text-amber-400 px-1 rounded font-bold">${(typeof window.t === 'function') ? window.t('calendar.today', 'Hoy') : 'Hoy'}</span>` : ''}
                                </div>
                                <div onclick="openDailyTradeAnalysis('${dateKey}')" title="Ver análisis de ${dayTrades.length} operaciones del ${dayNum}" class="flex-grow min-h-0 flex flex-col justify-center items-center rounded p-1 border cursor-pointer transition-all hover:scale-[1.02] ${cardBg}">
                                    <div class="font-mono font-bold text-xs sm:text-[13px] leading-tight ${textDollarColor}">
                                        ${formatSignedDollar(netDollar)}
                                    </div>
                                    <div class="text-[9px] sm:text-[10px] font-semibold leading-tight ${textPctColor} mt-0.5">
                                        ${netPct >= 0 ? '+' : ''}${netPct.toFixed(2)}% · ${dayTrades.length} ${(typeof window.t === "function") ? window.t("calendar.ops","ops") : "ops"}
                                    </div>
                                </div>
                            `;
                        } else {
                            dayCellClasses += "bg-[#0d1117] border border-gray-800/80";
                            dayContentHtml = `
                                <div class="flex justify-between items-start leading-none">
                                    <span class="text-[10px] sm:text-[11px] font-semibold ${isToday ? 'text-amber-400 font-bold' : 'text-gray-500'}">${dayNum}</span>
                                    ${isToday ? `<span class="text-[8px] bg-amber-500/20 text-amber-400 px-1 rounded font-bold">${(typeof window.t === 'function') ? window.t('calendar.today', 'Hoy') : 'Hoy'}</span>` : ''}
                                </div>
                                <div class="flex-grow flex items-center justify-center text-gray-800 text-[10px] select-none">·</div>
                            `;
                        }

                        weekDaysHtml += `<div class="${dayCellClasses}">${dayContentHtml}</div>`;
                    }

                    const weekNum = w + 1;
                    let weekNetHtml = "";
                    let weekCardClasses = "daily-week-card rounded-lg flex flex-col justify-between border ";

                    if (weekTrades.length > 0) {
                        const weekNetPct = weekTrades.reduce((acc, t) => acc + getTradeOutcome(t), 0);
                        const weekNetDollar = initialBalance * (weekNetPct / 100);
                        const isWeekWin = weekNetPct > 0.001;
                        const isWeekLoss = weekNetPct < -0.001;

                        let weekDollarColor = "text-indigo-300";
                        let weekPctColor = "text-indigo-400";
                        let weekBorder = "border-gray-800 bg-[#0d1117]";

                        if (isWeekWin) {
                            weekDollarColor = "text-emerald-400";
                            weekPctColor = "text-emerald-400/90";
                            weekBorder = "border-emerald-900/40 bg-[#0a1516]";
                        } else if (isWeekLoss) {
                            weekDollarColor = "text-red-400";
                            weekPctColor = "text-red-400/90";
                            weekBorder = "border-red-900/40 bg-[#160d10]";
                        }

                        weekCardClasses += weekBorder;
                        weekNetHtml = `
                            <div class="leading-none mb-0.5">
                                <span class="text-[10px] sm:text-[11px] font-bold text-gray-300">${(typeof window.t === "function") ? window.t("calendar.week", "Semana") : "Semana"} ${weekNum}</span>
                            </div>
                            <div class="flex-grow min-h-0 flex flex-col justify-center">
                                <div class="font-mono font-bold text-xs sm:text-[13px] leading-tight ${weekDollarColor}">
                                    ${formatSignedDollar(weekNetDollar)}
                                </div>
                                <div class="text-[9px] sm:text-[10px] font-semibold leading-tight ${weekPctColor} mt-0.5">
                                    ${weekNetPct >= 0 ? '+' : ''}${weekNetPct.toFixed(2)}% · ${weekTrades.length} ${(typeof window.t === "function") ? window.t("calendar.ops","ops") : "ops"}
                                </div>
                            </div>
                        `;
                    } else {
                        weekCardClasses += "border-gray-800 bg-[#0d1117]";
                        weekNetHtml = `
                            <div class="leading-none">
                                <span class="text-[10px] sm:text-[11px] font-bold text-gray-400">${(typeof window.t === "function") ? window.t("calendar.week", "Semana") : "Semana"} ${weekNum}</span>
                            </div>
                            <div class="text-xs text-gray-600 font-bold leading-none">—</div>
                        `;
                    }

                    gridHtml += `
                        <div class="daily-calendar-row grid grid-cols-[100px_repeat(7,1fr)] sm:grid-cols-[115px_repeat(7,1fr)] gap-2">
                            <div class="${weekCardClasses}">${weekNetHtml}</div>
                            ${weekDaysHtml}
                        </div>
                    `;
                }

                gridContainer.style.gridTemplateRows = `repeat(${totalWeeks}, minmax(0, 1fr))`;
                gridContainer.innerHTML = gridHtml;

                requestAnimationFrame(fitDailyCalendarGrid);
            } catch (err) {
                console.error("Error in renderDailyCalendar:", err);
            }
        }

        function navDailyCalendar(direction) {
            const monthSelect = document.getElementById("dailyCalendarMonth");
            const yearSelect = document.getElementById("dailyCalendarYear");
            if (!monthSelect || !yearSelect) return;
            let m = parseInt(monthSelect.value, 10) + direction;
            let y = parseInt(yearSelect.value, 10);
            if (m < 0) {
                m = 11;
                y -= 1;
            } else if (m > 11) {
                m = 0;
                y += 1;
            }
            if (!Array.from(yearSelect.options).some(o => o.value === String(y))) {
                yearSelect.innerHTML = `<option value="${y}">${y}</option>` + yearSelect.innerHTML;
            }
            yearSelect.value = String(y);
            monthSelect.value = String(m);
            renderDailyCalendar();
        }

        function fitDailyCalendarGrid() {
            const section = document.getElementById("section-calendar");
            const wrapper = document.getElementById("daily-calendar-wrapper");
            const gridContainer = document.getElementById("daily-calendar-grid");
            if (!section || !wrapper || !gridContainer || section.classList.contains("hidden")) return;

            if (!window.matchMedia("(min-width: 1024px)").matches) {
                wrapper.style.removeProperty("height");
                return;
            }

            const wrapperTop = wrapper.getBoundingClientRect().top + window.scrollY;
            const bottomReserve = 32;
            const availableHeight = Math.max(420, document.documentElement.clientHeight - wrapperTop - bottomReserve);
            wrapper.style.height = `${availableHeight}px`;
        }

        window.addEventListener("resize", fitDailyCalendarGrid, { passive: true });

        function openDailyTradeAnalysis(dateKey) {
            const allTrades = getBaseTrades().filter(t => isResolvedTrade(t) && t.fecha === dateKey);
            if (!allTrades.length) return;

            currentDailyAnalysisTrades = allTrades;
            currentDailyAnalysisIndex = 0;

            const modal = document.getElementById("dailyTradeAnalysisModal");
            if (!modal) return;

            const parts = dateKey.split("-");
            const d = new Date(parseInt(parts[0], 10), parseInt(parts[1], 10) - 1, parseInt(parts[2], 10));
            const dayNamesFull = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"];
            const monthNamesFull = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"];
            const _daLang = (typeof window.i18n !== "undefined") ? window.i18n.getLanguage() : "es";
            const _daLoc = _daLang === "en" ? "en-US" : "es-AR";
            const formattedDate = d.toLocaleDateString(_daLoc, { weekday: "long", year: "numeric", month: "long", day: "numeric" });

            const initialBalance = getActiveInitialBalance();
            const dayTotalPct = allTrades.reduce((acc, t) => acc + getTradeOutcome(t), 0);
            const dayTotalDollar = initialBalance * (dayTotalPct / 100);

            const titleEl = document.getElementById("dailyAnalysisModalDate");
            const summaryEl = document.getElementById("dailyAnalysisModalSummary");
            if (titleEl) {
                titleEl.innerHTML = `<i class="fa-solid fa-calendar-day text-emerald-400"></i> ${formattedDate}`;
            }
            if (summaryEl) {
                const netColor = dayTotalPct > 0 ? 'text-emerald-400' : (dayTotalPct < 0 ? 'text-red-400' : 'text-gray-300');
                const _daIsEn = typeof window.i18n !== "undefined" && window.i18n.getLanguage() === "en";
                const _lblDayTotal = _daIsEn ? "Day Total" : "Total del día";
                const _lblOpsCount = allTrades.length === 1 ? (_daIsEn ? "trade" : "operación") : (_daIsEn ? "trades" : "operaciones");
                summaryEl.innerHTML = `${_lblDayTotal}: <strong class="${netColor} font-mono">${formatSignedDollar(dayTotalDollar)} (${dayTotalPct >= 0 ? '+' : ''}${dayTotalPct.toFixed(2)}%)</strong> · ${allTrades.length} ${_lblOpsCount}`;
            }

            const tabsContainer = document.getElementById("dailyAnalysisNavTabs");
            if (tabsContainer) {
                if (allTrades.length > 1) {
                    tabsContainer.innerHTML = allTrades.map((t, idx) => {
                        const outPct = getTradeOutcome(t);
                        const outDollar = initialBalance * (outPct / 100);
                        const isWin = outPct > 0;
                        const isLoss = outPct < 0;
                        const badgeColor = isWin ? 'text-emerald-400' : (isLoss ? 'text-red-400' : 'text-gray-300');
                        const activeClasses = idx === 0 ? 'bg-gray-800 border-gray-600 text-white font-bold' : 'bg-gray-900 border-main text-gray-400 hover:text-white';
                        return `<button onclick="selectDailyAnalysisTrade(${idx})" id="daily-tab-btn-${idx}" class="daily-analysis-tab px-3 py-1 rounded-lg border text-xs flex items-center gap-1.5 transition ${activeClasses}">
                            <span>${t.par || 'Trade'}</span>
                            <span class="font-mono font-semibold ${badgeColor}">${formatSignedDollar(outDollar)}</span>
                        </button>`;
                    }).join("");
                } else {
                    tabsContainer.innerHTML = "";
                }
            }

            renderDailyAnalysisTrade();
            modal.classList.remove("hidden");
            document.body.style.overflow = "hidden";
        }

        function selectDailyAnalysisTrade(idx) {
            if (idx < 0 || idx >= currentDailyAnalysisTrades.length) return;
            currentDailyAnalysisIndex = idx;
            document.querySelectorAll(".daily-analysis-tab").forEach((btn, i) => {
                if (i === idx) {
                    btn.className = "daily-analysis-tab px-3 py-1 rounded-lg border text-xs flex items-center gap-1.5 transition bg-gray-800 border-gray-600 text-white font-bold";
                } else {
                    btn.className = "daily-analysis-tab px-3 py-1 rounded-lg border text-xs flex items-center gap-1.5 transition bg-gray-900 border-main text-gray-400 hover:text-white";
                }
            });
            renderDailyAnalysisTrade();
        }

        function renderDailyAnalysisTrade() {
            const body = document.getElementById("dailyAnalysisModalBody");
            if (!body || !currentDailyAnalysisTrades.length) return;

            const t = currentDailyAnalysisTrades[currentDailyAnalysisIndex];
            if (!t) return;

            const initialBalance = getActiveInitialBalance();
            const outcomePct = getTradeOutcome(t);
            const outcomeDollar = initialBalance * (outcomePct / 100);

            const isWin = outcomePct > 0.001;
            const isLoss = outcomePct < -0.001;
            const badgeColor = isWin ? 'bg-emerald-950/40 border-emerald-800 text-emerald-400' : (isLoss ? 'bg-red-950/40 border-red-800 text-red-400' : 'bg-gray-800 border-gray-700 text-gray-300');

            const isBuy = (t.orden || '').toLowerCase().includes("buy");
            const orderIcon = isBuy ? '<i class="fa-solid fa-arrow-trend-up text-emerald-400"></i>' : '<i class="fa-solid fa-arrow-trend-down text-red-400"></i>';

            let html = `
                <!-- Resumen del trade -->
                <div class="bg-card border border-main rounded-xl p-4 flex flex-wrap items-center justify-between gap-3">
                    <div class="flex items-center gap-3">
                        <span class="text-base font-bold text-white tracking-wide">${t.par || 'N/A'}</span>
                        <span class="text-xs px-2 py-0.5 rounded font-semibold bg-gray-900 border border-gray-700 text-gray-300 flex items-center gap-1">
                            ${orderIcon} ${t.orden || 'Orden'}
                        </span>
                        <span class="text-xs px-2 py-0.5 rounded font-semibold bg-gray-900 border border-gray-700 text-gray-300">
                            ${formatTradeStatus(t.estado)}
                        </span>
                        ${t.hora ? `<span class="text-xs text-gray-500"><i class="fa-regular fa-clock"></i> ${t.hora}</span>` : ''}
                    </div>
                    <div class="flex items-center gap-3">
                        <span class="text-xs text-gray-400">R:R: <strong class="text-white">${t.rr || '1:1'}</strong></span>
                        <div class="font-mono font-bold px-3 py-1 rounded-lg border ${badgeColor}">
                            ${formatSignedDollar(outcomeDollar)} (${outcomePct >= 0 ? '+' : ''}${outcomePct.toFixed(2)}%)
                        </div>
                    </div>
                </div>

                <!-- Secciones ANTES y DESPUÉS -->
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <!-- ANTES -->
                    <div class="bg-card border border-main rounded-xl p-4 flex flex-col justify-between space-y-3">
                        <div>
                            <h4 class="text-xs font-bold text-blue-400 uppercase tracking-wider mb-2 flex items-center gap-1.5 border-b border-gray-800 pb-2">
                                <i class="fa-solid fa-camera"></i> ${(typeof window.t === "function") ? window.t("daily.analysis_before","Análisis ANTES de la entrada") : "Análisis ANTES de la entrada"}
                            </h4>
                            ${t.notaAntes ? `<p class="text-sm text-gray-200 leading-relaxed whitespace-pre-wrap">${escapeGalleryHtml(t.notaAntes)}</p>` : `<p class="text-xs text-gray-500 italic">${(typeof window.t === "function") ? window.t("daily.no_notes_before","Sin notas registradas antes de entrar.") : "Sin notas registradas antes de entrar."}</p>`}
                        </div>
                        <div class="space-y-2 pt-2 border-t border-gray-800/80">
                            ${renderTradingViewButton(t.linkAntes, true)}
                            ${(t.imagenesAntes && t.imagenesAntes.length > 0) ? `
                                <div class="flex flex-wrap gap-2 mt-2">
                                    ${t.imagenesAntes.map(src => `<img src="${escapeGalleryHtml(src)}" class="h-24 w-auto rounded cursor-pointer border border-gray-700 hover:border-gray-400 transition" onclick="openLightbox(this.src)">`).join('')}
                                </div>
                            ` : ''}
                        </div>
                    </div>

                    <!-- DESPUÉS -->
                    <div class="bg-card border border-main rounded-xl p-4 flex flex-col justify-between space-y-3">
                        <div>
                            <h4 class="text-xs font-bold text-purple-400 uppercase tracking-wider mb-2 flex items-center gap-1.5 border-b border-gray-800 pb-2">
                                <i class="fa-solid fa-flag-checkered"></i> ${(typeof window.t === "function") ? window.t("daily.analysis_after","Análisis DESPUÉS del cierre") : "Análisis DESPUÉS del cierre"}
                            </h4>
                            ${t.notaDespues ? `<p class="text-sm text-gray-200 leading-relaxed whitespace-pre-wrap">${escapeGalleryHtml(t.notaDespues)}</p>` : `<p class="text-xs text-gray-500 italic">${(typeof window.t === "function") ? window.t("daily.no_notes_after","Sin notas registradas después del cierre.") : "Sin notas registradas después del cierre."}</p>`}
                        </div>
                        <div class="space-y-2 pt-2 border-t border-gray-800/80">
                            ${renderTradingViewButton(t.linkDespues, false)}
                            ${(t.imagenesDespues && t.imagenesDespues.length > 0) ? `
                                <div class="flex flex-wrap gap-2 mt-2">
                                    ${t.imagenesDespues.map(src => `<img src="${escapeGalleryHtml(src)}" class="h-24 w-auto rounded cursor-pointer border border-gray-700 hover:border-gray-400 transition" onclick="openLightbox(this.src)">`).join('')}
                                </div>
                            ` : ''}
                        </div>
                    </div>
                </div>
            `;

            body.innerHTML = html;
        }

        function closeDailyTradeAnalysis() {
            const modal = document.getElementById("dailyTradeAnalysisModal");
            if (modal) modal.classList.add("hidden");
            document.body.style.overflow = "";
        }