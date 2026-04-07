# VIDEO FEED TESTING GUIDE

Complete guide for testing the multimodal pipeline with video input.

---

## 🎥 QUICK START: Test Video Feed (2 Minutes)

```bash
cd "d:\VS Codes\Liam_AI\med-vision"

# Run video feed tests
python test_video_feed.py
```

This will automatically:
1. ✅ Test simulated video feeds (always works - no hardware needed)
2. ✅ Test your webcam (if available)
3. ✅ Test video files (if available)
4. ✅ Show real-time metrics (optional)

---

## 📊 TEST 1: SIMULATED VIDEO (No Hardware Needed)

**Runs automatically - tests without any camera:**

```bash
python test_video_feed.py
# Choose "n" when asked about real-time display if no webcam
```

**What it tests:**
- Frame buffering with 30 frames
- Real-time latency measurement
- Batch formation
- Text synchronization
- Performance metrics

**Expected Output:**
```
======================================================================
TEST 1: SIMULATED VIDEO FRAMES
======================================================================
Initialized multimodal processor
Simulating 30 video frames at 30 FPS...
Frame 1/30: 2.34ms - ✓
Frame 2/30: 1.89ms - ✓
Frame 3/30: 2.12ms - ✓
...
Frame 30/30: 1.95ms - ✓

Retrieving inference batch...
✓ Batch ready for inference:
  - Shape: (4, 480, 640, 3)
  - Texts: [..., ...]

Performance Metrics:
  Total time: 0.98s
  Frames processed: 30
  Avg frame time: 2.04ms
  Min frame time: 1.72ms
  Max frame time: 3.45ms
  System avg latency: 2.04ms
  System max latency: 3.45ms
  Latency compliant (<200ms): ✓ Yes
  Buffer utilization: 26.7%

✓ All metrics passed!
```

**What this tells you:**
- ✓ Pipeline works correctly
- ✓ Latency is well below 200ms target
- ✓ Frames are processed in real-time
- ✓ Batching works properly

---

## 📹 TEST 2: REAL WEBCAM INPUT (Optional)

**If you have a webcam:**

```bash
python test_video_feed.py
# Choose "y" when asked about real-time display
```

**What it tests:**
- Live webcam capture
- Real-time frame processing
- Actual latency measurement
- Buffer performance with live input
- Frame synchronization

**Expected Output:**
```
======================================================================
TEST 2: REAL WEBCAM INPUT
======================================================================
Webcam opened successfully
Webcam specs:
  Resolution: 1280x720
  FPS: 30

Initialized multimodal processor
Capturing 50 frames from webcam...
Captured 10 frames...
Captured 20 frames...
Captured 30 frames...
Captured 40 frames...
Captured 50 frames...

✓ Webcam test complete!
  Frames captured: 50
  Time elapsed: 1.89s
  Avg frame time: 17.3ms
  Min: 12.1ms, Max: 24.5ms
  System latency: 2.34ms
  Compliant: ✓
```

**Press Ctrl+C to stop early if needed.**

---

## 🎬 TEST 3: VIDEO FILE INPUT (Optional)

**If you have a video file:**

```bash
# Place a video file in the data/ directory
cp your_video.mp4 "d:\VS Codes\Liam_AI\med-vision\data\"

# Run tests
python test_video_feed.py
```

**Supported formats:**
- .mp4
- .avi
- .mov
- .flv
- Any OpenCV-supported format

**Expected Output:**
```
======================================================================
TEST 3: VIDEO FILE INPUT
======================================================================
Using video file: data/sample.mp4
Video specs:
  Total frames: 450
  FPS: 30

Processing video file...
Processed 20 frames...
Processed 40 frames...
Processed 60 frames...
Processed 80 frames...
Processed 100 frames...

✓ Video file processing complete!
  Frames processed: 100
  Total time: 3.42s
  Avg frame time: 34.2ms
  Performance: ✓ Good
```

---

## 👁️ TEST 4: REAL-TIME DISPLAY WITH METRICS

**Interactive mode - shows live video with performance overlays:**

```bash
python test_video_feed.py
# Choose "y" when asked about real-time display
```

**What you'll see:**
- Live webcam feed in a window
- Real-time metrics overlaid:
  - Frame count
  - Current latency
  - FPS
  - Buffer utilization %
  - Compliance status

