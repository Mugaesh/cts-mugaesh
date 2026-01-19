import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import mysql.connector
from datetime import datetime, timedelta

class PatientFlowModel:
    def __init__(self):
        self.model = None
        self.feature_columns = ['hour_of_day', 'day_of_week', 'day_of_month', 'month', 'is_weekend']
        
    def load_data_from_db(self):
        """Load training data from database"""
        print("📊 Loading training data from database...")
        
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="patient_flow_db"
        )
        
        query = "SELECT * FROM hourly_stats ORDER BY date_hour"
        df = pd.read_sql(query, conn)
        conn.close()
        
        print(f"✅ Loaded {len(df)} records")
        return df
    
    def prepare_features(self, df):
        """Prepare features for training"""
        X = df[self.feature_columns]
        y = df['admissions_count']
        return X, y
    
    def train(self):
        """Train the machine learning model"""
        print("\n🤖 Training ML Model...\n")
        
        # Load data
        df = self.load_data_from_db()
        
        if len(df) < 100:
            print("❌ Not enough data to train! Need at least 100 records.")
            return False
        
        # Prepare features
        X, y = self.prepare_features(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        print(f"Training samples: {len(X_train)}")
        print(f"Testing samples: {len(X_test)}\n")
        
        # Train Random Forest model
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate
        train_pred = self.model.predict(X_train)
        test_pred = self.model.predict(X_test)
        
        train_mae = mean_absolute_error(y_train, train_pred)
        test_mae = mean_absolute_error(y_test, test_pred)
        test_r2 = r2_score(y_test, test_pred)
        
        print("📈 Model Performance:")
        print(f"   Training MAE: {train_mae:.2f}")
        print(f"   Testing MAE: {test_mae:.2f}")
        print(f"   R² Score: {test_r2:.2f}")
        print(f"   Accuracy: {max(0, test_r2 * 100):.1f}%\n")
        
        # Save model
        joblib.dump(self.model, '../data/patient_flow_model.pkl')
        print("✅ Model saved to data/patient_flow_model.pkl\n")
        
        return True
    
    def load_model(self):
        """Load trained model from file"""
        try:
            self.model = joblib.load('../data/patient_flow_model.pkl')
            print("✅ Model loaded successfully!")
            return True
        except FileNotFoundError:
            print("❌ Model file not found. Please train the model first.")
            return False
    
    def predict(self, hour, day_of_week, day_of_month, month, is_weekend):
        """Make a prediction"""
        if self.model is None:
            if not self.load_model():
                return None
        
        # Prepare input
        features = pd.DataFrame({
            'hour_of_day': [hour],
            'day_of_week': [day_of_week],
            'day_of_month': [day_of_month],
            'month': [month],
            'is_weekend': [is_weekend]
        })
        
        # Predict
        prediction = self.model.predict(features)[0]
        return max(0, int(round(prediction)))
    
    def predict_next_24_hours(self):
        """Predict patient admissions for next 24 hours"""
        if self.model is None:
            if not self.load_model():
                return None
        
        predictions = []
        current_time = datetime.now()
        
        for i in range(24):
            future_time = current_time + timedelta(hours=i)
            
            hour = future_time.hour
            day_of_week = future_time.weekday()
            day_of_month = future_time.day
            month = future_time.month
            is_weekend = 1 if day_of_week >= 5 else 0
            
            predicted_admissions = self.predict(
                hour, day_of_week, day_of_month, month, is_weekend
            )
            
            predictions.append({
                'datetime': future_time.strftime('%Y-%m-%d %H:00:00'),
                'hour': hour,
                'predicted_admissions': predicted_admissions
            })
        
        return predictions


# Test the model
if __name__ == "__main__":
    print("=" * 60)
    print("PATIENT FLOW PREDICTION MODEL - TRAINING")
    print("=" * 60)
    
    model = PatientFlowModel()
    
    # Train model
    if model.train():
        print("\n" + "=" * 60)
        print("TESTING PREDICTIONS")
        print("=" * 60 + "\n")
        
        # Test prediction for tomorrow 10 AM
        tomorrow = datetime.now() + timedelta(days=1)
        tomorrow = tomorrow.replace(hour=10, minute=0, second=0)
        
        prediction = model.predict(
            hour=tomorrow.hour,
            day_of_week=tomorrow.weekday(),
            day_of_month=tomorrow.day,
            month=tomorrow.month,
            is_weekend=1 if tomorrow.weekday() >= 5 else 0
        )
        
        print(f"🔮 Prediction for {tomorrow.strftime('%A, %B %d at %I:00 %p')}:")
        print(f"   Expected patients: {prediction}\n")
        
        # Predict next 24 hours
        print("📅 Next 24 Hours Forecast:")
        print("-" * 60)
        predictions_24h = model.predict_next_24_hours()
        
        for pred in predictions_24h[:10]:  # Show first 10
            print(f"   {pred['datetime']} → {pred['predicted_admissions']} patients")
        print("   ...")
        print("-" * 60)