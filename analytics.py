import pandas as pd
import plotly.express as px
from sklearn.ensemble import RandomForestRegressor
import numpy as np

class AnalyticsService:
    def __init__(self):
        self.performance_model = None
    
    def train_performance_model(self, student_data):
        """Train machine learning model for performance prediction"""
        try:
            # Sample training data - in production, this would come from database
            X = np.array([[85, 80, 15, 0, 180],  # attendance, prev_score, assessments, special_needs, days_enrolled
                         [90, 85, 20, 0, 365],
                         [70, 65, 10, 1, 90],
                         [95, 88, 18, 0, 270]])
            y = np.array([82, 87, 68, 90])  # current performance
            
            self.performance_model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.performance_model.fit(X, y)
            return True
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def predict_performance(self, student_features):
        """Predict student performance"""
        if self.performance_model is None:
            self.train_performance_model(None)
        
        try:
            features = np.array([student_features])
            prediction = self.performance_model.predict(features)[0]
            return max(0, min(100, prediction))
        except:
            return 75  # Fallback prediction
    
    def detect_attendance_anomalies(self, attendance_data):
        """Detect unusual attendance patterns"""
        if len(attendance_data) < 5:
            return [False] * len(attendance_data)
        
        mean_attendance = np.mean(attendance_data)
        std_attendance = np.std(attendance_data)
        
        anomalies = []
        for attendance in attendance_data:
            is_anomaly = abs(attendance - mean_attendance) > 2 * std_attendance
            anomalies.append(is_anomaly)
        
        return anomalies