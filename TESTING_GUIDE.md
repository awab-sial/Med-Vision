# COMPREHENSIVE TESTING GUIDE - Med-Vision System

This guide shows you how to test every component of the Med-Vision system step by step.

---

## 🧪 PART 1: UNIT TESTS (Automated)

### Run All Tests

```bash
cd "d:\VS Codes\Liam_AI\med-vision"

# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=src --cov-report=html

# View HTML coverage report
# Open: htmlcov/index.html in your browser
```

**Expected Output:**
```
tests/test_core.py::TestFrameBuffer::test_add_frame PASSED
tests/test_core.py::TestFrameBuffer::test_empty_frame_rejection PASSED
tests/test_core.py::TestDatabaseManager::test_add_patient PASSED
[... 27+ more tests ...]
===== 30 passed in 2.34s =====
```

### Run Specific Tests

```bash
# Test only Frame Buffer
pytest tests/test_core.py::TestFrameBuffer -v

# Test only Database
pytest tests/test_core.py::TestDatabaseManager -v

# Test only RAG
pytest tests/test_core.py::TestRAGRetriever -v

# Test only Models
pytest tests/test_core.py::TestModelAdapters -v

# Test specific test case
pytest tests/test_core.py::TestFrameBuffer::test_add_frame -v
```

### Check Test Coverage

```bash
# Run with coverage
pytest tests/ --cov=src --cov-report=html --cov-report=term

# View coverage for each module
# src/pipeline/frame_buffer.py: 100%
# src/database/db_manager.py: 100%
# src/rag/retrieval_engine.py: 100%
```

---

## 🚀 PART 2: DEMO SCRIPT (Automated Integration Test)

The demo script automatically tests all major components:

```bash
cd "d:\VS Codes\Liam_AI\med-vision"

# Run comprehensive demo
python scripts/run_demo.py
```

**What it tests:**
1. ✅ Multimodal Pipeline - Frame processing
2. ✅ Database Operations - CRUD operations
3. ✅ RAG Retrieval - Knowledge base and search
4. ✅ Model Adapters - Vision and LLM models

**Expected Output:**
```
============================================================
DEMO 1: Multimodal Pipeline
============================================================
✓ Initialized MultimodalProcessor
Processing 10 simulated frames...
  Frame 1: ✓
  ...
  Frame 10: ✓

Adding synchronized text outputs...
  Text 1: ✓
  Text 2: ✓
  Text 3: ✓

Retrieving batch for inference...
  ✓ Batch shape: (4, 480, 640, 3)
  ✓ Synchronized texts: [...]

Performance Metrics:
  Avg Latency: 2.34ms
  Latency Compliant: True

============================================================
DEMO 2: Database Operations
============================================================
✓ Connected to database
Adding patient...
✓ Patient added
Retrieving patient...
✓ Patient found: Demo Patient
...
```

---

## 🔍 PART 3: MANUAL RAG SYSTEM TESTING

### Step 1: Prepare Test Data

The database already has sample data. Verify it:

```bash
# Check database
cd "d:\VS Codes\Liam_AI\med-vision"

# List patients
python -c "
from src.database import DatabaseManager
db = DatabaseManager('data/medical_records.db')
patients = db.search_patients('')
for p in patients:
    print(f'Patient: {p[\"first_name\"]} {p[\"last_name\"]} (ID: {p[\"patient_id\"]})')
    history = db.get_patient_history(p['patient_id'])
    for h in history:
        print(f'  - {h[\"diagnosis\"]}')
"
```

**Expected Output:**
```
Patient: John Doe (ID: P001)
  - Type 2 Diabetes
  - Hypertension
Patient: Jane Smith (ID: P002)
  - Asthma
Patient: Michael Johnson (ID: P003)
  - COPD
Patient: Sarah Williams (ID: P004)
  - Hypothyroidism
Patient: Robert Brown (ID: P005)
```

### Step 2: Test RAG Programmatically

Create a test script:

```bash
# Create test_rag_manual.py
```

Create file `test_rag_manual.py` (in project root):

