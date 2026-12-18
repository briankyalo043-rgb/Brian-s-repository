import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, Spacer

out = sys.argv[1]
styles = getSampleStyleSheet()
doc = SimpleDocTemplate(out, pagesize=A4, title="MarkItDown smoke test")
story = [
    Paragraph("Quarterly Mortality Report", styles["Title"]),
    Paragraph("This is a short test document for the MarkItDown CLI.", styles["Normal"]),
    Spacer(1, 12),
    Paragraph("Key figures", styles["Heading2"]),
    Table([["Age band", "qx", "Deaths"], ["30-39", "0.0012", "14"], ["40-49", "0.0031", "37"]]),
    Spacer(1, 12),
    Paragraph("Contact: test@example.com. Visit https://example.com for more.", styles["Normal"]),
]
doc.build(story)
print("wrote", out)
