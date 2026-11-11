import os
import sys
import base64
import subprocess
import fitz # PyMuPDF

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"
ASSETS_DIR = os.path.join(PROJECT_DIR, "report_assets")
TEMPLATE_PATH = os.path.join(PROJECT_DIR, "synopsis_report_template.html")
HTML_PATH = os.path.join(PROJECT_DIR, "synopsis_report.html")
PDF_PATH = os.path.join(PROJECT_DIR, "SkillMatch_AI_Project_Synopsis.pdf")
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

def load_base64_images():
    images = {}
    mapping = {
        "{{IMAGE_COVER_PROJECT}}": "cover_project_candidate.png",
        "{{IMAGE_LANDING}}": "screen_landing.png",
        "{{IMAGE_LOGIN}}": "screen_login.png",
        "{{IMAGE_DASHBOARD}}": "screen_dashboard.png",
        "{{IMAGE_COMPANIES}}": "screen_companies.png",
        "{{IMAGE_COMPANY_DETAIL}}": "screen_company_detail.png",
        "{{IMAGE_GAP_ANALYSIS}}": "screen_gap_analysis.png",
        "{{IMAGE_ROADMAP}}": "screen_roadmap.png",
        "{{IMAGE_ADMIN}}": "screen_admin.png"
    }
    for placeholder, fname in mapping.items():
        p = os.path.join(ASSETS_DIR, fname)
        if os.path.exists(p):
            with open(p, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
                images[placeholder] = f"data:image/png;base64,{b64}"
                print(f"Loaded {fname} ({os.path.getsize(p)} bytes)")
        else:
            print(f"Warning: {fname} missing")
            images[placeholder] = ""
    return images

def main():
    print("Reading HTML template...")
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        template_text = f.read()

    print("Embedding base64 screenshots into HTML...")
    imgs = load_base64_images()
    for placeholder, b64_str in imgs.items():
        template_text = template_text.replace(placeholder, b64_str)

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(template_text)
    print(f"Self-contained HTML report written: {HTML_PATH} ({os.path.getsize(HTML_PATH) / 1024:.1f} KB)")

    print(f"Compiling PDF via Headless Edge...")
    cmd = [
        EDGE_EXE,
        "--headless",
        "--no-sandbox",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        f"file:///{HTML_PATH.replace(os.sep, '/')}"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("Edge error:", res.stderr)

    if os.path.exists(PDF_PATH):
        doc = fitz.open(PDF_PATH)
        print("\n" + "="*70)
        print(f"SUCCESS: SkillMatch AI Project Synopsis PDF Generated!")
        print(f"Path: {PDF_PATH}")
        print(f"Total Page Count: {doc.page_count} pages")
        print(f"File Size: {os.path.getsize(PDF_PATH) / 1024:.2f} KB")
        print("="*70)
        doc.close()
    else:
        print("Error: PDF was not generated.")

if __name__ == "__main__":
    main()
