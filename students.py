import sqlite3
import pandas as pd

class StudentService:
    def __init__(self):
        self.conn = sqlite3.connect('asili_ssms.db', check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                admission_number TEXT UNIQUE,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                date_of_birth DATE,
                gender TEXT,
                grade_level TEXT,
                stream TEXT,
                special_needs TEXT,
                emergency_contact TEXT,
                enrollment_date DATE DEFAULT CURRENT_DATE,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                date DATE,
                status TEXT,
                remarks TEXT,
                FOREIGN KEY (student_id) REFERENCES students (id)
            )
        ''')
        self.conn.commit()
    
    def add_student(self, student_data):
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO students 
                (first_name, last_name, date_of_birth, gender, grade_level, stream, special_needs, emergency_contact)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                student_data['first_name'],
                student_data['last_name'],
                student_data['date_of_birth'],
                student_data['gender'],
                student_data['grade_level'],
                student_data['stream'],
                student_data['special_needs'],
                student_data['emergency_contact']
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error adding student: {e}")
            return False
    
    def get_all_students(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT admission_number, first_name, last_name, grade_level, stream, gender
            FROM students WHERE admission_number IS NOT NULL
        ''')
        return cursor.fetchall()