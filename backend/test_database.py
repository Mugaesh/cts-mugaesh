from database import Database

print("🧪 Testing Database Connection...\n")

# Create database instance
db = Database()

# Test connection
if db.connect():
    print("\n📊 Fetching all patients...")
    patients = db.get_all_patients()
    
    print(f"\n✅ Total patients in database: {len(patients)}")
    
    print("\n👥 First 5 patients:")
    print("-" * 80)
    for i, patient in enumerate(patients[:5], 1):
        print(f"{i}. ID: {patient['id']}")
        print(f"   Name: {patient['diagnosis']}")
        print(f"   Department: {patient['department']}")
        print(f"   Age: {patient['age']}, Gender: {patient['gender']}")
        print(f"   Admitted: {patient['admission_datetime']}")
        print(f"   Status: {patient['status']}")
        print("-" * 80)
    
    # Test hourly stats
    print("\n📈 Hourly Admission Stats:")
    hourly = db.get_hourly_admissions()
    for stat in hourly[:5]:
        print(f"   {stat['hour']}: {stat['count']} patients")
    
    # Close connection
    db.close()
    print("\n✅ Database test completed successfully!")
else:
    print("\n❌ Database connection failed!")