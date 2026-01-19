import mysql.connector
from mysql.connector import Error
from datetime import datetime

class Database:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = ""  # Default XAMPP password is empty
        self.database = "patient_flow_db"
        self.connection = None
    
    def connect(self):
        """Connect to MySQL database"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            if self.connection:
                print("✅ Successfully connected to database!")
                return True
        except Error as e:
            print(f"❌ Error connecting to database: {e}")
            return False
    
    def get_all_patients(self):
        """Get all patients from database"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM patients ORDER BY admission_datetime DESC")
        patients = cursor.fetchall()
        cursor.close()
        return patients
    
    def get_patient_by_id(self, patient_id):
        """Get specific patient by ID"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM patients WHERE id = %s", (patient_id,))
        patient = cursor.fetchone()
        cursor.close()
        return patient
    
    def add_patient(self, admission_datetime, department, age, gender, diagnosis):
        """Add new patient to database"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        query = """
        INSERT INTO patients (admission_datetime, department, age, gender, diagnosis, status)
        VALUES (%s, %s, %s, %s, %s, 'admitted')
        """
        cursor.execute(query, (admission_datetime, department, age, gender, diagnosis))
        self.connection.commit()
        patient_id = cursor.lastrowid
        cursor.close()
        return patient_id
    
    def get_hourly_admissions(self):
        """Get patient admissions grouped by hour"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor(dictionary=True)
        query = """
        SELECT 
            DATE_FORMAT(admission_datetime, '%Y-%m-%d %H:00:00') as hour,
            COUNT(*) as count,
            HOUR(admission_datetime) as hour_of_day,
            DAYOFWEEK(admission_datetime) as day_of_week
        FROM patients
        GROUP BY DATE_FORMAT(admission_datetime, '%Y-%m-%d %H:00:00')
        ORDER BY hour
        """
        cursor.execute(query)
        result = cursor.fetchall()
        cursor.close()
        return result
    
    def save_prediction(self, prediction_datetime, predicted_admissions, hour, day_of_week, month):
        """Save prediction to database"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        query = """
        INSERT INTO predictions 
        (prediction_datetime, predicted_admissions, hour_of_day, day_of_week, month)
        VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (prediction_datetime, predicted_admissions, hour, day_of_week, month))
        self.connection.commit()
        cursor.close()
    
    def get_recent_predictions(self, limit=10):
        """Get recent predictions"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor(dictionary=True)
        query = f"""
        SELECT * FROM predictions 
        ORDER BY prediction_datetime DESC 
        LIMIT {limit}
        """
        cursor.execute(query)
        predictions = cursor.fetchall()
        cursor.close()
        return predictions
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            print("Database connection closed")