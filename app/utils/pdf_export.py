from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image
from io import BytesIO
import base64
from datetime import datetime


def generate_analysis_pdf(idea: str, analysis: str, bmc=None, brand=None, financials=None, chart_image=None) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    stories = []
    styles = getSampleStyleSheet()

    # Define Custom Styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=24,
        textColor="#d95b43",
        spaceAfter=12,
        alignment=1
    )

    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=18,
        textColor="#2f4858",
        spaceBefore=12,
        spaceAfter=12
    )

    # 1. Title & Executive Summary
    stories.append(Paragraph("Startup Strategy Report", title_style))
    stories.append(Spacer(1, 0.4 * inch))
    stories.append(Paragraph(f"Project: {idea}", styles["Heading2"]))
    stories.append(Spacer(1, 0.2 * inch))

    # 2. Main Analysis
    stories.append(Paragraph("Strategic Analysis", section_style))
    stories.append(Paragraph(analysis.replace('\n', '<br/>'), styles["Normal"]))
    stories.append(PageBreak())

    # 3. Business Model Canvas (BMC)
    if bmc:
        stories.append(Paragraph("Business Model Canvas", section_style))
        for key, vals in bmc.items():
            label = key.replace('_', ' ').title()
            stories.append(Paragraph(f"<b>{label}:</b>", styles["Normal"]))
            if isinstance(vals, list):
                for v in vals:
                    stories.append(Paragraph(f"• {v}", styles["Normal"]))
            else:
                stories.append(Paragraph(f"• {vals}", styles["Normal"]))
            stories.append(Spacer(1, 0.1 * inch))

    # 4. Brand Identity
    if brand:
        stories.append(Spacer(1, 0.3 * inch))
        stories.append(Paragraph("Brand Identity", section_style))
        names = ", ".join(brand.get('name_suggestions', []))
        stories.append(Paragraph(f"<b>Suggested Names:</b> {names}", styles["Normal"]))
        palette = ", ".join(brand.get('color_palette', []))
        stories.append(Paragraph(f"<b>Color Palette:</b> {palette}", styles["Normal"]))
        stories.append(Paragraph(f"<b>Logo Concept:</b> {brand.get('logo_concept', '')}", styles["Normal"]))

    # 5. Financial Projections
    if financials or chart_image:
        stories.append(PageBreak())
        stories.append(Paragraph("Financial Simulator Outlook", section_style))
        if chart_image:
            try:
                img_data = base64.b64decode(chart_image.split(",")[-1])
                img_buffer = BytesIO(img_data)
                img = Image(img_buffer, width=6*inch, height=3*inch)
                stories.append(img)
            except Exception as e:
                stories.append(Paragraph(f"Chart error: {e}", styles["Normal"]))
        
        if financials:
            stories.append(Spacer(1, 0.2 * inch))
            data = [["Month", "Revenue", "Expenses"]]
            for i in range(len(financials.get('months', []))):
                data.append([
                    financials['months'][i],
                    str(financials['revenue'][i]),
                    str(financials['expenses'][i])
                ])
            
            t = Table(data, colWidths=[2*inch, 2*inch, 2*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            stories.append(t)

    stories.append(Spacer(1, 0.5 * inch))
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    stories.append(Paragraph(f"Generated on: {timestamp}", styles["Normal"]))

    doc.build(stories)
    buffer.seek(0)
    return buffer


def generate_custom_report_pdf(title: str, sections: list[dict]) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    stories = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=22,
        textColor="#2f4858",
        spaceAfter=12,
    )

    stories.append(Paragraph(title, title_style))
    stories.append(Spacer(1, 0.2 * inch))

    for section in sections:
        heading = section.get("title", "Section")
        content = section.get("content", "")
        stories.append(Paragraph(heading, styles["Heading2"]))
        stories.append(Paragraph(content, styles["Normal"]))
        stories.append(Spacer(1, 0.2 * inch))

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    stories.append(Paragraph(f"Generated on: {timestamp}", styles["Normal"]))

    doc.build(stories)
    buffer.seek(0)
    return buffer
