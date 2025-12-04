import sqlite3
conn = sqlite3.connect('quiz.db')
cur = conn.cursor()
cur.execute("PRAGMA table_info(submissions);")
for row in cur.fetchall():
    print(row)
conn.close()
