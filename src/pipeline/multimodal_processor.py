"""
Multimodal Processor Module

Orchestrates the complete multimodal pipeline for video + text processing.
"""

import cv2
import numpy as np
from typing import Optional, Tuple, Dict, List
from datetime import datetime
import logging

from .frame_buffer import FrameBuffer
from .synchronizer import FrameTextSynchronizer

logger = logging.getLogger(__name__)


class MultimodalProcessor:
    """
    Main processor for multimodal pipeline integration.

    Handles video feed synchronization with medical diagnostic text,
    maintains real-time inference latency < 200ms.
    """

    def __init__(
        self,
        buffer_size: int = 30,
        batch_size: int = 4,
        skip_frames: int = 2,
        target_fps: int = 30,
    ):
        """
        Initialize the multimodal processor.

        Args:
            buffer_size: Frame buffer size
            batch_size: Frames per batch for inference
            skip_frames: Frame skip interval
            target_fps: Target frames per second
        """
        self.frame_buffer = FrameBuffer(
            buffer_size=buffer_size,
            batch_size=batch_size,
            skip_frames=skip_frames,
            target_latency=1000.0 / target_fps,
        )
        self.synchronizer = FrameTextSynchronizer()
        self.target_latency_ms = 200.0
        self.processing_times: List[float] = []
        self.max_timing_history = 100

    def process_frame(self, frame: np.ndarray) -> bool:
        """
        Process incoming frame.

        Args:
            frame: Input frame (BGR or grayscale)

        Returns:
            True if frame was added successfully
        """
        if frame is None or frame.size == 0:
            logger.warning("Received invalid frame")
            return False

        # Validate frame dimensions
        if len(frame.shape) < 2:
            raise ValueError("Frame must have at least 2 dimensions")

        try:
            self.frame_buffer.add_frame(frame)
            return True
        except Exception as e:
            logger.error(f"Error processing frame: {e}")
            return False

    def process_text_output(self, text: str, timestamp: Optional[datetime] = None) -> bool:
        """
        Process incoming medical diagnostic text.

        Args:
            text: Diagnostic text
            timestamp: Output timestamp

        Returns:
            True if text was registered successfully
        """
        if not text or not isinstance(text, str):
            logger.warning("Received invalid text output")
            return False

        try:
            self.synchronizer.add_text_output(text, timestamp)
            return True
        except Exception as e:
            logger.error(f"Error processing text: {e}")
            return False

    def get_batch_for_inference(self) -> Optional[Dict]:
        """
        Get synchronized batch ready for inference.

        Returns:
            Dictionary with batch data and metadata, or None
        """
        batch_data = self.frame_buffer.get_batch()
        if batch_data is None:
            return None

        frames, timestamps = batch_data

        # Synchronize frames with text
        synchronized_texts = self.synchronizer.synchronize_batch(timestamps)

        return {
            "frames": frames,  # Shape: (batch_size, H, W, C)
            "timestamps": timestamps,
            "texts": synchronized_texts,
            "batch_metadata": {
                "shape": frames.shape,
                "buffer_utilization": self.frame_buffer.get_buffer_size()
                / self.frame_buffer.buffer_size,
                "frame_indices": list(range(len(frames))),
            },
        }

    def record_processing_time(self, elapsed_ms: float) -> None:
        """
        Record inference processing time for monitoring.

        Args:
            elapsed_ms: Time elapsed in milliseconds
        """
        self.processing_times.append(elapsed_ms)
        if len(self.processing_times) > self.max_timing_history:
            self.processing_times.pop(0)

    def get_performance_metrics(self) -> Dict:
        """
        Get comprehensive performance metrics.

        Returns:
            Dictionary with latency, throughput, and buffer metrics
        """
        if not self.processing_times:
            avg_latency = 0
            max_latency = 0
        else:
            avg_latency = np.mean(self.processing_times)
            max_latency = np.max(self.processing_times)

        buffer_stats = self.frame_buffer.get_latency_stats()
        sync_stats = self.synchronizer.get_sync_statistics()

        return {
            "avg_latency_ms": float(avg_latency),
            "max_latency_ms": float(max_latency),
            "target_latency_ms": self.target_latency_ms,
            "latency_compliant": avg_latency < self.target_latency_ms,
            "buffer_utilization": buffer_stats.get("buffer_utilization", 0),
            "frames_processed": buffer_stats.get("frames_processed", 0),
            "synchronized_outputs": sync_stats.get("total_pairs", 0),
        }

    def reset(self) -> None:
        """Reset all buffers and synchronizers."""
        self.frame_buffer.clear()
        self.synchronizer.clear()
        self.processing_times.clear()

    def is_ready(self) -> bool:
        """Check if processor is ready for inference."""
        return self.frame_buffer.should_process()

    def get_buffer_status(self) -> Dict:
        """
        Get current buffer status.

        Returns:
            Dictionary with buffer information
        """
        return {
            "buffered_frames": self.frame_buffer.get_buffer_size(),
            "buffer_size": self.frame_buffer.buffer_size,
            "batch_size": self.frame_buffer.batch_size,
            "ready_for_inference": self.is_ready(),
        }
