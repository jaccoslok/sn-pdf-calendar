"""Registers the bundled Inter font family with ReportLab.

Importing this module registers the fonts once; the returned names are the
ReportLab font keys used with setFont() and stringWidth().
"""

from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

_FONT_DIR = Path(__file__).resolve().parent / "fonts"

FONT_REGULAR = "Inter"
FONT_MEDIUM = "Inter-Medium"
FONT_SEMIBOLD = "Inter-SemiBold"
FONT_BOLD = "Inter-Bold"

_registered = False


def register_fonts() -> None:
    """Register the Inter TTFs with ReportLab (idempotent)."""
    global _registered
    if _registered:
        return
    pdfmetrics.registerFont(TTFont(FONT_REGULAR, str(_FONT_DIR / "Inter-Regular.ttf")))
    pdfmetrics.registerFont(TTFont(FONT_MEDIUM, str(_FONT_DIR / "Inter-Medium.ttf")))
    pdfmetrics.registerFont(TTFont(FONT_SEMIBOLD, str(_FONT_DIR / "Inter-SemiBold.ttf")))
    pdfmetrics.registerFont(TTFont(FONT_BOLD, str(_FONT_DIR / "Inter-Bold.ttf")))
    _registered = True