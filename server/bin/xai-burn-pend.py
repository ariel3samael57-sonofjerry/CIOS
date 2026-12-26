import sqlite3
c = sqlite3.connect("/root/cios/queue/queue.db")
print(c.execute("SELECT COUNT(*) FROM jobs WHERE state='pending'").fetchone()[0])
