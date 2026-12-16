import sqlite3
from pathlib import Path
from datetime import datetime

DB = Path.home() / "ZEUS" / "memory" / "zeus.db"
DB.parent.mkdir(parents=True, exist_ok=True)

def connect():
    db = sqlite3.connect(DB)
    db.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)
    return db

def add(category, content):
    with connect() as db:
        db.execute(
            "INSERT INTO memories(date, category, content) VALUES (?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), category, content)
        )
    print("Souvenir enregistré.")

def search(query):
    with connect() as db:
        rows = db.execute(
            "SELECT date, category, content FROM memories WHERE content LIKE ? OR category LIKE ? ORDER BY id DESC",
            (f"%{query}%", f"%{query}%")
        ).fetchall()
    for row in rows:
        print(f"[{row[0]}] {row[1]} : {row[2]}")
    if not rows:
        print("Aucun souvenir trouvé.")

if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3 and sys.argv[1] == "ajouter":
        add(sys.argv[2], " ".join(sys.argv[3:]))
    elif len(sys.argv) >= 3 and sys.argv[1] == "chercher":
        search(" ".join(sys.argv[2:]))
    else:
        print("Commandes : ajouter CATEGORIE TEXTE | chercher MOT")
