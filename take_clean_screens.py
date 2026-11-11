import os
import subprocess

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"
ASSETS_DIR = os.path.join(PROJECT_DIR, "report_assets")
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

pages = [
    ("http://127.0.0.1:5050/", "screen_landing.png"),
    ("http://127.0.0.1:5050/preview/dashboard", "screen_dashboard.png"),
    ("http://127.0.0.1:5050/preview/gap-analysis", "screen_gap_analysis.png"),
]

for url, fname in pages:
    out_file = os.path.join(ASSETS_DIR, fname)
    cmd = [
        EDGE_EXE,
        "--headless",
        "--no-sandbox",
        "--disable-gpu",
        "--window-size=1280,800",
        f"--screenshot={out_file}",
        url
    ]
    subprocess.run(cmd, check=True)
    print(f"Captured: {fname} ({os.path.getsize(out_file)} bytes)")

print("All target screenshots refreshed!")
