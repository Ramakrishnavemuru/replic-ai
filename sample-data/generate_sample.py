"""Generate the explicitly synthetic PDF used by the local demonstration."""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


DEST = Path(__file__).with_name("synthetic_iris_claim.pdf")


def main():
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Synthetic Iris Accuracy Claim Fixture", styles["Title"]),
        Spacer(1, 24),
        Paragraph("This document is a synthetic test fixture, not a scientific publication or a measured reference run.", styles["BodyText"]),
        Spacer(1, 12),
        Paragraph("The synthetic fixture reports that Logistic Regression achieves 95% accuracy on the Iris dataset.", styles["BodyText"]),
        Spacer(1, 12),
        Paragraph("The demonstration baseline uses the scikit-learn Iris dataset, a stratified 80/20 split, random seed 42, and LogisticRegression(max_iter=500). The 95% value above is invented for testing the verification workflow and must not be presented as experimental ground truth.", styles["BodyText"]),
    ]
    SimpleDocTemplate(str(DEST), pagesize=A4).build(story)
    print(DEST)


if __name__ == "__main__":
    main()
