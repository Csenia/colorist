import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


# ---------- Регистрация шрифта с кириллицей ----------
FONT_NAME = 'Helvetica'
FONT_BOLD = 'Helvetica-Bold'

# Возможные пути к шрифтам: сначала папка проекта, потом системные Windows, потом Linux
FONT_CANDIDATES = [
    # Папка проекта (если положите DejaVuSans.ttf рядом с кодом)
    ('fonts/DejaVuSans.ttf',       'fonts/DejaVuSans-Bold.ttf'),
    ('DejaVuSans.ttf',             'DejaVuSans-Bold.ttf'),
    # Windows: Arial и Calibri содержат кириллицу
    (r'C:\Windows\Fonts\arial.ttf',    r'C:\Windows\Fonts\arialbd.ttf'),
    (r'C:\Windows\Fonts\calibri.ttf',  r'C:\Windows\Fonts\calibrib.ttf'),
    (r'C:\Windows\Fonts\times.ttf',    r'C:\Windows\Fonts\timesbd.ttf'),
    # Linux
    ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
     '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
]

for regular_path, bold_path in FONT_CANDIDATES:
    if os.path.exists(regular_path) and os.path.exists(bold_path):
        try:
            pdfmetrics.registerFont(TTFont('ReportFont', regular_path))
            pdfmetrics.registerFont(TTFont('ReportFont-Bold', bold_path))
            FONT_NAME = 'ReportFont'
            FONT_BOLD = 'ReportFont-Bold'
            break
        except Exception:
            continue
print(f'>>> PDF font: {FONT_NAME} / {FONT_BOLD}', flush=True)
def _hex_to_color(hex_str):
    return HexColor(hex_str)


def _wrap_text(text, font, size, max_width):
    """Простой перенос строк по ширине."""
    words = text.split()
    lines, current = [], ''
    for w in words:
        test = (current + ' ' + w).strip()
        if pdfmetrics.stringWidth(test, font, size) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = w
    if current:
        lines.append(current)
    return lines


def generate_pdf(report, output_path):
    """
    report — словарь из render_report.
    output_path — куда сохранить PDF.
    """
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4

    margin = 18 * mm
    y = height - margin

    # ---------- Заголовок ----------
    c.setFont(FONT_BOLD, 20)
    c.setFillColor(black)
    c.drawString(margin, y, report['title'])
    y -= 10 * mm

    c.setFont(FONT_NAME, 11)
    c.setFillColor(HexColor('#555555'))
    c.drawString(margin, y, report['summary'])
    y -= 12 * mm

    # ---------- Текстовая часть ----------
    c.setFillColor(black)
    c.setFont(FONT_NAME, 10)
    text_width = width - 2 * margin

    for paragraph in report['text'].split('\n\n'):
        for line in _wrap_text(paragraph, FONT_NAME, 10, text_width):
            if y < margin + 20 * mm:
                c.showPage()
                y = height - margin
                c.setFont(FONT_NAME, 10)
                c.setFillColor(black)
            c.drawString(margin, y, line)
            y -= 5 * mm
        y -= 3 * mm

    # ---------- Палитры ----------
    def draw_palette(title, items, with_reason=False):
        nonlocal y
        if y < margin + 60 * mm:
            c.showPage()
            y = height - margin

        c.setFont(FONT_BOLD, 13)
        c.setFillColor(black)
        c.drawString(margin, y, title)
        y -= 8 * mm

        swatch_w = 40 * mm
        swatch_h = 22 * mm
        gap_x = 4 * mm
        label_h = 10 * mm          # запас под подпись (2 строки)
        row_h = swatch_h + label_h # высота одной "клетки" вместе с подписью
        cols = 3
        x0 = margin

        for i, item in enumerate(items):
            col = i % cols
            row = i // cols
            x = x0 + col * (swatch_w + gap_x)
            yy = y - row * row_h

            # перенос на новую страницу, если не помещается
            if yy - row_h < margin:
                c.showPage()
                y = height - margin
                row = 0
                yy = y
                c.setFont(FONT_BOLD, 13)
                c.setFillColor(black)
                c.drawString(margin, y, title + ' (продолжение)')
                yy = y - 8 * mm

            name = item[0]
            hex_val = item[1]
            reason = item[2] if with_reason and len(item) > 2 else None

            # квадратик
            c.setFillColor(_hex_to_color(hex_val))
            c.rect(x, yy - swatch_h, swatch_w, swatch_h, stroke=0, fill=1)

            # обводка
            c.setStrokeColor(HexColor('#DDDDDD'))
            c.setLineWidth(0.5)
            c.rect(x, yy - swatch_h, swatch_w, swatch_h, stroke=1, fill=0)

            # подпись в две строки под квадратиком
            c.setFillColor(black)
            c.setFont(FONT_NAME, 7)
            label = name
            if reason:
                label += f' — {reason}'
            label += f' {hex_val}'

            # переносим по ширине квадратика, максимум 2 строки
            lines = _wrap_text(label, FONT_NAME, 7, swatch_w)[:2]
            for k, line in enumerate(lines):
                c.drawString(x, yy - swatch_h - (k + 1) * 3.5 * mm, line)

        # сколько всего рядов заняли
        rows_used = (len(items) + cols - 1) // cols
        y -= rows_used * row_h + 6 * mm

    draw_palette('Рекомендованные цвета', report['recommended'])
    draw_palette('Нейтрали', report['neutrals'])
    draw_palette('Чего избегать', report['avoid'], with_reason=True)

    # ---------- Волосы / металлы / аксессуары ----------
    if y < margin + 40 * mm:
        c.showPage()
        y = height - margin

    c.setFont(FONT_BOLD, 13)
    c.drawString(margin, y, 'Волосы, металлы и аксессуары')
    y -= 8 * mm

    c.setFont(FONT_NAME, 10)
    extra_lines = [
        ('Идут волосы:', report['hair']['recommended']),
        ('Избегать волос:', report['hair']['avoid']),
        ('Металлы:', report['metals']),
        ('Аксессуары:', report['accessories']),
    ]
    for label, value in extra_lines:
        for line in _wrap_text(f"{label} {value}", FONT_NAME, 10, text_width):
            if y < margin + 10 * mm:
                c.showPage()
                y = height - margin
                c.setFont(FONT_NAME, 10)
            c.drawString(margin, y, line)
            y -= 5 * mm
        y -= 3 * mm

    c.save()
    return output_path