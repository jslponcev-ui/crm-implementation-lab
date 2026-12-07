"""Local CRM routing simulation; no messages sent or external accounts used."""
import json
import sqlite3
import sys

STAGES = {"new":{"qualified","closed_lost"},"qualified":{"proposal","closed_lost"},"proposal":{"closed_won","closed_lost"},"closed_won":set(),"closed_lost":set()}

def init(db):
    db.execute("CREATE TABLE IF NOT EXISTS leads (email TEXT PRIMARY KEY, name TEXT NOT NULL, owner TEXT NOT NULL, stage TEXT NOT NULL)")
    db.commit()

def intake(db, email, name, source):
    init(db)
    email, name = email.strip().lower(), name.strip()
    if email.count("@") != 1 or not all(email.split("@")) or any(c.isspace() for c in email) or not name:
        raise ValueError("invalid lead")
    owner = {"web":"inbound","referral":"partnerships"}.get(source,"review")
    with db:
        cur = db.execute("INSERT OR IGNORE INTO leads VALUES (?, ?, ?, 'new')", (email,name,owner))
        created = cur.rowcount == 1
    record = db.execute("SELECT email,name,owner,stage FROM leads WHERE email=?", (email,)).fetchone()
    return dict(zip(("email","name","owner","stage"),record), created=created)

def advance(db, email, stage):
    init(db)
    email = email.strip().lower()
    with db:
        current = db.execute("SELECT stage FROM leads WHERE email=?", (email,)).fetchone()
        if not current or stage not in STAGES[current[0]]:
            raise ValueError("invalid stage transition")
        db.execute("UPDATE leads SET stage=? WHERE email=?", (stage,email))
    return stage

if __name__ == "__main__":
    with sqlite3.connect(":memory:") as db:
        events = [intake(db,"demo@example.com","Demo","web"),intake(db,"DEMO@example.com","Demo","referral")]
        advance(db,"demo@example.com","qualified")
        print(json.dumps({"intake":events,"current_stage":"qualified"},indent=2))
