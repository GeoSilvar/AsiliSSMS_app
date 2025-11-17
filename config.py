import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL', 'sqlite:///asili_ssms.db')
        self.secret_key = os.getenv('SECRET_KEY', 'asili-ssms-secret-key-2024')
        self.mpesa_consumer_key = os.getenv('MPESA_CONSUMER_KEY', '')
        self.mpesa_consumer_secret = os.getenv('MPESA_CONSUMER_SECRET', '')