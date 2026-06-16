from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

import os

os.makedirs("reports", exist_ok=True)

styles = getSampleStyleSheet()

def create_pdf(filename, title, content):
    doc = SimpleDocTemplate(filename)
    story = []

    story.append(Paragraph(title, styles["Title"]))
    story.append(Spacer(1, 12))

    for line in content:
        story.append(Paragraph(line, styles["Normal"]))
        story.append(Spacer(1, 8))

    doc.build(story)


# ---------------------------
# 1. FINAL REPORT
# ---------------------------
create_pdf(
    "reports/final_report.pdf",
    "Lunar AI Exploration System - Final Report",
    [
        "This system integrates AI-based ice detection, terrain analysis, and autonomous rover navigation.",
        "It uses machine learning models like Random Forest and XGBoost for subsurface prediction.",
        "GIS layers are used for spatial reasoning and hazard mapping.",
        "Path planning is handled using A* and Dijkstra algorithms."
    ]
)

# ---------------------------
# 2. METHODOLOGY REPORT
# ---------------------------
create_pdf(
    "reports/methodology.pdf",
    "System Methodology",
    [
        "Data Collection: Radar signals, terrain maps, and environmental parameters.",
        "Feature Engineering: Scaling and transformation of geospatial and sensor data.",
        "Model Training: Supervised ML models trained on labeled ice datasets.",
        "Spatial Analysis: GIS-based risk and energy modeling.",
        "Decision System: Multi-criteria scoring for landing and traversal."
    ]
)

# ---------------------------
# 3. ROVER PATH REPORT
# ---------------------------
create_pdf(
    "reports/rover_path_report.pdf",
    "Rover Path Planning Report",
    [
        "Path planning uses A* algorithm for optimal route selection.",
        "Dijkstra algorithm is used for global cost estimation.",
        "Energy cost is computed based on slope, distance, and terrain risk.",
        "Hazard detection filters unsafe nodes before traversal.",
        "Final path is smoothed for realistic rover movement."
    ]
)

# ---------------------------
# 4. LANDING SITE REPORT
# ---------------------------
create_pdf(
    "reports/landing_site_report.pdf",
    "Landing Site Selection Report",
    [
        "Landing sites are ranked using a multi-factor scoring system.",
        "Factors include ice probability, terrain safety, and solar exposure.",
        "GIS layers provide spatial distribution of candidate zones.",
        "Top scoring locations are selected for mission feasibility.",
        "AI model assists in probabilistic decision-making."
    ]
)

print("All reports generated successfully!")