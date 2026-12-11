#!/usr/bin/env python3
"""Shared English-in-Spanish TTS phonetics normalizer and pre-TTS / UI leak guard for AsTrade.

Applies to both Edge TTS (JorgeNeural) and Chatterbox Multilingual (ComfyUI / Open-Higgsfield):
  - Spoken TTS scripts MUST pass `to_phonetic_spanish_tts()` and `assert_no_unadapted_english_tts()`.
  - Visible UI overlays / subtitles MUST pass `assert_no_phonetic_leak_display()`.

Run unit tests:
  python -m unittest scripts.audio.astrade_phonetics -v
"""

from __future__ import annotations

import re
import unittest
from typing import List, Tuple

_B_L = r"(?<![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"
_B_R = r"(?![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"

PHONETIC_RULES_ES: List[Tuple[str, str, int]] = [
    # 1. Brand & URL first (placeholders avoid double-mutation by `trade` rules)
    (r"(?:https?://)?astradehub\.com\b", "__BRAND_URL__", re.IGNORECASE),
    (r"\bastradehub\s+punto\s+com\b", "__BRAND_URL__", re.IGNORECASE),
    (r"\bAs[\s-]*Trade\b", "__BRAND_NAME__", re.IGNORECASE),
    (r"\bAs[\s-]*Tr[eé]id\b", "__BRAND_NAME__", re.IGNORECASE),

    # 2. Compound technical English terms (before single words)
    (r"\bTrailing[\s-]+(?:Drawdown|DD)\b", "tréiling dróudaun", re.IGNORECASE),
    (r"\bDaily[\s-]+(?:Drawdown|DD)\b", "déili dróudaun", re.IGNORECASE),
    (r"\bMax(?:imum)?[\s-]+(?:Drawdown|DD)\b", "máx dróudaun", re.IGNORECASE),
    (r"\bDrawdown\b", "dróudaun", re.IGNORECASE),
    (r"\bBreak[\s-]+Even\b", "bréik íven", re.IGNORECASE),
    (r"\bStop[\s-]+Loss\b", "stóp lós", re.IGNORECASE),
    (r"\bTake[\s-]+Profit\b", "téik prófit", re.IGNORECASE),
    (r"\bBack[\s-]*testing\b", "bák tésting", re.IGNORECASE),
    (r"\bProfit[\s-]+Factor\b", "prófit fáktor", re.IGNORECASE),
    (r"\bProfit[\s-]+Split\b", "prófit split", re.IGNORECASE),
    (r"\bWin[\s-]+Rate\b", "uín reit", re.IGNORECASE),
    (r"\bMarket[\s-]+Buy\b", "Márket Bai", re.IGNORECASE),
    (r"\bMarket[\s-]+Sell\b", "Márket Sel", re.IGNORECASE),
    (r"\bBuy[\s-]+Limit\b", "Bai Límit", re.IGNORECASE),
    (r"\bSell[\s-]+Limit\b", "Sel Límit", re.IGNORECASE),
    (r"\bBuy[\s-]+Stop\b", "Bai Stóp", re.IGNORECASE),
    (r"\bSell[\s-]+Stop\b", "Sel Stóp", re.IGNORECASE),
    (r"\bTrading[\s-]+Journal\b", "tréiding yérnal", re.IGNORECASE),
    (r"\bProp[\s-]+Firms\b", "próp firms", re.IGNORECASE),
    (r"\bProp[\s-]+Firm\b", "próp firm", re.IGNORECASE),

    # 3. Single words (plurals before singulars)
    (r"\bOvertrading\b", "óver tréiding", re.IGNORECASE),
    (r"\bTrading\b", "tréiding", re.IGNORECASE),
    (r"\bTraders\b", "tréiders", re.IGNORECASE),
    (r"\bTrader\b", "tréider", re.IGNORECASE),
    (r"\bTrades\b", "tréids", re.IGNORECASE),
    (r"\bTrade\b", "tréid", re.IGNORECASE),
    (r"\bSetups\b", "sétaps", re.IGNORECASE),
    (r"\bSetup\b", "sétap", re.IGNORECASE),
    (r"\bPayouts\b", "péiauts", re.IGNORECASE),
    (r"\bPayout\b", "péiaut", re.IGNORECASE),
    (r"\bDashboards\b", "dáshbords", re.IGNORECASE),
    (r"\bDashboard\b", "dáshbord", re.IGNORECASE),

    # 4. Acronyms spoken in Spanish
    (r"\bFull[\s-]+TP\b", "Full Té Pé", re.IGNORECASE),
    (r"\bTP\b", "Té Pé", 0),
    (r"\bSL\b", "Ese Ele", 0),
    (r"\bBE\b", "Bé E", 0),
    (r"\bP[&n]L\b", "Pé y Ele", re.IGNORECASE),
]