```python
"""Manual RAG system testing script."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.database import DatabaseManager
from src.rag import RAGRetriever

print("=" * 60)
print("RAG SYSTEM TESTING")
print("=" * 60)

# Initialize
db = DatabaseManager("data/medical_records.db")
rag = RAGRetriever(db, top_k=3)

# Test 1: Build corpus for patient P001
print("\n[TEST 1] Building knowledge base for patient P001...")
patient = db.get_patient("P001")
print(f"Patient: {patient['first_name']} {patient['last_name']}")

success = rag.build_corpus("P001")
if success:
    print(f"✓ Corpus built with {len(rag.clinical_corpus)} documents")
else:
    print("✗ Failed to build corpus")
    sys.exit(1)

# Test 2: Retrieve context - Test Query 1
print("\n[TEST 2] Query: 'What medications is patient taking?'")
results = rag.retrieve("What medications is patient taking?")
if results:
    print(f"✓ Found {len(results)} relevant documents:")
    for i, result in enumerate(results):
        print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ No results found")

# Test 3: Retrieve context - Test Query 2
print("\n[TEST 3] Query: 'What is the patient's diagnosis?'")
results = rag.retrieve("What is the patient's diagnosis?")
if results:
    print(f"✓ Found {len(results)} relevant documents:")
    for i, result in enumerate(results):
        print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ No results found")

# Test 4: Retrieve context - Test Query 3
print("\n[TEST 4] Query: 'Insulin diabetes blood glucose'")
results = rag.retrieve("Insulin diabetes blood glucose")
if results:
    print(f"✓ Found {len(results)} relevant documents:")
    for i, result in enumerate(results):
        print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ No results found")

# Test 5: Try different patient
print("\n[TEST 5] Building knowledge base for patient P002...")
success = rag.build_corpus("P002")
if success:
    print(f"✓ Corpus built with {len(rag.clinical_corpus)} documents")

    print("\n[TEST 5.1] Query: 'asthma inhalers'")
    results = rag.retrieve("asthma inhalers")
    if results:
        print(f"✓ Found {len(results)} relevant documents:")
        for i, result in enumerate(results):
            print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ Failed to build corpus")

print("\n" + "=" * 60)
print("RAG TESTING COMPLETE!")
print("=" * 60)
```

Run it:

```bash
cd "d:\VS Codes\Liam_AI\med-vision"
python test_rag_manual.py
```

**Expected Output:**
```
============================================================
RAG SYSTEM TESTING
============================================================

[TEST 1] Building knowledge base for patient P001...
Patient: John Doe
✓ Corpus built with 3 documents

[TEST 2] Query: 'What medications is patient taking?'
✓ Found 3 relevant documents:
  1. [Score: 0.542] Type 2 Diabetes Insulin therapy Metformin, Lisinopril...
  2. [Score: 0.389] John Doe Gender: Male Blood Type: O+...
  3. [Score: 0.234] Hypertension Lifestyle modification Amlodipine...

[TEST 3] Query: 'What is the patient's diagnosis?'
✓ Found 3 relevant documents:
  1. [Score: 0.612] Type 2 Diabetes Insulin therapy Metformin, Lisinopril...
  2. [Score: 0.478] Hypertension Lifestyle modification Amlodipine...
  3. [Score: 0.156] John Doe Gender: Male Blood Type: O+...

[TEST 4] Query: 'Insulin diabetes blood glucose'
✓ Found 3 relevant documents:
  1. [Score: 0.689] Type 2 Diabetes Insulin therapy Metformin, Lisinopril...
  2. [Score: 0.234] Hypertension Lifestyle modification Amlodipine...
  3. [Score: 0.125] John Doe Gender: Male Blood Type: O+...

[TEST 5] Building knowledge base for patient P002...
✓ Corpus built with 2 documents

[TEST 5.1] Query: 'asthma inhalers'
✓ Found 2 relevant documents:
  1. [Score: 0.756] Asthma Inhalers Albuterol, Fluticasone...
  2. [Score: 0.123] Jane Smith Gender: Female Blood Type: A+...

============================================================
RAG TESTING COMPLETE!
```

---

## 📊 PART 4: DATABASE TESTING

### Test Database Operations

Create `test_database_manual.py`:

```python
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
print("DATABASE TESTING COMPLETE!")
print("=" * 60)
```

Run it:

```bash
python test_database_manual.py
```

---

## 🎯 PART 5: MULTIMODAL PIPELINE TESTING

