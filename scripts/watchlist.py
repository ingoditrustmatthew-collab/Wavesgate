"""
Watchlist (you can edit this file directly). This is not investment advice; it is used for two things:
  1. News selection: stories that mention these companies are picked first (matching the news name)
  2. Price module: rolling 21-trading-day closing highs/lows per symbol, and the recent trend of telecom ETFs

Fields: symbol -> (news name or None, kind, section)
  kind: etf = exchange-traded fund / stock = listed company
D4d: the list is now telecom operators, equipment, test and measurement, towers and satellite.
"""
__version__ = "1.10.0"

WATCH: dict[str, tuple[str | None, str, str]] = {
    # Telecom ETFs
    "IYZ": (None, "etf", "Telecom ETFs"), "FIVG": (None, "etf", "Telecom ETFs"),
    # Operators
    "VZ": ("Verizon", "stock", "Operators"), "T": ("AT&T", "stock", "Operators"),
    "TMUS": ("T-Mobile", "stock", "Operators"), "CMCSA": ("Comcast", "stock", "Operators"),
    "CHTR": ("Charter Communications", "stock", "Operators"), "LUMN": ("Lumen Technologies", "stock", "Operators"),
    "VOD": ("Vodafone", "stock", "Operators"), "AMX": ("América Móvil", "stock", "Operators"),
    "TELFY": ("Telefónica", "stock", "Operators"),
    # Equipment and optical
    "NOK": ("Nokia", "stock", "Equipment and optical"), "ERIC": ("Ericsson", "stock", "Equipment and optical"),
    "CSCO": ("Cisco", "stock", "Equipment and optical"), "CIEN": ("Ciena", "stock", "Equipment and optical"),
    "GLW": ("Corning", "stock", "Equipment and optical"), "COHR": ("Coherent Corp", "stock", "Equipment and optical"),
    "LITE": ("Lumentum", "stock", "Equipment and optical"), "AAOI": ("Applied Optoelectronics", "stock", "Equipment and optical"),
    "QCOM": ("Qualcomm", "stock", "Equipment and optical"), "ADTN": ("Adtran", "stock", "Equipment and optical"),
    "CALX": ("Calix", "stock", "Equipment and optical"), "CLFD": ("Clearfield", "stock", "Equipment and optical"),
    "VISN": ("Vistance Networks", "stock", "Equipment and optical"),
    # Test and measurement
    "KEYS": ("Keysight", "stock", "Test and measurement"), "VIAV": ("Viavi", "stock", "Test and measurement"),
    # Towers and satellite
    "AMT": ("American Tower", "stock", "Towers and satellite"), "CCI": ("Crown Castle", "stock", "Towers and satellite"),
    "SBAC": ("SBA Communications", "stock", "Towers and satellite"), "ASTS": ("AST SpaceMobile", "stock", "Towers and satellite"),
    "IRDM": ("Iridium", "stock", "Towers and satellite"), "VSAT": ("Viasat", "stock", "Towers and satellite"),
}


# Spoken part: which ETFs represent each section (the rest stay in the transcript table). Order = speaking order.
LEAD = [("Telecom ETFs", ["IYZ", "FIVG"])]


def news_keywords() -> list[str]:
    """Company names used to prioritise news selection (deduplicated, order preserved)."""
    out: list[str] = []
    for name, _kind, _sec in WATCH.values():
        if name and name not in out:
            out.append(name)
    return out