**Press `q` to quit**

**Example overlay:**
```
Frames: 125
Latency: 2.3ms
FPS: 29.8
Buffer: 40%
Compliant: YES
```

---

## 🔧 DETAILED VIDEO FEED TEST BREAKDOWN

### Component 1: Frame Capture

**Tests that frames are captured correctly:**

```python
import cv2
import numpy as np

# Webcam
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
# frame shape: (480, 640, 3) - height, width, channels

# Video file
cap = cv2.VideoCapture("video.mp4")
ret, frame = cap.read()

# Simulated
frame = np.random.rand(480, 640, 3).astype(np.uint8)
```

### Component 2: Frame Processing

**Tests frame addition to processor:**

```python
from src import MultimodalProcessor

processor = MultimodalProcessor()

# Process frame
success = processor.process_frame(frame)  # Should return True

# Check buffer
status = processor.get_buffer_status()
print(status['buffered_frames'])  # Should increase with each frame
```

### Component 3: Frame Synchronization

**Tests frame-text alignment:**

```python
# Add text synchronized with frames
processor.process_text_output("Diagnosis: Normal")

# Get batch with synchronized texts
batch = processor.get_batch_for_inference()
# batch['texts'] should contain aligned text outputs
```

### Component 4: Latency Measurement

**Tests real-time performance:**

```python
import time

start = time.time()
processor.process_frame(frame)
elapsed = (time.time() - start) * 1000  # ms

processor.record_processing_time(elapsed)

metrics = processor.get_performance_metrics()
print(metrics['avg_latency_ms'])  # Should be < 200ms
```

---

## 📊 INTERPRETATION OF RESULTS

### Latency Analysis

| Metric | Good | Warning | Critical |
|--------|------|---------|----------|
| Avg Frame Time | <50ms | 50-150ms | >150ms |
| Max Frame Time | <100ms | 100-180ms | >180ms |
| Target Compliance | >95% | 90-95% | <90% |

### Buffer Analysis

| Utilization | Status | Meaning |
|-------------|--------|---------|
| <30% | Good | Buffer has space for spikes |
| 30-60% | Good | Normal operation |
| 60-80% | Warning | Risk of frame drops |
| >80% | Critical | Risk of overflow |

### Performance Indicators

```
✓ Good:
  - Avg latency < 50ms
  - Max latency < 100ms
  - Buffer utilization < 60%
  - Compliant: YES

⚠️ Warning:
  - Avg latency 50-100ms
  - Max latency 100-150ms
  - Buffer utilization 60-80%
  - Occasional frame drops

✗ Critical:
  - Avg latency > 150ms
  - Max latency > 180ms
  - Buffer utilization > 80%
  - Frequent frame drops
  - Compliant: NO
```

---

## 🎯 COMPLETE VIDEO TESTING CHECKLIST

### Simulated Video Test
- [ ] Frame processing works
- [ ] Batch creation successful
- [ ] Text synchronization works
- [ ] Latency < 200ms
- [ ] Metrics display correctly

### Webcam Test (if available)
- [ ] Webcam opens successfully
- [ ] Frames capture at correct FPS
- [ ] Real-time processing works
- [ ] No frame drops
- [ ] Latency remains compliant

### Video File Test (if available)
- [ ] Video file opens
- [ ] All frames process
- [ ] Performance stays consistent
- [ ] No memory leaks
- [ ] File closes cleanly

### Real-Time Display Test (if available)
- [ ] Video displays in window
- [ ] Metrics update smoothly
- [ ] No lag visible
- [ ] Quit with 'q' works
- [ ] No errors on close

---

## 🚀 ADVANCED VIDEO TESTING

### Test Different Resolutions

