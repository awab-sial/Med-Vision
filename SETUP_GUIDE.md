# Med-Vision: Local Setup & Execution Guide

This guide walks you through setting up and running Med-Vision on your local PC step-by-step.

## 📋 Prerequisites

Before starting, ensure you have:

- **Python 3.9+** installed ([Download](https://www.python.org/downloads/))
- **Git** installed ([Download](https://git-scm.com/))
- **4GB+ RAM** available
- **Command line/Terminal** access
- **pip** (comes with Python)

### Verify Installation

```bash
# Check Python version
python --version          # Should be 3.9 or higher

# Check pip
pip --version             # Should be working

# Check Git
git --version             # Should be installed
```

---

## 🚀 Step-by-Step Setup (Windows, Mac, Linux)

### 1. Clone the Repository

```bash
# Option A: Using HTTPS (recommended for beginners)
git clone https://github.com/limi-ai/med-vision.git
cd med-vision

# Option B: Using SSH (if you have SSH keys set up)
git clone git@github.com:limi-ai/med-vision.git
cd med-vision
```

**Expected output:**
```
Cloning into 'med-vision'...
remote: Enumerating objects...
...done.
```

---

### 2. Create Python Virtual Environment

**On Windows:**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# You should see (venv) at the start of your terminal prompt
```

**On Mac/Linux:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# You should see (venv) at the start of your terminal prompt
```

**Verify activation:**
```bash
# Should show path pointing to local venv folder
which python      # Mac/Linux
where python      # Windows
```

---

### 3. Install Dependencies

```bash
# Upgrade pip first (important!)
pip install --upgrade pip setuptools wheel

# Install all required packages
pip install -r requirements.txt

# Verify installation
python -c "import numpy, pandas, cv2, streamlit; print('✓ All dependencies installed')"
```

**This will install:**
- NumPy, Pandas (data processing)
- OpenCV (computer vision)
- Scikit-learn (ML algorithms)
- Streamlit (dashboard UI)
- PyTest (testing framework)

**Time to install:** ~2-3 minutes (depends on internet speed)

---

### 4. Initialize the Database

```bash
# Run the initialization script
python scripts/init_db.py

# Expected output:
# Initializing Med-Vision database...
# ✓ Database schema created
# ✓ Added patient: John Doe (P001)
# [... more patients ...]
# Database initialization complete!
```

**What this does:**
- Creates SQLite database with proper schema
- Adds 5 sample patients
- Adds medical history records
- Adds diagnostic records for demo purposes

---

### 5. Run the Test Suite (Optional but Recommended)

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=src --cov-report=html

# Expected output:
# test_core.py::TestFrameBuffer::test_add_frame PASSED
# test_core.py::TestFrameBuffer::test_empty_frame_rejection PASSED
# [... more tests ...]
# ===== 30 passed in 2.34s =====
```

---

### 6. Run the Demo (Optional)

```bash
# Run comprehensive demo
python scripts/run_demo.py

# Expected output shows:
# ============================================================
# DEMO 1: Multimodal Pipeline
# ============================================================
# ✓ Initialized MultimodalProcessor
# Processing 10 simulated frames...
# [... demo continues ...]
```

---

### 7. Launch the Dashboard

```bash
# Start the Streamlit application
streamlit run dashboard/app.py

# Expected output:
#
#  You can now view your Streamlit app in your browser.
#
#  Local URL: http://localhost:8501
#  Network URL: http://192.168.x.x:8501
```

**Access the dashboard:**
- Open your web browser
- Go to `http://localhost:8501`
- You should see the Med-Vision Dashboard

---

## 🎮 Using the Dashboard

### Dashboard Features

**1. Overview Tab**
- System performance metrics
- Real-time latency monitoring
- System status indicators

**2. Patients Tab**
- Search for patients by name or ID
- Add new patients
- View medical history
- Add medical records

**3. RAG System Tab**
- Build knowledge base for patients
- Retrieve clinical context
- Execute medical queries

**4. Vision Tab**
- Frame buffer status
- Model status indicators

**5. Settings Tab**
- View current configuration
- System settings

---

## 💻 Using the Python API

### Example 1: Process Video Frames

```python
from src import MultimodalProcessor
import cv2

# Initialize processor
processor = MultimodalProcessor()

# Open webcam (optional - can use any video source)
cap = cv2.VideoCapture(0)

# Process frames
while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Add frame to processor
    processor.process_frame(frame)

    # Get batch when ready
    batch = processor.get_batch_for_inference()
    if batch:
        print(f"Ready for inference: {batch['frames'].shape}")

    # Check metrics
    metrics = processor.get_performance_metrics()
    print(f"Latency: {metrics['avg_latency_ms']:.2f}ms")

cap.release()
```

### Example 2: Query Patient Data

```python
from src.database import DatabaseManager
from src.rag import RAGRetriever

# Initialize database
db = DatabaseManager("data/medical_records.db")

# Get patient
patient = db.get_patient("P001")
print(f"Patient: {patient['first_name']} {patient['last_name']}")

# Get medical history
history = db.get_patient_history("P001")
for record in history:
    print(f"- {record['diagnosis']}")

# Use RAG to retrieve context
rag = RAGRetriever(db)
rag.build_corpus("P001")
results = rag.retrieve("What medications is patient taking?")
for result in results:
    print(f"[{result['score']:.2f}] {result['text']}")
```

---

## 🐳 Running with Docker (Advanced)

### Prerequisites
- Docker installed ([Download](https://www.docker.com/products/docker-desktop))

### Build Docker Image

```bash
# Build the image
docker build -t med-vision:latest .

# Expected output:
# Sending build context to Docker daemon  XXX.XMB
# Step 1/XX : FROM python:3.11-slim as builder
# [... build steps ...]
# Successfully built abc123def456
# Successfully tagged med-vision:latest
```

### Run Container

```bash
# Run the container
docker run -p 8501:8501 \
           -v $(pwd)/data:/app/data \
           med-vision:latest

# Access at http://localhost:8501
```

### Docker Compose (Full Stack)

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f med-vision

# Stop all services
docker-compose down
```

---

## ⚙️ Configuration

### Environment Variables

Create `.env` file in project root:

```env
# Pipeline settings
BUFFER_SIZE=30
BATCH_SIZE=4
SKIP_FRAMES=2
TARGET_FPS=30

# Database
DB_PATH=data/medical_records.db

# RAG settings
RAG_TOP_K=3

# Logging
LOG_LEVEL=INFO
DEBUG_MODE=False
```

### Load Configuration

```python
from src.utils import load_config

config = load_config()
print(config.to_dict())
```

---

## 🧪 Running Tests

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test Class
```bash
pytest tests/test_core.py::TestFrameBuffer -v
```

### Run with Coverage
```bash
pytest tests/ --cov=src --cov-report=html
# Open htmlcov/index.html in browser
```

### Run Specific Test
```bash
pytest tests/test_core.py::TestFrameBuffer::test_add_frame -v
```

---

## 📊 Project Structure Overview

```
med-vision/
├── src/                    # Main source code
│   ├── pipeline/          # Multimodal processing
│   ├── database/          # Database operations
│   ├── rag/               # Retrieval system
│   └── utils/             # Utilities
├── dashboard/             # Streamlit UI
├── tests/                 # Test suite
├── docs/                  # Documentation
├── scripts/               # Helper scripts
├── requirements.txt       # Dependencies
├── Dockerfile            # Docker setup
└── README.md             # Main documentation
```

---

## 🆘 Troubleshooting

### Problem: "Python not found"
```bash
# Solution: Check Python is installed
python --version

# If not installed, download from https://www.python.org/
# Make sure to check "Add Python to PATH" during installation
```

### Problem: "Permission denied" on Mac/Linux
```bash
# Solution: Make scripts executable
chmod +x scripts/init_db.py
chmod +x scripts/run_demo.py
```

### Problem: "ModuleNotFoundError"
```bash
# Solution: Make sure venv is activated
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
```

### Problem: "Port 8501 already in use"
```bash
# Solution: Use different port
streamlit run dashboard/app.py --server.port 8502
```

### Problem: "Database is locked"
```bash
# Solution: Delete database and reinitialize
rm data/medical_records.db
python scripts/init_db.py
```

### Problem: "Permission denied" when accessing database
```bash
# Solution on Windows: Run as administrator
# Solution on Mac/Linux: Check file permissions
ls -la data/medical_records.db
```

---

## 📈 Performance Optimization

### For Faster Performance

```python
# Use smaller batch size for low-end machines
processor = MultimodalProcessor(batch_size=2)

# Reduce buffer size
processor = MultimodalProcessor(buffer_size=15)

# Skip more frames
processor = MultimodalProcessor(skip_frames=3)
```

### Monitor Performance

```python
# Get performance metrics
metrics = processor.get_performance_metrics()
print(f"Avg Latency: {metrics['avg_latency_ms']:.2f}ms")
print(f"Compliant: {metrics['latency_compliant']}")
```

---

## 🔄 Updating the Project

```bash
# Pull latest changes
git pull origin main

# Reinstall dependencies (if updated)
pip install -r requirements.txt

# Reinitialize database
python scripts/init_db.py
```

---

## 📚 Next Steps

1. **Explore the code:** Check `src/` directory
2. **Read documentation:** See `docs/ARCHITECTURE.md`
3. **Try the API:** Run code examples above
4. **Deploy:** See deployment options in README.md

---

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] Python 3.9+ installed
- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] Database initialized with sample data
- [ ] Tests pass (pytest)
- [ ] Dashboard runs (streamlit)
- [ ] Can access http://localhost:8501
- [ ] Can search for patients
- [ ] Demo script runs successfully

---

## 🆘 Need Help?

1. Check troubleshooting section above
2. Review README.md for detailed documentation
3. Check GitHub Issues
4. Review test suite for usage examples

---

**You're all set! 🎉 Start with:**
```bash
streamlit run dashboard/app.py
```

Then open `http://localhost:8501` in your browser.

