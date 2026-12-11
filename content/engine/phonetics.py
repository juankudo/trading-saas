"""Fonética institucional y normalización de términos para locución de AsTrade.

Convierte siglas operativas en pronunciaciones en español y términos técnicos
anglosajones a su fonética adaptada para Edge-TTS (es-MX-JorgeNeural / es-ES-JorgeNeural).
"""

import re
from typing import Dict, List, Tuple


# Reglas de sustitución por expresiones regulares ordenadas por precedencia
PHONETIC_REPLACEMENTS: List[Tuple[str, str, int]] = [
    # 1. AsTrade Branding
    (r"\bAsTrade\b", "As-Treid", 0),
    (r"\bastradehub\.com\b", "as treid jab punto com", re.IGNORECASE),

    # 2. Términos técnicos compuestos en inglés
    (r"\bTrailing\s+Drawdown\b", "tréiling dróudaun", re.IGNORECASE),
    (r"\bMax(?:imum)?\s+Drawdown\b", "máximo dróudaun", re.IGNORECASE),
    (r"\bDrawdown\b", "dróudaun", re.IGNORECASE),
    (r"\bDaily\s+Loss\b", "pérdida diaria", re.IGNORECASE),
    (r"\bTake\s+Profit\b", "téik prófit", re.IGNORECASE),
    (r"\bStop\s+Loss\b", "stóp los", re.IGNORECASE),
    (r"\bBreak\s+Even\b", "bréik íven", re.IGNORECASE),
    (r"\bProfit\s+Factor\b", "prófit fáktor", re.IGNORECASE),
    (r"\bWin\s+Rate\b", "win reit", re.IGNORECASE),
    (r"\bTrading\s+Journal\b", "tréiding yérnal", re.IGNORECASE),
    (r"\bJournal\b", "yérnal", re.IGNORECASE),
    (r"\bJournaling\b", "yérnaling", re.IGNORECASE),
    (r"\bSmart\s+Money\b", "smárt máni", re.IGNORECASE),
    (r"\bPrice\s+Action\b", "práis ákshon", re.IGNORECASE),
    (r"\bBacktesting\b", "baktésting", re.IGNORECASE),
    (r"\bChallenge\b", "chálensh", re.IGNORECASE),
    (r"\bOvertrading\b", "óver tréiding", re.IGNORECASE),
    (r"\bHigh\s+Watermark\b", "jái wótermárk", re.IGNORECASE),
    (r"\bEquity\s+Curve\b", "curva de equidad", re.IGNORECASE),

    # 3. Tipos de órdenes
    (r"\bMarket\s+Buy\b", "Márket Bai", re.IGNORECASE),
    (r"\bMarket\s+Sell\b", "Márket Sel", re.IGNORECASE),
    (r"\bBuy\s+Limit\b", "Bai Límit", re.IGNORECASE),
    (r"\bSell\s+Limit\b", "Sel Límit", re.IGNORECASE),
    (r"\bBuy\s+Stop\b", "Bai Stóp", re.IGNORECASE),
    (r"\bSell\s+Stop\b", "Sel Stóp", re.IGNORECASE),

    # 4. Palabras clave de trading generales
    (r"\bTrading\b", "tréiding", re.IGNORECASE),
    (r"\bTraders?\b", "tréiders", re.IGNORECASE),
    (r"\bTrader\b", "tréider", re.IGNORECASE),
    (r"\bSetups?\b", "sétaps", re.IGNORECASE),
    (r"\bSetup\b", "sétap", re.IGNORECASE),
    (r"\bTrade\b", "treid", re.IGNORECASE),
    (r"\bTrades\b", "treids", re.IGNORECASE),

    # 5. Siglas técnicas habladas en español (case-insensitive con límites estrictos)
    (r"\bFull\s+TP\b", "Full Té Pé", re.IGNORECASE),
    (r"\bTP\b", "Té Pé", re.IGNORECASE),
    (r"\bBE\b", "Bé E", re.IGNORECASE),
    (r"\bSL\b", "Ese Ele", re.IGNORECASE),
    (r"\bP[&n]L\b", "Pé y Ele", re.IGNORECASE),
    (r"\bFOMO\b", "fómo", re.IGNORECASE),

    # 6. Ratios numéricos y riesgo beneficio
    (r"\b1:3(?:\.00)?\b", "uno a tres", 0),
    (r"\b1:2(?:\.00)?\b", "uno a dos", 0),
    (r"\b1:1(?:\.00)?\b", "uno a uno", 0),
    (r"\b1:4(?:\.00)?\b", "uno a cuatro", 0),
    (r"\b1:5(?:\.00)?\b", "uno a cinco", 0),
    (r"\bR:R\b", "riesgo beneficio", re.IGNORECASE),
    (r"\bRR\b", "riesgo beneficio", re.IGNORECASE),

    # 7. Pares de divisas y activos
    (r"\bEURUSD\b", "Euro Dólar", re.IGNORECASE),
    (r"\bGBPUSD\b", "Libra Dólar", re.IGNORECASE),
    (r"\bUSDJPY\b", "Dólar Yen", re.IGNORECASE),
    (r"\bXAUUSD\b", "Oro Dólar", re.IGNORECASE),
    (r"\bNAS100\b", "Nasdaq cien", re.IGNORECASE),
    (r"\bUS30\b", "Dow Jones treinta", re.IGNORECASE),
    (r"\bBTCUSD\b", "Bitcoin Dólar", re.IGNORECASE),

    # 8. Unidades monetarias y porcentajes comunes
    (r"\$100,?000\b", "cien mil dólares", 0),
    (r"\$200,?000\b", "doscientos mil dólares", 0),
    (r"\$50,?000\b", "cincuenta mil dólares", 0),
    (r"\$25,?000\b", "veinticinco mil dólares", 0),
    (r"\$10,?000\b", "diez mil dólares", 0),
    (r"\$8,?000\b", "ocho mil dólares", 0),
    (r"\$5,?000\b", "cinco mil dólares", 0),
    (r"\$3,?000\b", "tres mil dólares", 0),
    (r"\$1,?000\b", "mil dólares", 0),
    (r"\$500\b", "quinientos dólares", 0),

    # Porcentajes decimales comunes en trading
    (r"(?<![\d.])\+?0\.5%", "cero coma cinco por ciento", 0),
    (r"(?<![\d.])\+?1\.5%", "uno coma cinco por ciento", 0),
    (r"(?<![\d.])\+?0\.25%", "cero coma veinticinco por ciento", 0),
    (r"(?<![\d.])\+?(\d+)\.(\d+)%", r"\1 coma \2 por ciento", 0),

    # Porcentajes enteros con límite numérico previo estricto
    (r"(?<![\d.])\+?1(?:\.0)?%", "uno por ciento", 0),
    (r"(?<![\d.])\+?2(?:\.0)?%", "dos por ciento", 0),
    (r"(?<![\d.])\+?3(?:\.0)?%", "tres por ciento", 0),
    (r"(?<![\d.])\+?4(?:\.0)?%", "cuatro por ciento", 0),
    (r"(?<![\d.])\+?5(?:\.0)?%", "cinco por ciento", 0),
    (r"(?<![\d.])\+?8(?:\.0)?%", "ocho por ciento", 0),
    (r"(?<![\d.])\+?10(?:\.0)?%", "diez por ciento", 0),
    (r"(?<![\d.])\+?11(?:\.0)?%", "once por ciento", 0),
    (r"(?<![\d.])\+?12(?:\.0)?%", "doce por ciento", 0),
    (r"(?<![\d.])\+?15(?:\.0)?%", "quince por ciento", 0),
    (r"(?<![\d.])\+?20(?:\.0)?%", "veinte por ciento", 0),
    (r"(?<![\d.])\+?25(?:\.0)?%", "veinticinco por ciento", 0),
    (r"(?<![\d.])\+?50(?:\.0)?%", "cincuenta por ciento", 0),
    (r"(?<![\d.])\+?100(?:\.0)?%", "cien por ciento", 0),
    (r"(?<![\d.])\+?(\d+)%", r"\1 por ciento", 0),
    (r"(\d+)\s*pips?\b", r"\1 pips", re.IGNORECASE),
]


