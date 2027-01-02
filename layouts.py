"""Low-level drawing helpers shared by the page layouts.

Visual language: soft-modern, high-contrast for e-ink.
- Inter typography (bundled TTFs, registered via fonts.py)
- Rounded boxes with very light gray fills
- Thin, light-gray rules instead of heavy black strokes
"""

from reportlab.pdfbase.pdfmetrics import stringWidth

from fonts import FONT_BOLD, FONT_MEDIUM, FONT_REGULAR, register_fonts

register_fonts()

BLACK = (0, 0, 0)
WHITE = (1, 1, 1)
GRAY = (0.333, 0.333, 0.333)
LIGHT_GRAY = (0.53, 0.53, 0.53)

# Soft-modern palette: hairline rules and barely-there fills that stay
# legible on e-ink while looking refined on screen.
RULE_GRAY = (0.72, 0.72, 0.72)
FILL_GRAY = (0.945, 0.945, 0.945)
HEADER_FILL = (0.91, 0.91, 0.91)

CORNER_RADIUS = 5


def set_black(c, width=0.7):
    c.setFillColorRGB(*BLACK)
    c.setStrokeColorRGB(*RULE_GRAY)
    c.setLineWidth(width)


def set_gray(c, width=0.45):
    c.setStrokeColorRGB(*RULE_GRAY)
    c.setLineWidth(width)


def draw_text(c, text, x, y, size=9, bold=False):
    c.setFillColorRGB(*BLACK)
    c.setFont(FONT_BOLD if bold else FONT_REGULAR, size)
    c.drawString(x, y, text)


def draw_centered(c, text, x, y, size=9, bold=False):
    c.setFillColorRGB(*BLACK)
    c.setFont(FONT_BOLD if bold else FONT_REGULAR, size)
    c.drawCentredString(x, y, text)


def draw_box(c, x, y, w, h, fill=None, stroke=True, radius=CORNER_RADIUS,
             line_width=0.6):
    """Rounded rectangle with an optional light fill."""
    c.setStrokeColorRGB(*RULE_GRAY)
    c.setLineWidth(line_width)
    if fill is not None:
        c.setFillColorRGB(*fill)
    c.roundRect(x, y, w, h, radius, stroke=int(stroke),
                fill=int(fill is not None))


def fit_text(text, font, size, width):
    if stringWidth(text, font, size) <= width:
        return text
    while len(text) > 2 and stringWidth(text + "...", font, size) > width:
        text = text[:-1]
    return text + "..."
