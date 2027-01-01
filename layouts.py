from reportlab.pdfbase.pdfmetrics import stringWidth


BLACK = (0, 0, 0)
WHITE = (1, 1, 1)
GRAY = (0.333, 0.333, 0.333)
LIGHT_GRAY = (0.53, 0.53, 0.53)


def set_black(c, width=0.7):
    c.setFillColorRGB(*BLACK)
    c.setStrokeColorRGB(*BLACK)
    c.setLineWidth(width)


def set_gray(c, width=0.45):
    c.setStrokeColorRGB(*LIGHT_GRAY)
    c.setLineWidth(width)


def draw_text(c, text, x, y, size=9, bold=False):
    c.setFillColorRGB(*BLACK)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.drawString(x, y, text)


def draw_centered(c, text, x, y, size=9, bold=False):
    c.setFillColorRGB(*BLACK)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.drawCentredString(x, y, text)


def fit_text(text, font, size, width):
    if stringWidth(text, font, size) <= width:
        return text
    while len(text) > 2 and stringWidth(text + "...", font, size) > width:
        text = text[:-1]
    return text + "..."