def to_phonetic_spanish(text: str) -> str:
    """Convierte texto de guion de trading a pronunciación fonética en español.

    Mantiene mayúsculas/minúsculas donde es necesario para siglas y reemplaza
    términos anglosajones por su adaptación fonética estricta.

    Args:
        text: Texto original del guion en español con términos técnicos de trading.

    Returns:
        Texto procesado optimizado para síntesis neural con Edge-TTS.
    """
    if not text:
        return ""

    processed = text
    for pattern, replacement, flags in PHONETIC_REPLACEMENTS:
        processed = re.sub(pattern, replacement, processed, flags=flags)

    # Limpieza de espacios redundantes
    processed = re.sub(r"\s+", " ", processed).strip()
    return processed


if __name__ == "__main__":
    sample = (
        "En AsTrade, cuando operas EURUSD con 1:3 RR y buscas tu TP en 60 pips, "
        "debes colocar el SL en 20 pips para arriesgar $1,000 en tu cuenta de $100,000. "
        "Si el precio avanza, mueves a BE para evitar el Drawdown y proteger tu PnL. "
        "Visita astradehub.com para dominar tu Trading Journal."
    )
    result = to_phonetic_spanish(sample)
    print("ORIGINAL:\n", sample)
    print("\nFONÉTICO:\n", result)