UNADAPTED_ENGLISH_TTS_PATTERNS: List[Tuple[str, str]] = [
    ("astradehub.com", r"astradehub\.com"),
    ("AsTrade", rf"{_B_L}astrade{_B_R}"),
    ("As Trade (without tréid phonetics)", rf"{_B_L}as[\s-]+trade{_B_R}"),
    ("break even", rf"{_B_L}break[\s-]+even{_B_R}"),
    ("stop loss", rf"{_B_L}stop[\s-]+loss?{_B_R}"),
    ("take profit", rf"{_B_L}take[\s-]+profit{_B_R}"),
    ("drawdown", rf"{_B_L}drawdown{_B_R}"),
    ("backtesting", rf"{_B_L}back[\s-]*test(?:ing)?{_B_R}"),
    ("win rate", rf"{_B_L}win[\s-]+rate{_B_R}"),
    ("profit factor", rf"{_B_L}profit[\s-]+factor{_B_R}"),
    ("profit split", rf"{_B_L}profit[\s-]+split{_B_R}"),
    ("trading/overtrading", rf"{_B_L}(?:over)?trading{_B_R}"),
    ("trader/traders", rf"{_B_L}traders?{_B_R}"),
    ("trade/trades", rf"{_B_L}trades?{_B_R}"),
    ("setup/setups", rf"{_B_L}setups?{_B_R}"),
    ("payout/payouts", rf"{_B_L}payouts?{_B_R}"),
    ("dashboard/dashboards", rf"{_B_L}dashboards?{_B_R}"),
]

PHONETIC_DISPLAY_LEAK_PATTERNS: List[Tuple[str, str]] = [
    ("tréid/tréids", rf"{_B_L}tréids?{_B_R}"),
    ("tréider/tréiders", rf"{_B_L}tréiders?{_B_R}"),
    ("tréiding", rf"{_B_L}(?:óver[\s-]+)?tréiding{_B_R}"),
    ("As Tréid / As-Treid", rf"{_B_L}as[\s-]+tr[eé]id{_B_R}"),
    ("bréik íven", rf"{_B_L}bréik[\s-]+íven{_B_R}"),
    ("stóp lós", rf"{_B_L}stóp[\s-]+l[oó]s{_B_R}"),
    ("téik prófit", rf"{_B_L}téik[\s-]+prófit{_B_R}"),
    ("dróudaun", rf"{_B_L}dróudaun{_B_R}"),
    ("bák tésting / baktésting", rf"{_B_L}b[aá]k[\s-]*tésting{_B_R}"),
    ("uín reit", rf"{_B_L}uín[\s-]+reit{_B_R}"),
    ("prófit fáktor", rf"{_B_L}prófit[\s-]+fáktor{_B_R}"),
    ("prófit split", rf"{_B_L}prófit[\s-]+split{_B_R}"),
    ("jób", rf"{_B_L}jób{_B_R}"),
    ("sétap/sétaps", rf"{_B_L}sétaps?{_B_R}"),
    ("péiaut/péiauts", rf"{_B_L}péiauts?{_B_R}"),
    ("dáshbord/dáshbords", rf"{_B_L}dáshbords?{_B_R}"),
    ("break event", rf"{_B_L}break[\s-]+event{_B_R}"),
]


def to_phonetic_spanish_tts(text: str) -> str:
    """Convert Spanish+English trading copy into phonetic Spanish for TTS narration."""
    if not text:
        return ""
    res = text
    for pat, rep, flags in PHONETIC_RULES_ES:
        res = re.sub(pat, rep, res, flags=flags)
    res = res.replace("__BRAND_URL__", "As Tréid jób punto com")
    res = res.replace("__BRAND_NAME__", "As Tréid")
    return res


