from __future__ import annotations
import io
import os
from datetime import date

from fpdf import FPDF
from fpdf.enums import XPos, YPos

_FONT_DIR = os.path.join(os.path.dirname(__file__), "..", "static")
_DEJAVU_REGULAR = os.path.join(_FONT_DIR, "DejaVuSans.ttf")
_DEJAVU_BOLD = os.path.join(_FONT_DIR, "DejaVuSans-Bold.ttf")

_INSTITUTIONAL_HEADER = [
    "Concejo Deliberante",
    "Municipalidad de Paso de los Libres",
]


def _register_fonts(pdf: FPDF):
    if os.path.isfile(_DEJAVU_REGULAR):
        pdf.add_font("DejaVu", "", _DEJAVU_REGULAR)
        pdf.add_font("DejaVu", "B", _DEJAVU_BOLD)
        return True
    return False


def generate_pdf(rendered_text: str, document_type: str, identifier: str,
                 council_name: str = "", president_name: str = "",
                 secretary_name: str = "") -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=25)
    pdf.add_page()

    has_unicode_font = _register_fonts(pdf)
    if has_unicode_font:
        pdf.set_font("DejaVu", "B", 12)
    else:
        pdf.set_font("Helvetica", "B", 12)

    pdf.cell(0, 6, _INSTITUTIONAL_HEADER[0], new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.cell(0, 6, _INSTITUTIONAL_HEADER[1], new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.ln(5)

    if has_unicode_font:
        pdf.set_font("DejaVu", "", 10)
    else:
        pdf.set_font("Helvetica", "", 10)

    for paragraph in rendered_text.split("\n"):
        clean = paragraph.strip()
        if not clean:
            pdf.ln(3)
            continue
        pdf.multi_cell(0, 5, clean)
        pdf.ln(1)

    pdf.ln(8)

    city = "Paso de los Libres"
    today_str = date.today().strftime("%d de %B de %Y")
    months = {
        "January": "enero", "February": "febrero", "March": "marzo",
        "April": "abril", "May": "mayo", "June": "junio",
        "July": "julio", "August": "agosto", "September": "septiembre",
        "October": "octubre", "November": "noviembre", "December": "diciembre",
    }
    for en, es in months.items():
        today_str = today_str.replace(en, es)

    if has_unicode_font:
        pdf.set_font("DejaVu", "", 10)
    pdf.cell(0, 6, f"{city}, {today_str}", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")
    pdf.ln(12)

    sig_width = 60
    left_x = pdf.get_x()
    center = pdf.w / 2

    if has_unicode_font:
        pdf.set_font("DejaVu", "", 9)
    else:
        pdf.set_font("Helvetica", "", 9)

    pdf.set_x(center - sig_width - 5)
    pdf.cell(sig_width, 1, "", new_x=XPos.RIGHT, new_y=YPos.TOP, border="T")
    pdf.set_x(center + 5)
    pdf.cell(sig_width, 1, "", new_x=XPos.RIGHT, new_y=YPos.NEXT, border="T")

    pdf.ln(3)
    pdf.set_x(center - sig_width - 5)
    name_p = president_name or "Presidente"
    pdf.cell(sig_width, 5, name_p, align="C")
    pdf.set_x(center + 5)
    name_s = secretary_name or "Secretario"
    pdf.cell(sig_width, 5, name_s, align="C")

    buf = io.BytesIO()
    pdf.output(buf)
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes
