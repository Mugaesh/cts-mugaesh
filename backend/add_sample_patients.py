from database import Database
from datetime import datetime

db = Database()
db.connect()

# Add more sample patients with different departments
sample_patients = [
    ('Emergency', 45, 'Male', 'Chest Pain'),
    ('ICU', 62, 'Female', 'Cardiac Arrest'),
    ('General', 38, 'Male', 'Infection'),
    ('Pediatrics', 8, 'Female', 'Fever'),
    ('Surgery', 55, 'Male', 'Appendectomy'),
    ('Emergency', 29, 'Female', 'Accident'),
    ('ICU', 71, 'Male', 'Respiratory Failure'),
    ('General', 42, 'Female', 'Diabetes'),
    ('Pediatrics', 12, 'Male', 'Asthma'),
    ('Surgery', 50, 'Female', 'Hernia'),
]

for dept, age, gender, diag in sample_patients:
    db.add_patient(
        admission_datetime=datetime.now(),
        department=dept,
        age=age,
        gender=gender,
        diagnosis=diag
    )
    print(f"✅ Added: {diag} - {dept}")

db.close()
print("\n✅ All sample patients added!")