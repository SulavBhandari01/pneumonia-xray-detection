from io import BytesIO
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import qr as qrbarcode
from django.conf import settings


def _chip_color(label: str):
    lbl = (label or '').lower()
    if 'pneumonia' in lbl:
        return colors.Color(0.95, 0.25, 0.25)  # red-ish
    if 'tuberc' in lbl:
        return colors.Color(0.90, 0.55, 0.10)  # amber
    if 'normal' in lbl:
        return colors.Color(0.20, 0.65, 0.25)  # green
    return colors.Color(0.15, 0.40, 0.95)  # blue


def _draw_header(c: canvas.Canvas, width, height):
    # Brand header band
    c.setFillColorRGB(0.04, 0.36, 1.0)  # brand blue
    c.rect(0, height - 2.6 * cm, width, 2.6 * cm, stroke=0, fill=1)
    # Logo mark
    logo_path = getattr(settings, 'CLINIC_LOGO_PATH', '') or ''
    if logo_path:
        try:
            c.drawImage(logo_path, 1.3 * cm, height - 2.1 * cm, width=1.6 * cm, height=1.6 * cm, mask='auto', preserveAspectRatio=True)
        except Exception:
            c.setFillColor(colors.white)
            c.circle(1.8 * cm, height - 1.3 * cm, 0.5 * cm, stroke=0, fill=1)
    else:
        c.setFillColor(colors.white)
        c.circle(1.8 * cm, height - 1.3 * cm, 0.5 * cm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 16)
    clinic = getattr(settings, 'CLINIC_NAME', 'Detection Clinic')
    c.drawString(3.2 * cm, height - 1.35 * cm, f"{clinic} — Chest X-ray Report")
    c.setFont("Helvetica", 9)
    c.drawRightString(width - 1.5 * cm, height - 1.1 * cm, datetime.now().strftime("%d %b %Y, %H:%M"))


def _draw_footer(c: canvas.Canvas, width):
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.Color(0.35, 0.35, 0.38))
    website = getattr(settings, 'CLINIC_WEBSITE', 'example.com')
    c.drawString(1.5 * cm, 1.3 * cm, f"This AI-assisted report is for clinical support only.  {website}")
    c.drawRightString(width - 1.5 * cm, 1.3 * cm, f"Page {c.getPageNumber()}")


