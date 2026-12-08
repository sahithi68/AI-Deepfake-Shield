import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def generate_pdf_report(analysis_data, output_pdf_path):
    """
    Generates a professional forensic PDF report for an analyzed media file.
    Explicitly features:
    - Verdict: RISKY / NOT RISKY
    - AI Status: AI GENERATED MEDIA / AUTHENTIC MEDIA
    - Risk Score Percentage (0-100%)
    - Frames Analyzed & Faces Detected
    - SHA-256 evidence integrity digest
    """
    os.makedirs(os.path.dirname(output_pdf_path), exist_ok=True)
    
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0066ff'),
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=colors.HexColor('#0f172a'),
        spaceBefore=10,
        spaceAfter=5
    )

    body_style = ParagraphStyle(
        'BodyText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )

    bold_body = ParagraphStyle(
        'BoldBody',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    story = []

    # 1. Header & Title
    story.append(Paragraph("DEEPGUARD FORENSIC EVIDENCE REPORT", title_style))
    story.append(Paragraph(f"AI Digital Media Forensics • Evidence ID: <b>{analysis_data.get('evidence_id')}</b>", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#0066ff'), spaceAfter=12))

    # 2. Verdict & AI Status Callout Banner
    verdict = analysis_data.get('verdict_label', 'RISKY' if analysis_data.get('risk_score', 0) >= 50 else 'NOT RISKY')
    ai_status = analysis_data.get('ai_status_text', 'AI GENERATED MEDIA' if analysis_data.get('prediction') in ['MANIPULATED', 'SYNTHETIC'] else 'AUTHENTIC / HUMAN MEDIA')
    
    verdict_color = colors.HexColor('#ef4444') if verdict == 'RISKY' else colors.HexColor('#10b981')

    banner_data = [
        [
            Paragraph(f"<b>FINAL VERDICT:</b> <font color='{verdict_color.hexval()}'><b>{verdict}</b></font>", ParagraphStyle('VStyle', parent=body_style, fontName='Helvetica-Bold', fontSize=14, leading=16)),
            Paragraph(f"<b>AI STATUS:</b> <b>{ai_status}</b>", ParagraphStyle('AStyle', parent=body_style, fontName='Helvetica-Bold', fontSize=11, leading=14))
        ]
    ]
    t_banner = Table(banner_data, colWidths=[3.6*inch, 3.6*inch])
    t_banner.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('BOX', (0,0), (-1,-1), 1.5, verdict_color),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(t_banner)
    story.append(Spacer(1, 10))

    # 3. Executive Telemetry Summary Table
    story.append(Paragraph("1. Executive Forensic Metrics", heading_style))
    
    pred = analysis_data.get('prediction', 'UNKNOWN')
    conf = analysis_data.get('confidence', 0.0)
    risk_score = analysis_data.get('risk_score', 0)
    risk_level = analysis_data.get('risk_level', 'LOW')
    id_risk = analysis_data.get('identity_risk', 'LOW')
    face_cnt = analysis_data.get('face_count', 0)
    frames_cnt = analysis_data.get('frames_analyzed', 1)

    summary_table_data = [
        [
            Paragraph("<b>Risk Score %:</b>", body_style),
            Paragraph(f"<b>{risk_score}% Risk Score</b> ({risk_level})", body_style),
            Paragraph("<b>Prediction:</b>", body_style),
            Paragraph(f"<b>{pred}</b> ({conf:.1f}% Confidence)", body_style)
        ],
        [
            Paragraph("<b>Faces Detected:</b>", body_style),
            Paragraph(f"<b>{face_cnt} face(s)</b>", body_style),
            Paragraph("<b>Frames Analyzed:</b>", body_style),
            Paragraph(f"<b>{frames_cnt} frame(s)</b>", body_style)
        ],
        [
            Paragraph("<b>Identity Risk:</b>", body_style),
            Paragraph(f"<b>{id_risk}</b>", body_style),
            Paragraph("<b>Media Type:</b>", body_style),
            Paragraph(str(analysis_data.get('media_type', '')).upper(), body_style)
        ]
    ]

    t1 = Table(summary_table_data, colWidths=[1.4*inch, 2.2*inch, 1.4*inch, 2.2*inch])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f1f5f9')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t1)
    story.append(Spacer(1, 10))

    # 4. Media Metadata & SHA-256 Hash
    story.append(Paragraph("2. File Integrity & Cryptographic Metadata", heading_style))
    
    media_meta_data = [
        [Paragraph("<b>Filename:</b>", body_style), Paragraph(str(analysis_data.get('filename')), body_style)],
        [Paragraph("<b>File Size:</b>", body_style), Paragraph(str(analysis_data.get('file_size')), body_style)],
        [Paragraph("<b>Analysis Date:</b>", body_style), Paragraph(str(analysis_data.get('created_at', '')), body_style)],
        [Paragraph("<b>SHA-256 Digest:</b>", body_style), Paragraph(f"<code>{analysis_data.get('sha256')}</code>", body_style)]
    ]

    t2 = Table(media_meta_data, colWidths=[1.8*inch, 5.4*inch])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#f8fafc')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t2)
    story.append(Spacer(1, 10))

    # 5. Forensic Signals
    story.append(Paragraph("3. Forensic Signal Observations", heading_style))
    signals = analysis_data.get('signals', [])
    
    sig_table_data = [[Paragraph("<b>Signal Name</b>", bold_body), Paragraph("<b>Observation Details</b>", bold_body), Paragraph("<b>Impact</b>", bold_body)]]
    for s in signals:
        impact_str = s.get('impact', 'INFO')
        imp_color = '#ef4444' if impact_str == 'HIGH' else ('#eab308' if impact_str == 'MEDIUM' else '#64748b')
        sig_table_data.append([
            Paragraph(str(s.get('name', '')), body_style),
            Paragraph(str(s.get('value', '')), body_style),
            Paragraph(f"<font color='{imp_color}'><b>{impact_str}</b></font>", body_style)
        ])

    t3 = Table(sig_table_data, colWidths=[2.2*inch, 4.0*inch, 1.0*inch])
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e2e8f0')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t3)
    story.append(Spacer(1, 12))

    # 6. Action Plan
    story.append(Paragraph("4. Recommended Security Actions", heading_style))
    recs = [
        "<b>• Preserve Original File:</b> Maintain bit-stream copy of uploaded media without re-encoding.",
        "<b>• Cryptographic Chain of Custody:</b> Record SHA-256 hash (<code>" + str(analysis_data.get('sha256')) + "</code>) in compliance registers.",
        "<b>• Prevent Redistribution:</b> Do not re-share or forward suspected manipulated identity content.",
        "<b>• Cybercrime Assistance:</b> Submit this report to relevant platform security teams or law enforcement."
    ]

    for rec in recs:
        story.append(Paragraph(rec, body_style))
        story.append(Spacer(1, 3))

    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceAfter=8))
    story.append(Paragraph("DeepGuard Forensic Engine • Digital Media Evidence Certificate", ParagraphStyle('Footer', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=8, textColor=colors.HexColor('#94a3b8'))))

    doc.build(story)
    return output_pdf_path
