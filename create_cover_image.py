import os
from PIL import Image, ImageDraw, ImageFont

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"
ASSETS_DIR = os.path.join(PROJECT_DIR, "report_assets")
DASHBOARD_IMG_PATH = os.path.join(ASSETS_DIR, "screen_dashboard.png")
OUTPUT_IMG_PATH = os.path.join(ASSETS_DIR, "cover_project_candidate.png")

def make_cover_image():
    # Canvas dimensions
    W, H = 1500, 1400
    canvas = Image.new("RGB", (W, H), color="#ffffff")
    draw = ImageDraw.Draw(canvas)

    # Fonts
    font_bold_lg = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 36)
    font_bold_md = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 26)
    font_bold_sm = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 20)
    font_reg_md = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 22)
    font_reg_sm = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 18)
    font_mono = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 16)

    # Outer decorative card border
    draw.rounded_rectangle([(30, 25), (W - 30, H - 25)], radius=18, fill="#f8fafc", outline="#cbd5e1", width=2)

    # Top Candidate Banner inside the image
    draw.rounded_rectangle([(55, 45), (W - 55, 145)], radius=12, fill="#0f172a")
    
    # Title & Candidate name in header
    draw.text((80, 58), "PROJECT DEVELOPED & IMPLEMENTED BY CANDIDATE", fill="#93c5fd", font=font_bold_sm)
    draw.text((80, 88), "LIKHITH N", fill="#ffffff", font=font_bold_lg)
    
    badge_text = "CSE BATCH 2026 • VTU"
    draw.text((W - 380, 72), badge_text, fill="#38bdf8", font=font_bold_md)
    draw.text((W - 380, 105), "Final Year Mini Project", fill="#94a3b8", font=font_reg_sm)

    # Browser Mockup Container
    browser_x1, browser_y1 = 55, 165
    browser_x2, browser_y2 = W - 55, 1010
    
    # Browser window chrome
    draw.rounded_rectangle([(browser_x1, browser_y1), (browser_x2, browser_y2)], radius=12, fill="#ffffff", outline="#94a3b8", width=2)
    # Browser top titlebar
    draw.rectangle([(browser_x1 + 2, browser_y1 + 2), (browser_x2 - 2, browser_y1 + 42)], fill="#e2e8f0")
    # Window controls (red, yellow, green dots)
    draw.ellipse([(browser_x1 + 18, browser_y1 + 14), (browser_x1 + 32, browser_y1 + 28)], fill="#ef4444")
    draw.ellipse([(browser_x1 + 40, browser_y1 + 14), (browser_x1 + 54, browser_y1 + 28)], fill="#f59e0b")
    draw.ellipse([(browser_x1 + 62, browser_y1 + 14), (browser_x1 + 76, browser_y1 + 28)], fill="#10b981")
    
    # Address bar
    draw.rounded_rectangle([(browser_x1 + 120, browser_y1 + 8), (browser_x2 - 120, browser_y1 + 34)], radius=6, fill="#ffffff", outline="#cbd5e1")
    draw.text((browser_x1 + 140, browser_y1 + 12), "http://localhost:5050/dashboard — Live Candidate Session (Likhith N)", fill="#475569", font=font_mono)

    # Insert live screenshot of student dashboard
    if os.path.exists(DASHBOARD_IMG_PATH):
        dash_img = Image.open(DASHBOARD_IMG_PATH)
        # Target area for screenshot
        target_w = browser_x2 - browser_x1 - 4
        target_h = browser_y2 - browser_y1 - 44
        dash_resized = dash_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        canvas.paste(dash_resized, (browser_x1 + 2, browser_y1 + 42))

    # Bottom Candidate Specification Card inside the image
    card_y1 = 1030
    card_y2 = H - 50
    draw.rounded_rectangle([(55, card_y1), (W - 55, card_y2)], radius=12, fill="#ffffff", outline="#cbd5e1", width=2)

    # Left column: Candidate details
    draw.text((85, card_y1 + 20), "Candidate Name:", fill="#64748b", font=font_bold_sm)
    draw.text((250, card_y1 + 18), "LIKHITH N", fill="#0f172a", font=font_bold_md)

    draw.text((85, card_y1 + 65), "Degree & Dept:", fill="#64748b", font=font_bold_sm)
    draw.text((250, card_y1 + 65), "B.E. Computer Science & Engineering (Batch 2026)", fill="#1e293b", font=font_reg_md)

    draw.text((85, card_y1 + 105), "Affiliation:", fill="#64748b", font=font_bold_sm)
    draw.text((250, card_y1 + 105), "Visvesvaraya Technological University (VTU)", fill="#1e293b", font=font_reg_md)

    draw.text((85, card_y1 + 145), "Live System:", fill="#64748b", font=font_bold_sm)
    draw.text((250, card_y1 + 145), "Fully Implemented Web Application (Python / Flask / Scikit-Learn)", fill="#166534", font=font_bold_sm)

    # Vertical divider line
    draw.line([(880, card_y1 + 20), (880, card_y2 - 20)], fill="#e2e8f0", width=2)

    # Right column: System highlights built by candidate
    draw.text((915, card_y1 + 20), "Project Implementation Highlights:", fill="#2563eb", font=font_bold_sm)
    
    highlights = [
        "• Resume Skills Extractor via PyMuPDF & NLP Terminology",
        "• Cosine Similarity & TF-IDF Scoring for 10 Career Roles",
        "• In-Memory Python Sandbox & SQLite Query Validator",
        "• 18 Verified Tech Companies (Flipkart, Swiggy, TCS, etc.)",
        "• 126 Authenticated Career Portals & Whitelist Verification"
    ]
    hy = card_y1 + 55
    for h in highlights:
        draw.text((915, hy), h, fill="#334155", font=font_reg_sm)
        hy += 26

    # Save output
    canvas.save(OUTPUT_IMG_PATH, quality=95)
    print(f"Generated {OUTPUT_IMG_PATH} ({os.path.getsize(OUTPUT_IMG_PATH)} bytes)")

if __name__ == "__main__":
    make_cover_image()
