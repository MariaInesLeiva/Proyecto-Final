# -*- coding: utf-8 -*-
"""Generación de reportes PDF con ReportLab."""
from __future__ import annotations
from io import BytesIO
from typing import List, Optional
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, ListFlowable, ListItem
from reportlab.lib import utils

def _img_from_bytes(img_bytes: bytes, max_w: float) -> Image:
    bio = BytesIO(img_bytes)
    img = utils.ImageReader(bio)
    iw, ih = img.getSize()
    scale = min(max_w / float(iw), 1.0)
    im = Image(bio, width=iw * scale, height=ih * scale)
    return im

def generar_pdf(gramatica_texto: str, tipo: str, explicacion: List[str], png_bytes: Optional[bytes]) -> bytes:
    buff = BytesIO()
    doc = SimpleDocTemplate(buff, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Chomsky Classifier AI – Reporte de Análisis", styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"<b>Tipo detectado:</b> {tipo}", styles["Heading2"]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>Gramática analizada</b>", styles["Heading3"]))
    story.append(Paragraph(f"<pre>{gramatica_texto.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')}</pre>", styles["Code"]))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Explicación</b>", styles["Heading3"]))
    bullets = [ListItem(Paragraph(x, styles["BodyText"])) for x in explicacion]
    story.append(ListFlowable(bullets, bulletType='bullet'))
    story.append(Spacer(1, 12))

    if png_bytes:
        story.append(Paragraph("<b>Diagrama</b>", styles["Heading3"]))
        story.append(_img_from_bytes(png_bytes, max_w=15*cm))

    doc.build(story)
    return buff.getvalue()
