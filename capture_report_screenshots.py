import os
import sys
import time
import subprocess
import urllib.request

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"
ASSETS_DIR = os.path.join(PROJECT_DIR, "report_assets")
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PYTHON_EXE = os.path.join(PROJECT_DIR, "venv", "Scripts", "python.exe")
RUN_PY = os.path.join(PROJECT_DIR, "run.py")

os.makedirs(ASSETS_DIR, exist_ok=True)

def wait_for_server(url="http://127.0.0.1:5050/api/health", max_tries=20):
    for i in range(max_tries):
        try:
            r = urllib.request.urlopen(url, timeout=1.5)
            if r.getcode() == 200:
                print("Server is ready!")
                return True
        except Exception:
            time.sleep(1)
    return False

def take_screenshot(url, output_path, width=1280, height=800):
    cmd = [
        EDGE_EXE,
        "--headless",
        "--no-sandbox",
        "--disable-gpu",
        f"--window-size={width},{height}",
        f"--screenshot={output_path}",
        url
    ]
    subprocess.run(cmd, check=True)
    print(f"Captured: {os.path.basename(output_path)} ({os.path.getsize(output_path)} bytes)")

def main():
    print("Starting Flask server for report asset generation...")
    proc = subprocess.Popen([PYTHON_EXE, RUN_PY], cwd=PROJECT_DIR)
    
    try:
        if not wait_for_server():
            print("Failed to start Flask server.")
            return

        pages = [
            ("http://127.0.0.1:5050/", "screen_landing.png"),
            ("http://127.0.0.1:5050/auth/login", "screen_login.png"),
            ("http://127.0.0.1:5050/preview/dashboard", "screen_dashboard.png"),
            ("http://127.0.0.1:5050/companies", "screen_companies.png"),
            ("http://127.0.0.1:5050/companies/11", "screen_company_detail.png"),
            ("http://127.0.0.1:5050/preview/gap-analysis", "screen_gap_analysis.png"),
            ("http://127.0.0.1:5050/preview/roadmap", "screen_roadmap.png"),
            ("http://127.0.0.1:5050/preview/admin", "screen_admin.png"),
        ]

        for url, fname in pages:
            out_file = os.path.join(ASSETS_DIR, fname)
            print(f"Capturing {url} -> {fname}...")
            take_screenshot(url, out_file)
            time.sleep(1.5)

        print("\nAll website screenshots successfully captured into report_assets!")
    finally:
        proc.terminate()
        proc.wait()

if __name__ == "__main__":
    main()