def find_unadapted_english_tts(text: str) -> List[str]:
    """Return labels of any raw English trading/brand terms still unadapted for Spanish TTS."""
    hits: List[str] = []
    for label, pat in UNADAPTED_ENGLISH_TTS_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            hits.append(label)
    return hits


def assert_no_unadapted_english_tts(text: str, context: str = "") -> None:
    """Raise ValueError if raw unadapted English trading/brand terms remain in TTS input."""
    hits = find_unadapted_english_tts(text)
    if hits:
        prefix = f"[{context}] " if context else ""
        raise ValueError(f"{prefix}Unadapted English terms found in Spanish TTS text: {', '.join(hits)}")


def find_phonetic_leaks_display(text: str) -> List[str]:
    """Return labels of phonetic TTS spellings leaked into visible subtitles or UI strings."""
    hits: List[str] = []
    for label, pat in PHONETIC_DISPLAY_LEAK_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            hits.append(label)
    return hits


def assert_no_phonetic_leak_display(text: str, context: str = "") -> None:
    """Raise ValueError if phonetic TTS spellings appear in clean display/subtitle strings."""
    hits = find_phonetic_leaks_display(text)
    if hits:
        prefix = f"[{context}] " if context else ""
        raise ValueError(f"{prefix}Phonetic TTS spelling leaked into display text: {', '.join(hits)}")


class TestAsTradePhonetics(unittest.TestCase):
    def test_core_terms_and_acronyms(self) -> None:
        raw = (
            "En AsTrade (astradehub.com) haces trading y cada trade o trades de tus traders "
            "protege Break Even, Stop Loss, Take Profit, Drawdown, Backtesting, Win Rate, "
            "Profit Factor y Profit Split, con TP, SL y BE."
        )
        tts = to_phonetic_spanish_tts(raw)
        self.assertIn("As Tréid", tts)
        self.assertIn("As Tréid jób punto com", tts)
        self.assertIn("tréiding", tts)
        self.assertIn("tréid o tréids", tts)
        self.assertIn("tréiders", tts)
        self.assertIn("bréik íven", tts)
        self.assertIn("stóp lós", tts)
        self.assertIn("téik prófit", tts)
        self.assertIn("dróudaun", tts)
        self.assertIn("bák tésting", tts)
        self.assertIn("uín reit", tts)
        self.assertIn("prófit fáktor", tts)
        self.assertIn("prófit split", tts)
        self.assertIn("Té Pé, Ese Ele y Bé E", tts)
        self.assertEqual(find_unadapted_english_tts(tts), [])

    def test_memory_vs_data_sentences(self) -> None:
        s02 = "Solo recuerdas el 10% de los días buenos, los trades ganadores, la adrenalina..."
        s05 = "Este fin de año, deja de adivinar. Empieza a medir en AsTrade. Link en bio."
        self.assertIn("los tréids ganadores", to_phonetic_spanish_tts(s02))
        self.assertIn("en As Tréid. Link en bio.", to_phonetic_spanish_tts(s05))
        assert_no_unadapted_english_tts(to_phonetic_spanish_tts(s02), "s02")
        assert_no_unadapted_english_tts(to_phonetic_spanish_tts(s05), "s05")

    def test_guards_detect_violations_and_allow_clean_copy(self) -> None:
        raw_hits = find_unadapted_english_tts(
            "Los trades de trading en Astrade usan Break Even, Stop Loss y Take Profit."
        )
        for expected in ("AsTrade", "break even", "stop loss", "take profit", "trading/overtrading", "trade/trades"):
            self.assertIn(expected, raw_hits)

        leak_hits = find_phonetic_leaks_display(
            "Los tréids en As Tréid usan bréik íven, stóp lós y téik prófit sin break event."
        )
        for expected in ("tréid/tréids", "As Tréid / As-Treid", "bréik íven", "stóp lós", "téik prófit", "break event"):
            self.assertIn(expected, leak_hits)

        assert_no_phonetic_leak_display(
            "AsTrade protege tus trades con Break Even, Stop Loss y Take Profit.", "clean_ui"
        )


if __name__ == "__main__":
    unittest.main()
