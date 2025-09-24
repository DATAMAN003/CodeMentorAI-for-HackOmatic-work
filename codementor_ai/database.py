"""
Database management for CodeMentor AI
"""

import sqlite3
import os
from datetime import datetime, timedelta
import random
from flask import current_app, g

def get_db():
    """Get database connection"""
    if 'db' not in g:
        database_path = current_app.config['DATABASE'].replace('sqlite:///', '')
        g.db = sqlite3.connect(database_path)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    """Close database connection"""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    """Initialize database with tables (idempotent) and seed demo data if empty."""
    db = get_db()

    # Create users table if not exists (store password hash in `password` column)
    db.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            role TEXT DEFAULT 'student',
            skill_level INTEGER DEFAULT 1,
            total_submissions INTEGER DEFAULT 0,
            success_rate REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create submissions table if not exists
    db.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            language TEXT NOT NULL,
            analysis TEXT,
            has_errors BOOLEAN DEFAULT 0,
            error_count INTEGER DEFAULT 0,
            hints_requested INTEGER DEFAULT 0,
            time_spent INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Create progress table if not exists
    db.execute('''
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date DATE NOT NULL,
            submissions_count INTEGER DEFAULT 0,
            errors_fixed INTEGER DEFAULT 0,
            hints_used INTEGER DEFAULT 0,
            time_spent INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users (id),
            UNIQUE(user_id, date)
        )
    ''')

    # Create error patterns table if not exists
    db.execute('''
        CREATE TABLE IF NOT EXISTS error_patterns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            error_type TEXT NOT NULL,
            error_message TEXT NOT NULL,
            language TEXT NOT NULL,
            frequency INTEGER DEFAULT 1,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Seed demo users only if there are no users yet
    existing_user = db.execute('SELECT id FROM users LIMIT 1').fetchone()
    if not existing_user:
        from werkzeug.security import generate_password_hash
        demo_users = [
            ('student@demo.com', 'demo123', 'Demo Student', 'student', 3, 15, 78.5),
            ('teacher@demo.com', 'demo123', 'Demo Teacher', 'teacher', 10, 0, 100.0),
            ('alice@demo.com', 'demo123', 'Alice Johnson', 'student', 4, 22, 85.2),
            ('bob@demo.com', 'demo123', 'Bob Smith', 'student', 2, 8, 62.5),
            ('carol@demo.com', 'demo123', 'Carol Davis', 'student', 5, 28, 91.3)
        ]
        for email, password, name, role, skill, submissions, success in demo_users:
            try:
                db.execute('''
                    INSERT INTO users 
                    (email, password, name, role, skill_level, total_submissions, success_rate, created_at, last_active) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    email, generate_password_hash(password), name, role, skill, submissions, success,
                    datetime.now() - timedelta(days=random.randint(1, 30)),
                    datetime.now() - timedelta(hours=random.randint(1, 48))
                ))
            except sqlite3.IntegrityError:
                pass

    # Seed sample error patterns if table empty
    existing_error = db.execute('SELECT id FROM error_patterns LIMIT 1').fetchone()
    if not existing_error:
        sample_errors = [
            ('SyntaxError', 'Missing colon after function definition', 'python', 45),
            ('SyntaxError', 'Mismatched parentheses', 'python', 38),
            ('IndentationError', 'Unexpected indent', 'python', 32),
            ('NameError', 'Variable not defined', 'python', 28),
            ('TypeError', 'Unsupported operand type', 'python', 22),
            ('SyntaxError', 'Missing semicolon', 'javascript', 18),
            ('ReferenceError', 'Variable is not defined', 'javascript', 15),
            ('SyntaxError', 'Missing closing brace', 'java', 12)
        ]
        for error_type, message, language, freq in sample_errors:
            try:
                db.execute('''
                    INSERT INTO error_patterns (error_type, error_message, language, frequency, last_seen)
                    VALUES (?, ?, ?, ?, ?)
                ''', (error_type, message, language, freq, datetime.now() - timedelta(hours=random.randint(1, 72))))
            except Exception:
                pass

    db.commit()
    print("✅ Database initialized (idempotent)")