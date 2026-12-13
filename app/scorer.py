from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import os
from datetime import datetime


def generate_score(conflicts, missing, clauses):
    total = len(clauses)
    conflict_count = len(conflicts)

    # Split missing into critical and optional
    critical_missing = [m for m in missing if m.get('severity') == 'critical']
    optional_missing = [m for m in missing if m.get('severity') == 'optional']

    critical_count = len(critical_missing)
    optional_count = len(optional_missing)
    missing_count = len(missing)
    clean = max(0, total - conflict_count)

    # Critical missing = 6 points deduction
    # Optional missing = 2 points deduction
    # Conflict = 8 points deduction
    deductions = (conflict_count * 8) + (critical_count * 6) + (optional_count * 2)
    score = max(0, 100 - deductions)

    if score >= 75:
        status = "Good"
        color = "green"
        message = "Safe to review further"
    elif score >= 50:
        status = "Needs Attention"
        color = "orange"
        message = "Review carefully before signing"
    else:
        status = "Poor"
        color = "red"
        message = "Do NOT sign without revision"

    return {
        'score': score,
        'status': status,
        'color': color,
        'message': message,
        'conflict_count': conflict_count,
        'missing_count': missing_count,
        'critical_missing_count': critical_count,
        'optional_missing_count': optional_count,
        'clean_count': clean,
        'total': total
    }


