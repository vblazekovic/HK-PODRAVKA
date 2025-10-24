
import sqlite3
from pathlib import Path

DB_PATH = Path("hkp.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    # Club info
    cur.execute("""
    CREATE TABLE IF NOT EXISTS club (
        id INTEGER PRIMARY KEY CHECK (id=1),
        name TEXT, street TEXT, city TEXT, postal TEXT, iban TEXT,
        president TEXT, secretary TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS board_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT, full_name TEXT, phone TEXT, email TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS supervisory_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT, phone TEXT, email TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS club_docs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, filename TEXT, uploaded_at TEXT
    )
    """)

    # Members
    cur.execute("""
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT, dob TEXT, gender TEXT, oib TEXT,
        residence TEXT, email_athlete TEXT, email_parent TEXT,
        id_number TEXT, id_valid_until TEXT, id_issuer TEXT,
        passport_number TEXT, passport_valid_until TEXT, passport_issuer TEXT,
        is_competitor INTEGER DEFAULT 0, is_veteran INTEGER DEFAULT 0,
        group_name TEXT,
        consent_file TEXT, medical_file TEXT, medical_valid_until TEXT,
        active INTEGER DEFAULT 1
    )
    """)

    # Competitions & Results
    cur.execute("""
    CREATE TABLE IF NOT EXISTS competitions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kind TEXT, custom_kind TEXT,
        date_from TEXT, date_to TEXT,
        place TEXT, style TEXT, age_group TEXT,
        country TEXT, country_code TEXT,
        team_rank INTEGER, club_participants INTEGER,
        total_participants INTEGER, total_clubs INTEGER, total_countries INTEGER,
        coaches TEXT, notes TEXT, gallery TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        competition_id INTEGER,
        member_id INTEGER,
        category TEXT, style TEXT,
        bouts_total INTEGER, wins INTEGER, losses INTEGER,
        placement INTEGER,
        notes TEXT,
        wins_detail TEXT, losses_detail TEXT,
        FOREIGN KEY(competition_id) REFERENCES competitions(id) ON DELETE CASCADE
    )
    """)

    # Groups
    cur.execute("""
    CREATE TABLE IF NOT EXISTS groups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE
    )
    """)

    # Attendance
    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, coach TEXT, group_name TEXT, time_from TEXT, time_to TEXT, place TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER, member_id INTEGER, present INTEGER DEFAULT 0,
        FOREIGN KEY(session_id) REFERENCES attendance_sessions(id) ON DELETE CASCADE
    )
    """)

    # Notices
    cur.execute("""
    CREATE TABLE IF NOT EXISTS notices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT, subject TEXT, body TEXT, recipients TEXT
    )
    """)

    conn.commit()
    conn.close()