def generate_report_pdf(
    image_path: Path,
    predicted_label: str,
    probability: float,
    class_probs: dict | None = None,
    meta: dict | None = None,
) -> bytes:
    # Group for presentation only; retain the original model confidence.
    if predicted_label.strip().lower() == 'tuberculosis':
        predicted_label = 'Pneumonia'
    if class_probs:
        grouped = {}
        for label, value in class_probs.items():
            display_label = 'Pneumonia' if label.strip().lower() in ('pneumonia', 'tuberculosis') else label
            grouped[display_label] = grouped.get(display_label, 0.0) + value
        class_probs = grouped

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header
    _draw_header(c, width, height)

    # Result card
    c.setFillColor(colors.white)
    c.roundRect(1.5 * cm, height - 6.0 * cm, width - 3 * cm, 3.3 * cm, 10, stroke=0, fill=1)
    c.setStrokeColor(colors.Color(0.88, 0.9, 0.96))
    c.roundRect(1.5 * cm, height - 6.0 * cm, width - 3 * cm, 3.3 * cm, 10, stroke=1, fill=0)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(2 * cm, height - 3.9 * cm, "Result")

    # Status chip
    chip = _chip_color(predicted_label)
    c.setFillColor(chip)
    c.roundRect(width - 6.5 * cm, height - 4.9 * cm, 5 * cm, 1.2 * cm, 6, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(width - 4 * cm, height - 4.55 * cm, predicted_label.upper())

    # Probability bar
    bar_x = 2 * cm
    bar_y = height - 5.3 * cm
    bar_w = width - 10 * cm
    bar_h = 0.6 * cm
    c.setFillColor(colors.Color(0.90, 0.90, 0.95))
    c.roundRect(bar_x, bar_y, bar_w, bar_h, 3, stroke=0, fill=1)
    c.setFillColor(chip)
    c.roundRect(bar_x, bar_y, max(0.01, bar_w * max(0.0, min(1.0, probability))), bar_h, 3, stroke=0, fill=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 10)
    c.drawString(bar_x, bar_y - 0.4 * cm, f"Original model confidence: {probability:.1%}")

    # Metadata row
    if meta:
      c.setFont("Helvetica", 10)
      c.setFillColor(colors.Color(0.2, 0.2, 0.2))
      patient = meta.get('patient') if isinstance(meta, dict) else None
      rid = meta.get('report_id') if isinstance(meta, dict) else None
      when = meta.get('created_at') if isinstance(meta, dict) else None
      created_by = meta.get('created_by') if isinstance(meta, dict) else None
      model_ver = meta.get('model') if isinstance(meta, dict) else None
      c.drawString(2 * cm, height - 6.2 * cm, f"Patient: {patient or '—'}")
      c.drawString(8 * cm, height - 6.2 * cm, f"Report ID: {rid or '—'}")
      if when:
        c.drawRightString(width - 2 * cm, height - 6.2 * cm, str(when))
      # second metadata line
      y2 = height - 6.8 * cm
      if created_by:
        c.drawString(2 * cm, y2, f"Created by: {created_by}")
      if model_ver:
        c.drawRightString(width - 2 * cm, y2, f"Model: {model_ver}")

    # Class probabilities table (if available)
    if class_probs:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(2 * cm, height - 7.4 * cm, "Display category probabilities")
        # Bar lengths proportional to probability
        y = height - 8.0 * cm
        for k, v in sorted(class_probs.items(), key=lambda kv: kv[1], reverse=True):
            lbl = f"{k}: {v:.1%}"
            c.setFont("Helvetica", 10)
            c.setFillColor(colors.black)
            c.drawString(2 * cm, y, lbl)
            # mini bar
            bx = 8 * cm
            bw = (width - 9 * cm)
            c.setFillColor(colors.Color(0.85, 0.88, 0.95))
            c.roundRect(bx, y - 0.25 * cm, bw, 0.4 * cm, 2, stroke=0, fill=1)
            c.setFillColor(_chip_color(k))
            c.roundRect(bx, y - 0.25 * cm, max(0.01, bw * max(0.0, min(1.0, float(v)))), 0.4 * cm, 2, stroke=0, fill=1)
            y -= 0.7 * cm

    c.setFont("Helvetica", 9)
    c.setFillColor(colors.Color(0.35, 0.35, 0.38))
    for index, line in enumerate([
        "Display grouping: non-normal model outputs are shown as Pneumonia.",
        "This is not a retrained two-class model. Confidence is for the original prediction.",
        "Grouped probabilities describe display categories, not a new clinical diagnosis.",
    ]):
        c.drawString(2 * cm, height - (11 + index * 0.5) * cm, line)

    # Image panel
    img_top = height - 15 * cm
    try:
        img_w = width - 3 * cm
        img_h = 12 * cm
        c.setLineWidth(0.5)
        c.setFillColor(colors.white)
        c.roundRect(1.5 * cm, img_top - img_h, img_w, img_h, 10, stroke=1, fill=1)
        c.drawImage(str(image_path), 1.5 * cm + 0.3 * cm, img_top - img_h + 0.3 * cm,
                    width=img_w - 0.6 * cm, height=img_h - 0.6 * cm, preserveAspectRatio=True, mask='auto')
    except Exception:
        pass

    # Optional QR code with report id
    try:
        if meta and isinstance(meta, dict) and meta.get('report_id') is not None:
            qr = qrbarcode.QrCodeWidget(f"report:{meta.get('report_id')}")
            b = qr.getBounds()
            size = 2.2 * cm
            w = b[2] - b[0]
            h = b[3] - b[1]
            d = Drawing(size, size)
            d.add(qr)
            renderPDF.draw(d, c, width - 1.5 * cm - size, 1.8 * cm)
    except Exception:
        pass

    _draw_footer(c, width)

    c.showPage()
    c.save()
    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data