def generate_pdf_report(conflicts, missing, clauses, simplified, score_data, output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    dark = colors.HexColor("#1a237e")
    mid = colors.HexColor("#3949ab")
    light = colors.HexColor("#e8eaf6")
    green = colors.HexColor("#2e7d32")
    red = colors.HexColor("#c62828")
    orange = colors.HexColor("#e65100")
    gray = colors.HexColor("#757575")
    light_gray = colors.HexColor("#f5f5f5")

    story = []

    # Header
    header = Table([
        [Paragraph("SLIDS Report", ParagraphStyle('Title', fontSize=24,
            textColor=colors.white, fontName='Helvetica-Bold',
            alignment=TA_CENTER))],
        [Paragraph("Semantic Legal Inconsistency Detection System",
            ParagraphStyle('Sub', fontSize=11,
            textColor=colors.HexColor("#c5cae9"),
            fontName='Helvetica', alignment=TA_CENTER))],
        [Paragraph(f"Generated on {datetime.now().strftime('%d %B %Y at %I:%M %p')}",
            ParagraphStyle('Date', fontSize=9,
            textColor=colors.HexColor("#9fa8da"),
            fontName='Helvetica', alignment=TA_CENTER))]
    ], colWidths=[17*cm])
    header.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), dark),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('LEFTPADDING', (0,0), (-1,-1), 20),
    ]))
    story.append(header)
    story.append(Spacer(1, 16))

    # Score
    score = score_data['score']
    score_color = green if score >= 75 else orange if score >= 50 else red

    score_table = Table([
        [Paragraph(f"{score}/100", ParagraphStyle('Score', fontSize=40,
            textColor=score_color, fontName='Helvetica-Bold',
            alignment=TA_CENTER))],
        [Paragraph(f"{score_data['status']} — {score_data['message']}",
            ParagraphStyle('Msg', fontSize=12, textColor=gray,
            fontName='Helvetica', alignment=TA_CENTER))]
    ], colWidths=[17*cm])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), light_gray),
        ('TOPPADDING', (0,0), (-1,-1), 16),
        ('BOTTOMPADDING', (0,0), (-1,-1), 16),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#e0e0e0")),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 10))

    # Stats row
    stats = Table([[
        Paragraph(f"{score_data['total']}\nTotal Clauses",
            ParagraphStyle('S', fontSize=10, textColor=dark,
            fontName='Helvetica-Bold', alignment=TA_CENTER)),
        Paragraph(f"{score_data['conflict_count']}\nConflicts",
            ParagraphStyle('S', fontSize=10, textColor=red,
            fontName='Helvetica-Bold', alignment=TA_CENTER)),
        Paragraph(f"{score_data['critical_missing_count']}\nCritical Missing",
            ParagraphStyle('S', fontSize=10, textColor=red,
            fontName='Helvetica-Bold', alignment=TA_CENTER)),
        Paragraph(f"{score_data['optional_missing_count']}\nOptional Missing",
            ParagraphStyle('S', fontSize=10, textColor=orange,
            fontName='Helvetica-Bold', alignment=TA_CENTER)),
        Paragraph(f"{score_data['clean_count']}\nClean",
            ParagraphStyle('S', fontSize=10, textColor=green,
            fontName='Helvetica-Bold', alignment=TA_CENTER)),
    ]], colWidths=[3.4*cm, 3.4*cm, 3.4*cm, 3.4*cm, 3.4*cm])
    stats.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), light),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#c5cae9")),
        ('LINEAFTER', (0,0), (-2,-1), 0.5, colors.HexColor("#c5cae9")),
    ]))
    story.append(stats)
    story.append(Spacer(1, 16))

    # Conflicts section
    story.append(Paragraph("Conflicts Found", ParagraphStyle('Section',
        fontSize=13, textColor=dark, fontName='Helvetica-Bold',
        spaceBefore=14, spaceAfter=6)))
    story.append(HRFlowable(width="100%", thickness=1.5,
        color=mid, spaceAfter=8))

    if conflicts:
        for c in conflicts:
            conflict_table = Table([
                [Paragraph(
                    f"Clause {c['clause_a']} vs {c['clause_b']} — {c['confidence']}% confidence",
                    ParagraphStyle('CT', fontSize=10, textColor=red,
                    fontName='Helvetica-Bold'))],
                [Table([[
                    Paragraph(f"{c['clause_a']}\n{c['text_a']}",
                        ParagraphStyle('CB', fontSize=9,
                        textColor=colors.HexColor("#212121"),
                        fontName='Helvetica', leading=13)),
                    Paragraph(f"{c['clause_b']}\n{c['text_b']}",
                        ParagraphStyle('CB', fontSize=9,
                        textColor=colors.HexColor("#212121"),
                        fontName='Helvetica', leading=13)),
                ]], colWidths=[8*cm, 8*cm])],
                [Paragraph(f"Suggested Fix: {c['fix']}",
                    ParagraphStyle('Fix', fontSize=9, textColor=green,
                    fontName='Helvetica-Oblique', leading=13))],
            ], colWidths=[17*cm])
            conflict_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#fff5f5")),
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#ffebee")),
                ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#ef9a9a")),
                ('TOPPADDING', (0,0), (-1,-1), 8),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                ('LEFTPADDING', (0,0), (-1,-1), 10),
                ('RIGHTPADDING', (0,0), (-1,-1), 10),
            ]))
            story.append(conflict_table)
            story.append(Spacer(1, 8))
    else:
        story.append(Paragraph("No conflicts found in this document.",
            ParagraphStyle('Good', fontSize=10, textColor=green,
            fontName='Helvetica-Oblique')))

    story.append(Spacer(1, 10))

    # Missing clauses section
    story.append(Paragraph("Missing Clauses", ParagraphStyle('Section',
        fontSize=13, textColor=dark, fontName='Helvetica-Bold',
        spaceBefore=14, spaceAfter=6)))
    story.append(HRFlowable(width="100%", thickness=1.5,
        color=mid, spaceAfter=8))

    if missing:
        critical = [m for m in missing if m.get('severity') == 'critical']
        optional = [m for m in missing if m.get('severity') == 'optional']

        if critical:
            story.append(Paragraph("Critical — Must have in every legal document",
                ParagraphStyle('CritLabel', fontSize=10, textColor=red,
                fontName='Helvetica-Bold', spaceAfter=6)))
            for m in critical:
                missing_table = Table([[
                    Paragraph(f"  {m['message']}",
                        ParagraphStyle('MT', fontSize=10,
                        textColor=red, fontName='Helvetica', leading=14)),
                ]], colWidths=[17*cm])
                missing_table.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#fff5f5")),
                    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#ef9a9a")),
                    ('TOPPADDING', (0,0), (-1,-1), 8),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                    ('LEFTPADDING', (0,0), (-1,-1), 12),
                ]))
                story.append(missing_table)
                story.append(Spacer(1, 5))

        if optional:
            story.append(Spacer(1, 8))
            story.append(Paragraph("Optional — Recommended but not mandatory",
                ParagraphStyle('OptLabel', fontSize=10, textColor=orange,
                fontName='Helvetica-Bold', spaceAfter=6)))
            for m in optional:
                missing_table = Table([[
                    Paragraph(f"  {m['message']}",
                        ParagraphStyle('MT', fontSize=10,
                        textColor=orange, fontName='Helvetica', leading=14)),
                ]], colWidths=[17*cm])
                missing_table.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#fff8e1")),
                    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#ffe082")),
                    ('TOPPADDING', (0,0), (-1,-1), 8),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                    ('LEFTPADDING', (0,0), (-1,-1), 12),
                ]))
                story.append(missing_table)
                story.append(Spacer(1, 5))
    else:
        story.append(Paragraph("No missing clauses detected.",
            ParagraphStyle('Good', fontSize=10, textColor=green,
            fontName='Helvetica-Oblique')))

    story.append(Spacer(1, 10))

    # Clause by clause
    story.append(Paragraph("Clause by Clause Analysis",
        ParagraphStyle('Section', fontSize=13, textColor=dark,
        fontName='Helvetica-Bold', spaceBefore=14, spaceAfter=6)))
    story.append(HRFlowable(width="100%", thickness=1.5,
        color=mid, spaceAfter=8))

    for i, (clause, simple) in enumerate(zip(clauses, simplified)):
        clause_table = Table([
            [Paragraph(f"Clause {i+1}",
                ParagraphStyle('CN', fontSize=9, textColor=colors.white,
                fontName='Helvetica-Bold', alignment=TA_CENTER)),
             Paragraph("Original", ParagraphStyle('CL', fontSize=8,
                textColor=gray, fontName='Helvetica-Bold')),
             Paragraph("Simplified", ParagraphStyle('CL', fontSize=8,
                textColor=gray, fontName='Helvetica-Bold'))],
            [Paragraph("", ParagraphStyle('E', fontSize=9)),
             Paragraph(clause[:300] + "..." if len(clause) > 300 else clause,
                ParagraphStyle('CT', fontSize=9,
                textColor=colors.HexColor("#212121"),
                fontName='Helvetica', leading=13)),
             Paragraph(simple[:300] + "..." if len(simple) > 300 else simple,
                ParagraphStyle('CT', fontSize=9,
                textColor=colors.HexColor("#212121"),
                fontName='Helvetica', leading=13))],
        ], colWidths=[1.5*cm, 7.75*cm, 7.75*cm])
        clause_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (0,-1), mid),
            ('BACKGROUND', (1,0), (-1,0), light),
            ('BACKGROUND', (1,1), (-1,-1), colors.white),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#e0e0e0")),
            ('LINEAFTER', (0,0), (0,-1), 0.5, colors.HexColor("#c5cae9")),
            ('LINEAFTER', (1,0), (1,-1), 0.5, colors.HexColor("#e0e0e0")),
            ('TOPPADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        story.append(clause_table)
        story.append(Spacer(1, 6))

    # Footer
    story.append(Spacer(1, 16))
    footer = Table([[
        Paragraph(
            "SLIDS — Semantic Legal Inconsistency Detection System | MCA Final Year Project",
            ParagraphStyle('Footer', fontSize=8, textColor=colors.white,
            fontName='Helvetica', alignment=TA_CENTER))
    ]], colWidths=[17*cm])
    footer.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), dark),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(footer)

    doc.build(story)
    return output_path