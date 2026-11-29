"""W3：上市公司名稱到股票代號的對照，以及從文字找出公司的函式。

注意：代號由公開市場資料整理，最終審核由人類負責；標記 (ADR) 者為在美掛牌
的存託憑證，代號可能與母國交易所不同。已下市或被併購的公司不放入表中。
"""

from __future__ import annotations

import re

TICKER_MAP = {
    # 電信營運商
    "Verizon": "VZ",
    "AT&T": "T",
    "T-Mobile": "TMUS",
    "Vodafone": "VOD",  # (ADR)
    "Telefónica": "TEF",  # (ADR)
    "América Móvil": "AMX",  # (ADR)
    "Rogers Communications": "RCI",
    "Telus": "TU",
    "Lumen Technologies": "LUMN",
    "Charter Communications": "CHTR",
    "Comcast": "CMCSA",
    "Millicom": "TIGO",
    "Cable One": "CABO",
    # 設備與測試量測
    "Nokia": "NOK",
    "Ericsson": "ERIC",
    "Keysight": "KEYS",
    "Viavi": "VIAV",
    "Qualcomm": "QCOM",
    "CommScope": "COMM",
    "Cisco": "CSCO",
    "Arista Networks": "ANET",
    "Motorola Solutions": "MSI",
    "Zebra Technologies": "ZBRA",
    "Ubiquiti": "UI",
    "Calix": "CALX",
    "Adtran": "ADTN",
    "Clearfield": "CLFD",
    "Netgear": "NTGR",
    # 光通訊與材料
    "Corning": "GLW",
    "Ciena": "CIEN",
    "Lumentum": "LITE",
    "Coherent": "COHR",
    "Fabrinet": "FN",
    "Marvell": "MRVL",
    "Broadcom": "AVGO",
    "Analog Devices": "ADI",
    "Skyworks": "SWKS",
    "Qorvo": "QRVO",
    "Amphenol": "APH",
    # 衛星
    "AST SpaceMobile": "ASTS",
    "EchoStar": "SATS",
    "Viasat": "VSAT",
    "Iridium": "IRDM",
    "Globalstar": "GSAT",
    # 鐵塔、機房與工程
    "American Tower": "AMT",
    "Crown Castle": "CCI",
    "SBA Communications": "SBAC",
    "Equinix": "EQIX",
    "Digital Realty": "DLR",
    "DigitalBridge": "DBRG",
    "Iron Mountain": "IRM",
    "Cogent Communications": "CCOI",
    "MasTec": "MTZ",
    "Dycom": "DY",
    "Shenandoah Telecommunications": "SHEN",
}


def _compile(name: str) -> re.Pattern:
    """完整字詞比對：Ciencia 不會命中 Ciena，T-Mobile 不會命中 T。"""
    return re.compile(
        r"(?<![a-z0-9])" + re.escape(name.lower()) + r"(?![a-z0-9])"
    )


_PATTERNS = [(_compile(name), ticker) for name, ticker in TICKER_MAP.items()]


def find_companies(text: str) -> list:
    """依文中首次出現的順序回傳代號，不重複；找不到回傳空清單。"""
    if not text:
        return []
    lowered = text.lower()
    hits = []
    for pattern, ticker in _PATTERNS:
        match = pattern.search(lowered)
        if match:
            hits.append((match.start(), ticker))
    hits.sort(key=lambda hit: hit[0])

    found = []
    for _, ticker in hits:
        if ticker not in found:
            found.append(ticker)
    return found
