import sqlite3

# Nama database
db_name = "task_tracker.db"

# Membuat koneksi ke database (akan membuat file jika belum ada)
conn = sqlite3.connect(db_name)
cursor = conn.cursor()

# Membuat tabel jika belum ada
cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        status TEXT NOT NULL,
        progress INTEGER NOT NULL CHECK(progress BETWEEN 0 AND 100),
        note TEXT
    )
""")

# Menyimpan perubahan dan menutup koneksi
conn.commit()
conn.close()

print(f"Database '{db_name}' dan tabel 'tasks' telah dibuat.")
