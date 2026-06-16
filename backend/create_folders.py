from pathlib import Path

folders = [
    "data/processed",
    "outputs/reports",
    "outputs/rover_paths",
    "outputs/visualizations",
    "outputs/final_results"
]

for folder in folders:
    Path(folder).mkdir(parents=True, exist_ok=True)

print("Folders created successfully")