"""
Video Feed Testing for Med-Vision Multimodal Pipeline

This script tests real video input from:
1. Webcam (live)
2. Video file
3. Simulated frames
"""

import sys
from pathlib import Path
import numpy as np
import cv2
from datetime import datetime, timedelta
import time

sys.path.insert(0, str(Path(__file__).parent))

from src import MultimodalProcessor, setup_logging

logger = setup_logging("video_test", "INFO")


def test_simulated_video():
    """Test with simulated video frames (no hardware needed)."""
    print("\n" + "=" * 70)
    print("TEST 1: SIMULATED VIDEO FRAMES")
    print("=" * 70)

    processor = MultimodalProcessor(buffer_size=30, batch_size=4, skip_frames=2)
    logger.info("Initialized multimodal processor")

    # Simulate video stream - 30 frames at 30 FPS
    logger.info("Simulating 30 video frames at 30 FPS...")

    start_time = time.time()
    frame_times = []

    for frame_num in range(30):
        # Simulate frame capture
        frame = np.random.rand(480, 640, 3).astype(np.uint8)
        frame_start = time.time()

        # Process frame
        success = processor.process_frame(frame)

        # Simulate text output every 5 frames
        if frame_num % 5 == 0:
            text = f"Diagnostic output {frame_num // 5}: Normal reading"
            processor.process_text_output(text)
            logger.info(f"Added text output: {text}")

        frame_elapsed = (time.time() - frame_start) * 1000
        frame_times.append(frame_elapsed)

        logger.info(f"Frame {frame_num+1}/30: {frame_elapsed:.2f}ms - {'✓' if success else '✗'}")

        # Simulate real-time (30 FPS = 33ms per frame)
        time.sleep(0.02)

    total_time = time.time() - start_time

    # Get batch for inference
    logger.info("\nRetrieving inference batch...")
    batch = processor.get_batch_for_inference()

    if batch:
        logger.info(f"✓ Batch ready for inference:")
        logger.info(f"  - Shape: {batch['frames'].shape}")
        logger.info(f"  - Texts: {batch['texts']}")
    else:
        logger.info("Note: Batch not ready (expected if not enough frames)")

    # Performance metrics
    metrics = processor.get_performance_metrics()
    logger.info("\nPerformance Metrics:")
    logger.info(f"  Total time: {total_time:.2f}s")
    logger.info(f"  Frames processed: {len(frame_times)}")
    logger.info(f"  Avg frame time: {np.mean(frame_times):.2f}ms")
    logger.info(f"  Min frame time: {np.min(frame_times):.2f}ms")
    logger.info(f"  Max frame time: {np.max(frame_times):.2f}ms")
    logger.info(f"  System avg latency: {metrics['avg_latency_ms']:.2f}ms")
    logger.info(f"  System max latency: {metrics['max_latency_ms']:.2f}ms")
    logger.info(f"  Latency compliant (<200ms): {'✓ Yes' if metrics['latency_compliant'] else '✗ No'}")
    logger.info(f"  Buffer utilization: {metrics['buffer_utilization']:.1%}")


def test_webcam_video():
    """Test with real webcam input."""
    print("\n" + "=" * 70)
    print("TEST 2: REAL WEBCAM INPUT")
    print("=" * 70)

    try:
        cap = cv2.VideoCapture(0)  # 0 = default webcam

        if not cap.isOpened():
            logger.error("Cannot open webcam!")
            print("\n⚠️  Webcam not available. Skipping this test.")
            print("   (This is normal if you're on a server without a camera)")
            return

        logger.info("Webcam opened successfully")

        # Get webcam properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        logger.info(f"Webcam specs:")
        logger.info(f"  Resolution: {width}x{height}")
        logger.info(f"  FPS: {fps}")

        processor = MultimodalProcessor(
            buffer_size=30,
            batch_size=4,
            skip_frames=2,
            target_fps=int(fps) if fps > 0 else 30
        )
        logger.info("Initialized multimodal processor")

        # Capture 50 frames
        logger.info("\nCapturing 50 frames from webcam...")
        logger.info("(Press Ctrl+C to stop early)")

        start_time = time.time()
        frame_times = []
        frame_count = 0

        try:
            while frame_count < 50:
                frame_start = time.time()
                ret, frame = cap.read()

                if not ret:
                    logger.warning("Failed to read frame")
                    break

                # Resize to standard size for processing
                frame = cv2.resize(frame, (640, 480))

                # Process frame
                success = processor.process_frame(frame)

                # Add text every 10 frames
                if frame_count % 10 == 0:
                    processor.process_text_output(f"Webcam frame {frame_count}: Live input")

                frame_elapsed = (time.time() - frame_start) * 1000
                frame_times.append(frame_elapsed)
                frame_count += 1

                if frame_count % 10 == 0:
                    logger.info(f"Captured {frame_count} frames...")

        except KeyboardInterrupt:
            logger.info("Stopped by user")

        cap.release()

        total_time = time.time() - start_time

        # Performance metrics
        logger.info(f"\n✓ Webcam test complete!")
        logger.info(f"  Frames captured: {frame_count}")
        logger.info(f"  Time elapsed: {total_time:.2f}s")
        logger.info(f"  Avg frame time: {np.mean(frame_times):.2f}ms")
        logger.info(f"  Min: {np.min(frame_times):.2f}ms, Max: {np.max(frame_times):.2f}ms")

        metrics = processor.get_performance_metrics()
        logger.info(f"  System latency: {metrics['avg_latency_ms']:.2f}ms")
        logger.info(f"  Compliant: {'✓' if metrics['latency_compliant'] else '✗'}")

    except Exception as e:
        logger.error(f"Webcam test error: {e}")


