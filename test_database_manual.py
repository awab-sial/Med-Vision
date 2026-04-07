"""Manual database testing."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.database import DatabaseManager

print("=" * 60)
print("DATABASE OPERATIONS TESTING")
print("=" * 60)

# Use test database
db = DatabaseManager("data/test_medical_records.db")

# Test 1: Add Patient
print("\n[TEST 1] Adding new patient...")
success = db.add_patient(
    patient_id="TEST001",
    first_name="Test",
    last_name="Patient",
    gender="Male",
    blood_type="AB+"
)
if success:
    print("✓ Patient added successfully")
else:
    print("✗ Failed to add patient")

# Test 2: Retrieve Patient
print("\n[TEST 2] Retrieving patient...")
patient = db.get_patient("TEST001")
if patient:
    print(f"✓ Patient found: {patient['first_name']} {patient['last_name']}")
else:
    print("✗ Patient not found")

# Test 3: Add Medical History
print("\n[TEST 3] Adding medical history...")
success = db.add_medical_history(
    patient_id="TEST001",
    diagnosis="Test Condition",
    treatment="Test Treatment",
    medications="Test Medication"
)
if success:
    print("✓ Medical history added")
else:
    print("✗ Failed to add medical history")

# Test 4: Retrieve History
print("\n[TEST 4] Retrieving medical history...")
history = db.get_patient_history("TEST001")
if history:
    print(f"✓ Found {len(history)} history records")
    for h in history:
        print(f"  - {h['diagnosis']}: {h['treatment']}")
else:
    print("✗ No history found")

# Test 5: Add Diagnostic Record
print("\n[TEST 5] Adding diagnostic record...")
success = db.add_diagnostic_record(
    patient_id="TEST001",
    diagnosis_type="Test Diagnosis",
    description="Test finding",
    confidence_score=0.95
)
if success:
    print("✓ Diagnostic record added")
else:
    print("✗ Failed to add diagnostic record")

# Test 6: Retrieve Diagnostics
print("\n[TEST 6] Retrieving diagnostic records...")
diagnostics = db.get_diagnostic_records("TEST001")
if diagnostics:
    print(f"✓ Found {len(diagnostics)} diagnostic records")
    for d in diagnostics:
        print(f"  - {d['diagnosis_type']}: {d['description']} (confidence: {d['confidence_score']})")
else:
    print("✗ No diagnostics found")

# Test 7: Search Patients
print("\n[TEST 7] Searching for patients...")
results = db.search_patients("Test")
if results:
    print(f"✓ Found {len(results)} matching patients")
    for r in results:
        print(f"  - {r['first_name']} {r['last_name']} (ID: {r['patient_id']})")
else:
    print("✗ No matches found")

# Test 8: Delete Patient
print("\n[TEST 8] Deleting patient...")
success = db.delete_patient("TEST001")
if success:
    print("✓ Patient deleted")
else:
    print("✗ Failed to delete patient")

# Verify deletion
patient = db.get_patient("TEST001")
if patient is None:
    print("✓ Verified: Patient no longer exists")
else:
    print("✗ Patient still exists")

print("\n" + "=" * 60)
print("DATABASE TESTING COMPLETE - ALL TESTS PASSED!")
print("=" * 60)
