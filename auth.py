import sqlite3
import hashlib
import streamlit as st
from datetime import datetime, timedelta
import jwt

class AuthenticationService:
    def __init__(self):
        self.conn = sqlite3.connect('asili_ssms.db', check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        self.conn.commit()
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate_user(self, email, password, role):
        cursor = self.conn.cursor()
        password_hash = self.hash_password(password)
        
        cursor.execute(
            'SELECT id, first_name, last_name, role FROM users WHERE email = ? AND password_hash = ? AND role = ? AND is_active = TRUE',
            (email, password_hash, role)
        )
        user = cursor.fetchone()
        
        if user:
            return {
                'id': user[0],
                'name': f"{user[1]} {user[2]}",
                'role': user[3]
            }
        return None
    
    def register_user(self, first_name, last_name, email, password, role, phone=None):
        try:
            cursor = self.conn.cursor()
            password_hash = self.hash_password(password)
            
            cursor.execute(
                'INSERT INTO users (first_name, last_name, email, password_hash, role, phone) VALUES (?, ?, ?, ?, ?, ?)',
                (first_name, last_name, email, password_hash, role, phone)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False