Create `test_pipeline_manual.py`:

```python
"""Manual pipeline testing."""

import sys
from pathlib import Path
import numpy as np
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent))

from src import MultimodalProcessor

print("=" * 60)
print("MULTIMODAL PIPELINE TESTING")
print("=" * 60)

# Initialize processor
processor = MultimodalProcessor(buffer_size=30, batch_size=4, skip_frames=2)

# Test 1: Add frames
print("\n[TEST 1] Adding 10 frames to buffer...")
for i in range(10):
    frame = np.random.rand(480, 640, 3).astype(np.uint8)
    success = processor.process_frame(frame)
    print(f"  Frame {i+1}: {'✓' if success else '✗'}")

# Test 2: Check buffer status
print("\n[TEST 2] Buffer Status:")
status = processor.get_buffer_status()
print(f"  Buffered frames: {status['buffered_frames']}")
print(f"  Buffer size: {status['buffer_size']}")
print(f"  Batch size: {status['batch_size']}")
print(f"  Ready for inference: {status['ready_for_inference']}")

# Test 3: Add text outputs
print("\n[TEST 3] Adding text outputs...")
now = datetime.now()
for i in range(3):
    text = f"Diagnostic reading {i+1}: Normal"
    timestamp = now + timedelta(milliseconds=i*100)
    success = processor.process_text_output(text, timestamp)
    print(f"  Text {i+1}: {'✓' if success else '✗'}")

# Test 4: Get batch for inference
print("\n[TEST 4] Retrieving batch for inference...")
batch = processor.get_batch_for_inference()
if batch:
    print(f"✓ Batch retrieved:")
    print(f"  - Frame shape: {batch['frames'].shape}")
    print(f"  - Number of timestamps: {len(batch['timestamps'])}")
    print(f"  - Synchronized texts: {batch['texts']}")
    print(f"  - Buffer utilization: {batch['batch_metadata']['buffer_utilization']:.1%}")
else:
    print("✗ No batch ready")

# Test 5: Check latency metrics
print("\n[TEST 5] Recording processing times...")
for _ in range(5):
    processor.record_processing_time(np.random.uniform(50, 150))

# Test 6: Get performance metrics
print("\n[TEST 6] Performance Metrics:")
metrics = processor.get_performance_metrics()
print(f"  Average Latency: {metrics['avg_latency_ms']:.2f}ms")
print(f"  Max Latency: {metrics['max_latency_ms']:.2f}ms")
print(f"  Target Latency: {metrics['target_latency_ms']:.0f}ms")
print(f"  Latency Compliant: {'✓' if metrics['latency_compliant'] else '✗'}")
print(f"  Frames Processed: {metrics['frames_processed']}")
print(f"  Synchronized Outputs: {metrics['synchronized_outputs']}")

# Test 7: Test edge case - empty frame
print("\n[TEST 7] Testing edge case - empty frame...")
empty_frame = np.array([])
success = processor.process_frame(empty_frame)
print(f"  Empty frame handling: {'✓ Rejected' if not success else '✗ Accepted (should reject)'}")

# Test 8: Test edge case - invalid text
print("\n[TEST 8] Testing edge case - empty text...")
try:
    processor.process_text_output("")
    print("✗ Empty text accepted (should reject)")
except ValueError:
    print("✓ Empty text rejected correctly")

print("\n" + "=" * 60)
print("PIPELINE TESTING COMPLETE!")
print("=" * 60)
```

Run it:

```bash
python test_pipeline_manual.py
```

---

## 🌐 PART 6: DASHBOARD MANUAL TESTING

### Start Dashboard

```bash
streamlit run dashboard/app.py
```

### Test 1: Patient Search

1. Go to **Patients** tab
2. Click **Search** subtab
3. Search for "John" or enter patient ID "P001"
4. **Expected:** Patient found with details

### Test 2: Add New Patient

1. Go to **Patients** → **Add Patient** subtab
2. Fill in:
   - Patient ID: `TESTP001`
   - First Name: `Test`
   - Last Name: `User`
   - Gender: `Male`
   - Blood Type: `O+`
3. Click "Add Patient"
4. **Expected:** Success message

### Test 3: Add Medical History

