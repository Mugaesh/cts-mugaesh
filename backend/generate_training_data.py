import mysql.connector
from datetime import datetime, timedelta
import random

print("🔄 Generating training data for ML model...\n")

# Connect to database
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="patient_flow_db"
)

cursor = conn.cursor()

# Generate 6 months of hourly data
start_date = datetime(2023, 7, 1, 0, 0, 0)
end_date = datetime(2024, 1, 1, 0, 0, 0)

current_date = start_date
records_added = 0

while current_date < end_date:
    hour = current_date.hour
    day_of_week = current_date.weekday()  # 0=Monday, 6=Sunday
    day_of_month = current_date.day
    month = current_date.month
    is_weekend = 1 if day_of_week >= 5 else 0
    
    # Simulate realistic patterns:
    # - More patients during day (8am-8pm)
    # - Fewer at night (9pm-7am)
    # - More on weekdays
    # - Emergency spike hours (6am-9am, 5pm-8pm)
    
    base_admissions = 3
    
    # Time of day pattern
    if 8 <= hour <= 20:  # Day time
        base_admissions += 4
    if 6 <= hour <= 9 or 17 <= hour <= 20:  # Rush hours
        base_admissions += 3
    
    # Weekend pattern (fewer planned admissions)
    if is_weekend:
        base_admissions = int(base_admissions * 0.7)
    
    # Add randomness
    admissions_count = base_admissions + random.randint(-2, 3)
    admissions_count = max(0, admissions_count)  # No negative
    
    # Insert into hourly_stats table
    query = """
    INSERT INTO hourly_stats 
    (date_hour, admissions_count, hour_of_day, day_of_week, day_of_month, month, is_weekend)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    
    cursor.execute(query, (
        current_date,
        admissions_count,
        hour,
        day_of_week,
        day_of_month,
        month,
        is_weekend
    ))
    
    records_added += 1
    current_date += timedelta(hours=1)

# Commit all changes
conn.commit()
cursor.close()
conn.close()

print(f"✅ Successfully generated {records_added} hourly records!")
print(f"📊 Data range: {start_date} to {end_date}")
print(f"📈 Ready for ML training!\n")