from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.styles import getSampleStyleSheet  # type: ignore[import-untyped]
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer  # type: ignore[import-untyped]

from app.services.reports import Report


def render(report: Report) -> bytes:
    output = BytesIO()
    styles = getSampleStyleSheet()
    styles["Heading2"].textColor = "#216458"
    story = [
        Paragraph("STRATUM / DECISION REPORT", styles["Heading2"]),
        Paragraph(escape(report.title), styles["Title"]),
        Paragraph(escape(report.subtitle), styles["Normal"]),
    ]
    for title, rows in report.sections.items():
        story.append(Paragraph(title, styles["Heading2"]))
        for row in rows:
            line = "   |   ".join(
                f"{x:,.4f}".rstrip("0").rstrip(".")
                if isinstance(x, float)
                else str(x)
                if x is not None
                else "N/A"
                for x in row
            )
            story.extend([Paragraph(escape(line), styles["BodyText"]), Spacer(1, 4)])
    SimpleDocTemplate(output, title="Stratum decision report").build(story)
    return output.getvalue()
