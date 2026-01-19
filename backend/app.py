from flask import Flask, jsonify, request
from flask_cors import CORS
from database import Database
from model import PatientFlowModel
from datetime import datetime, timedelta
import traceback

app = Flask(__name__)
CORS(app)  # Allow frontend to connect

# Initialize
db = Database()
ml_model = PatientFlowModel()

# Load ML model on startup
print("🚀 Starting Patient Flow Prediction API...")
if not ml_model.load_model():
    print("⚠️  Model not loaded. Train it first by running: python model.py")

# ============== API ENDPOINTS ==============

@app.route('/')
def home():
    """API Home - Check if server is running"""
    return jsonify({
        'message': 'Patient Flow Prediction API is running!',
        'status': 'active',
        'endpoints': {
            'patients': '/api/patients',
            'predict': '/api/predict',
            'predict_24h': '/api/predict/24hours',
            'stats': '/api/stats'
        }
    })

@app.route('/api/patients', methods=['GET'])
def get_patients():
    """Get all patients"""
    try:
        db.connect()
        patients = db.get_all_patients()
        db.close()
        
        # Convert datetime to string for JSON
        for patient in patients:
            if patient['admission_datetime']:
                patient['admission_datetime'] = str(patient['admission_datetime'])
            if patient['discharge_datetime']:
                patient['discharge_datetime'] = str(patient['discharge_datetime'])
            if patient['created_at']:
                patient['created_at'] = str(patient['created_at'])
        
        return jsonify({
            'success': True,
            'count': len(patients),
            'patients': patients
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/patients/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get specific patient by ID"""
    try:
        db.connect()
        patient = db.get_patient_by_id(patient_id)
        db.close()
        
        if patient:
            # Convert datetime to string
            if patient['admission_datetime']:
                patient['admission_datetime'] = str(patient['admission_datetime'])
            if patient['discharge_datetime']:
                patient['discharge_datetime'] = str(patient['discharge_datetime'])
            
            return jsonify({
                'success': True,
                'patient': patient
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Patient not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/patients', methods=['POST'])
def add_patient():
    """Add new patient"""
    try:
        data = request.json
        
        # Validate required fields
        required = ['department', 'age', 'gender', 'diagnosis']
        for field in required:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Use current time if not provided
        admission_time = data.get('admission_datetime', datetime.now())
        
        db.connect()
        patient_id = db.add_patient(
            admission_datetime=admission_time,
            department=data['department'],
            age=data['age'],
            gender=data['gender'],
            diagnosis=data['diagnosis']
        )
        db.close()
        
        return jsonify({
            'success': True,
            'message': 'Patient added successfully',
            'patient_id': patient_id
        }), 201
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict admissions for specific date/time"""
    try:
        data = request.json
        
        # Parse datetime
        if 'datetime' in data:
            dt = datetime.fromisoformat(data['datetime'].replace('Z', '+00:00'))
        else:
            dt = datetime.now()
        
        hour = dt.hour
        day_of_week = dt.weekday()
        day_of_month = dt.day
        month = dt.month
        is_weekend = 1 if day_of_week >= 5 else 0
        
        # Make prediction
        prediction = ml_model.predict(hour, day_of_week, day_of_month, month, is_weekend)
        
        if prediction is None:
            return jsonify({
                'success': False,
                'error': 'Model not loaded. Train the model first.'
            }), 500
        
        return jsonify({
            'success': True,
            'prediction': {
                'datetime': dt.strftime('%Y-%m-%d %H:00:00'),
                'predicted_admissions': prediction,
                'hour': hour,
                'day_of_week': day_of_week,
                'is_weekend': bool(is_weekend)
            }
        })
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/predict/24hours', methods=['GET'])
def predict_24_hours():
    """Predict admissions for next 24 hours"""
    try:
        predictions = ml_model.predict_next_24_hours()
        
        if predictions is None:
            return jsonify({
                'success': False,
                'error': 'Model not loaded. Train the model first.'
            }), 500
        
        return jsonify({
            'success': True,
            'predictions': predictions,
            'count': len(predictions)
        })
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get overall statistics"""
    try:
        db.connect()
        
        # Get all patients
        patients = db.get_all_patients()
        
        # Calculate stats
        total_patients = len(patients)
        admitted = len([p for p in patients if p['status'] == 'admitted'])
        discharged = len([p for p in patients if p['status'] == 'discharged'])
        
        # Department breakdown
        departments = {}
        for p in patients:
            dept = p['department']
            departments[dept] = departments.get(dept, 0) + 1
        
        db.close()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_patients': total_patients,
                'currently_admitted': admitted,
                'discharged': discharged,
                'by_department': departments
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============== RUN SERVER ==============

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🏥 PATIENT FLOW PREDICTION API SERVER")
    print("="*60)
    print("📍 Server running at: http://localhost:5000")
    print("📊 API Documentation: http://localhost:5000/")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)