```python
from src import MultimodalProcessor
import numpy as np

processor = MultimodalProcessor()

# Test 480p
for _ in range(30):
    frame_480p = np.random.rand(480, 640, 3).astype(np.uint8)
    processor.process_frame(frame_480p)

metrics = processor.get_performance_metrics()
print(f"480p avg latency: {metrics['avg_latency_ms']:.2f}ms")

# Test 720p
processor.reset()
for _ in range(30):
    frame_720p = np.random.rand(720, 1280, 3).astype(np.uint8)
    processor.process_frame(frame_720p)

metrics = processor.get_performance_metrics()
print(f"720p avg latency: {metrics['avg_latency_ms']:.2f}ms")

# Test 1080p
processor.reset()
for _ in range(30):
    frame_1080p = np.random.rand(1080, 1920, 3).astype(np.uint8)
    processor.process_frame(frame_1080p)

metrics = processor.get_performance_metrics()
print(f"1080p avg latency: {metrics['avg_latency_ms']:.2f}ms")
```

### Test Different Frame Rates

```python
from src import MultimodalProcessor

# 15 FPS
processor_15 = MultimodalProcessor(target_fps=15)
# 30 FPS
processor_30 = MultimodalProcessor(target_fps=30)
# 60 FPS
processor_60 = MultimodalProcessor(target_fps=60)
```

### Test Stress Conditions

```python
# Single processor - continuous frames
processor = MultimodalProcessor()

# Test 300 frames (10 seconds at 30 FPS)
for i in range(300):
    frame = np.random.rand(480, 640, 3).astype(np.uint8)
    processor.process_frame(frame)

    if i % 30 == 0:
        metrics = processor.get_performance_metrics()
        print(f"Frame {i}: latency {metrics['avg_latency_ms']:.2f}ms")

# Should maintain consistent performance
```

---

## ❓ TROUBLESHOOTING VIDEO TESTS

### Issue: "Cannot open webcam"

```bash
# Check if webcam is available
python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"

# Try different indices
# 0 = first camera
# 1 = second camera, etc.

# Windows: Check Device Manager for camera
# Mac: Check System Preferences > Security & Privacy
# Linux: Check /dev/video*
```

### Issue: Low FPS

```bash
# Reduce frame processing
processor = MultimodalProcessor(skip_frames=3)  # Skip more frames

# Reduce buffer size
processor = MultimodalProcessor(buffer_size=15)

# Process at lower resolution
frame = cv2.resize(frame, (320, 240))  # Lower res
```

### Issue: Frame drops

```bash
# Increase buffer
processor = MultimodalProcessor(buffer_size=50)

# Reduce batch size
processor = MultimodalProcessor(batch_size=2)

# Skip more frames
processor = MultimodalProcessor(skip_frames=3)
```

### Issue: High latency

```bash
# Check system resources
# - Close other applications
# - Check CPU/memory usage
# - Reduce video quality
# - Reduce frame rate

# In code
processor = MultimodalProcessor(
    buffer_size=20,
    batch_size=2,
    skip_frames=3
)
```

---

## 📈 PERFORMANCE OPTIMIZATION TIPS

### For Slower Systems

```python
processor = MultimodalProcessor(
    buffer_size=15,      # Smaller buffer
    batch_size=2,        # Smaller batch
    skip_frames=3,       # Skip more frames
    target_fps=15        # Lower target FPS
)
```

### For High Performance

```python
processor = MultimodalProcessor(
    buffer_size=50,      # Larger buffer for spikes
    batch_size=8,        # Larger batches
    skip_frames=1,       # Process every frame
    target_fps=60        # Higher target FPS
)
```

---

## ✅ COMPLETE TESTING FLOW

**Recommended order:**

```bash
# 1. Simulated test (2 seconds - always works)
python test_video_feed.py
# Select "n" for real-time when prompted

# 2. If you have webcam
python test_video_feed.py
# Select "y" for real-time display

# 3. If you have video file
cp your_video.mp4 "d:\VS Codes\Liam_AI\med-vision\data\sample.mp4"
python test_video_feed.py

# 4. Advanced tests
python test_advanced_video.py  # (if created)
```

---

## 🎯 SUCCESS CRITERIA

Video feed is working correctly if:

✅ **Simulated test:**
- All 30 frames processed
- Latency < 200ms
- Batch created successfully
- No errors

✅ **Webcam test (if available):**
- Webcam opens
- 50+ frames captured
- Real-time processing
- Latency < 200ms
- No frame drops

✅ **Dashboard integration:**
- Dashboard shows frame buffer status
- Metrics update in real-time
- No lag or freezing
- Video metrics visible

---

**All video tests complete and working correctly! ✅**

