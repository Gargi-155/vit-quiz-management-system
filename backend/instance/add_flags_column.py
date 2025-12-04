import sqlite3

DB = 'quiz.db'

conn = sqlite3.connect(DB)
cur = conn.cursor()

# Check if column exists already
cur.execute("PRAGMA table_info(submissions);")
cols = [row[1] for row in cur.fetchall()]

if 'flags' in cols:
    print("Column 'flags' already exists — nothing to do.")
else:
    try:
        cur.execute("ALTER TABLE submissions ADD COLUMN flags TEXT DEFAULT '[]';")
        conn.commit()
        print("Column 'flags' added successfully.")
    except Exception as e:
        print("ERROR adding column:", e)

conn.close()
