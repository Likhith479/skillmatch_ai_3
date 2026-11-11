import sqlite3

db_path = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3\skillmatch_ai.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

c.execute("UPDATE users SET full_name = 'Candidate', email = 'candidate@skillmatch.ai' WHERE id = 2")
c.execute("UPDATE users SET full_name = 'Candidate Profile', email = 'student@skillmatch.ai' WHERE id = 3")
conn.commit()

c.execute("SELECT id, email, full_name, role FROM users")
for row in c.fetchall():
    print(row)

conn.close()
print("Database users updated: All personal names removed.")