def test_video_file():
    """Test with video file input."""
    print("\n" + "=" * 70)
    print("TEST 3: VIDEO FILE INPUT")
    print("=" * 70)

    # Try to find a sample video file
    video_paths = [
        "data/sample.mp4",
        "data/test.mp4",
        "sample.mp4",
        "test.mp4",
    ]

    video_file = None
    for path in video_paths:
        if Path(path).exists():
            video_file = path
            break

    if not video_file:
        logger.info("No video file found. Skipping file input test.")
        logger.info("To test with a video file, place a .mp4 file in the data/ directory")
        return

    logger.info(f"Using video file: {video_file}")

    cap = cv2.VideoCapture(video_file)

    if not cap.isOpened():
        logger.error(f"Cannot open video file: {video_file}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    logger.info(f"Video specs:")
    logger.info(f"  Total frames: {total_frames}")
    logger.info(f"  FPS: {fps}")

    processor = MultimodalProcessor(
        buffer_size=30,
        batch_size=4,
        skip_frames=2,
        target_fps=int(fps)
    )

    logger.info("Processing video file...")

    frame_count = 0
    frame_times = []
    start_time = time.time()

    try:
        while frame_count < min(100, total_frames):  # Process up to 100 frames
            frame_start = time.time()
            ret, frame = cap.read()

            if not ret:
                break

            frame = cv2.resize(frame, (640, 480))
            processor.process_frame(frame)

            if frame_count % 10 == 0:
                processor.process_text_output(f"Video frame {frame_count}")

            frame_elapsed = (time.time() - frame_start) * 1000
            frame_times.append(frame_elapsed)
            frame_count += 1

            if frame_count % 20 == 0:
                logger.info(f"Processed {frame_count} frames...")

    finally:
        cap.release()

    total_time = time.time() - start_time

    logger.info(f"✓ Video file processing complete!")
    logger.info(f"  Frames processed: {frame_count}")
    logger.info(f"  Total time: {total_time:.2f}s")
    logger.info(f"  Avg frame time: {np.mean(frame_times):.2f}ms")
    logger.info(f"  Performance: {'✓ Good' if np.mean(frame_times) < 200 else '✗ Slow'}")


def test_real_time_display():
    """Test with real-time video display and frame rate monitoring."""
    print("\n" + "=" * 70)
    print("TEST 4: REAL-TIME DISPLAY WITH METRICS")
    print("=" * 70)

    try:
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("\n⚠️  Webcam not available.")
            return

        logger.info("Starting real-time video with metrics...")
        logger.info("Press 'q' to quit")

        processor = MultimodalProcessor()
        frame_count = 0
        start_time = time.time()

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Resize
            frame = cv2.resize(frame, (640, 480))

            # Process
            processor.process_frame(frame)
            frame_count += 1

            # Add text periodically
            if frame_count % 30 == 0:
                processor.process_text_output(f"Frame {frame_count}: Live analysis")

            # Get metrics
            metrics = processor.get_performance_metrics()

            # Display on frame
            text = [
                f"Frames: {frame_count}",
                f"Latency: {metrics['avg_latency_ms']:.1f}ms",
                f"FPS: {frame_count / (time.time() - start_time):.1f}",
                f"Buffer: {metrics['buffer_utilization']:.0%}",
                f"Compliant: {'YES' if metrics['latency_compliant'] else 'NO'}"
            ]

            y_offset = 30
            for text_line in text:
                cv2.putText(frame, text_line, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                y_offset += 30

            # Display frame
            cv2.imshow("Med-Vision Real-Time Test", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

        logger.info(f"✓ Real-time test complete!")
        logger.info(f"  Total frames: {frame_count}")
        logger.info(f"  Average FPS: {frame_count / (time.time() - start_time):.1f}")

    except Exception as e:
        logger.error(f"Real-time display error: {e}")


def main():
    """Run all video feed tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "MED-VISION VIDEO FEED TESTING" + " " * 23 + "║")
    print("╚" + "=" * 68 + "╝")

    # Test 1: Simulated (always works)
    test_simulated_video()

    # Test 2: Webcam (if available)
    test_webcam_video()

    # Test 3: Video file (if available)
    test_video_file()

    # Ask if user wants real-time display
    print("\n" + "-" * 70)
    response = input("\nWould you like to run real-time display test? (y/n): ").strip().lower()
    if response == 'y':
        test_real_time_display()

    print("\n" + "=" * 70)
    print("✓ VIDEO FEED TESTING COMPLETE!")
    print("=" * 70)


if __name__ == "__main__":
    main()
