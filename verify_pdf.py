import fitz

doc = fitz.open(r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3\SkillMatch_AI_Project_Synopsis.pdf")
print("=== PDF VERIFICATION REPORT ===")
print("Total pages:", len(doc))

likhith_found = False
for i, page in enumerate(doc):
    text = page.get_text()
    if "likhith" in text.lower():
        print(f"WARNING: Likhith found on page {i+1}!")
        likhith_found = True
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    footer_text = " | ".join(lines[-2:]) if len(lines) >= 2 else ""
    first_line = lines[0] if lines else ""
    print(f"Page {i+1}: Start = '{first_line[:40]}' | Footer = '{footer_text}'")

if not likhith_found:
    print("SUCCESS: Zero occurrences of Likhith across all 12 pages!")