1. Go to **Patients** → **Add Medical History** subtab
2. Enter Patient ID: `P001`
3. Fill in:
   - Diagnosis: `Test Hypertension`
   - Treatment: `Medication adjustment`
   - Medications: `New Beta Blocker`
4. Click "Add Medical History"
5. **Expected:** Success message

### Test 4: RAG Retrieval

1. Go to **RAG System** tab
2. Enter Patient ID: `P001`
3. Click "Build Knowledge Base"
4. **Expected:** Success message
5. Enter query: `What medications is patient taking?`
6. Click "Retrieve Context"
7. **Expected:** See relevant documents with scores

### Test 5: Performance Metrics

1. Go to **Overview** tab
2. Check metrics:
   - Avg Latency (should be low)
   - Buffer Utilization
   - Frames Processed
3. **Expected:** All metrics displayed

### Test 6: Vision Status

1. Go to **Vision** tab
2. Check:
   - Frame Buffer Status
   - Model Status (both should show "Loaded")
3. **Expected:** All systems operational

---

## ✅ COMPREHENSIVE TEST CHECKLIST

### Unit Tests
- [ ] Run `pytest tests/ -v` - All 30+ tests pass
- [ ] Check coverage: `pytest tests/ --cov=src` - >95% coverage
- [ ] Run demo: `python scripts/run_demo.py` - All demos pass

### Database Tests
- [ ] Run `python test_database_manual.py`
- [ ] Verify patient CRUD operations work
- [ ] Check data persistence

### RAG Tests
- [ ] Run `python test_rag_manual.py`
- [ ] Verify corpus building works
- [ ] Check query retrieval returns results
- [ ] Verify scoring is relevant

### Pipeline Tests
- [ ] Run `python test_pipeline_manual.py`
- [ ] Verify frame buffering works
- [ ] Check latency <200ms
- [ ] Verify edge cases handled

### Dashboard Tests (Manual)
- [ ] Search existing patients works
- [ ] Add new patient works
- [ ] Add medical history works
- [ ] RAG retrieval shows results
- [ ] Metrics display correctly
- [ ] All tabs load without errors

---

## 📈 PERFORMANCE VERIFICATION

Check latency requirements:

```python
# In Python shell
from src import MultimodalProcessor
import numpy as np
import time

processor = MultimodalProcessor()

# Simulate processing
start = time.time()
for i in range(10):
    frame = np.random.rand(480, 640, 3).astype(np.uint8)
    processor.process_frame(frame)
    processor.process_text_output(f"Text {i}")
    batch = processor.get_batch_for_inference()

elapsed = (time.time() - start) * 1000
print(f"Total time for 10 frames: {elapsed:.2f}ms")
print(f"Average per frame: {elapsed/10:.2f}ms")
print(f"Compliant with <200ms: {elapsed/10 < 200}")  # Should be True
```

---

## 🔧 TROUBLESHOOTING TESTS

### If tests fail:

```bash
# Clear cache
rm -rf __pycache__ .pytest_cache

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Check Python version
python --version  # Should be 3.9+

# Check imports
python -c "from src import MultimodalProcessor; print('OK')"
```

### If database tests fail:

```bash
# Check database exists
ls -la data/medical_records.db

# Reinitialize
python scripts/init_db.py
```

### If RAG tests fail:

```bash
# Check if scikit-learn installed
python -c "from sklearn.feature_extraction.text import TfidfVectorizer; print('OK')"

# Check database has data
python -c "from src.database import DatabaseManager; db = DatabaseManager(); print(len(db.search_patients('')))"
```

---

## 📝 SUMMARY: Complete Test Flow

**Recommended testing order:**

```bash
# 1. Unit tests (takes ~10 seconds)
pytest tests/ -v

# 2. Demo script (takes ~5 seconds)
python scripts/run_demo.py

# 3. Database manual tests (takes ~2 seconds)
python test_database_manual.py

# 4. Pipeline manual tests (takes ~2 seconds)
python test_pipeline_manual.py

# 5. RAG manual tests (takes ~3 seconds)
python test_rag_manual.py

# 6. Dashboard manual tests (interactive - takes ~5 minutes)
streamlit run dashboard/app.py
```

**Total automated testing time: ~30 seconds**
**Total with dashboard: ~5-7 minutes**

All tests should pass with **100% success rate** ✅

