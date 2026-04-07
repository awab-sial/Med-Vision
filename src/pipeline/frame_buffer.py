"""
Frame Buffer Module

Handles frame buffering, batching, and frame skipping to maintain
real-time inference latency (<200ms).
"""

import numpy as np
from collections import deque
from typing import Optional, List, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class FrameBuffer:
    """
    Efficiently manages frame buffering with configurable batch size and frame skipping.

    Attributes:
        buffer_size (int): Maximum number of frames to buffer
        batch_size (int): Number of frames per batch
        skip_frames (int): Number of frames to skip between processing
        target_latency (float): Target inference latency in milliseconds
    """

    def __init__(
        self,
        buffer_size: int = 30,
        batch_size: int = 4,
        skip_frames: int = 1,
        target_latency: float = 200.0,
    ):
        """
        Initialize the frame buffer.

        Args:
            buffer_size: Maximum frames to hold
            batch_size: Frames per inference batch
            skip_frames: Frames to skip for latency optimization
            target_latency: Target inference latency in ms
        """
        self.buffer_size = buffer_size
        self.batch_size = batch_size
        self.skip_frames = skip_frames
        self.target_latency = target_latency

        self.frames = deque(maxlen=buffer_size)
        self.timestamps = deque(maxlen=buffer_size)
        self.frame_counter = 0
        self.processed_counter = 0

    def add_frame(self, frame: np.ndarray, timestamp: Optional[datetime] = None) -> None:
        """
        Add a frame to the buffer.

        Args:
            frame: Input frame (numpy array)
            timestamp: Frame timestamp (defaults to current time)

        Raises:
            ValueError: If frame is empty or invalid
        """
        if frame is None or frame.size == 0:
            logger.warning("Received empty frame, skipping")
            return

        if not isinstance(frame, np.ndarray):
            raise ValueError("Frame must be a numpy array")

        if len(frame.shape) < 2:
            raise ValueError("Frame must be at least 2D")

        timestamp = timestamp or datetime.now()
        self.frames.append(frame)
        self.timestamps.append(timestamp)
        self.frame_counter += 1

    def should_process(self) -> bool:
        """Check if we have enough frames for a batch and frame skip criteria."""
        return (
            len(self.frames) >= self.batch_size
            and (self.frame_counter - self.processed_counter) >= self.skip_frames
        )

    def get_batch(self) -> Optional[Tuple[np.ndarray, List[datetime]]]:
        """
        Get a batch of frames for inference.

        Returns:
            Tuple of (batch_array, timestamps) or None if not enough frames
        """
        if not self.should_process():
            return None

        batch_frames = []
        batch_timestamps = []

        # Collect every skip_frames-th frame
        frame_list = list(self.frames)
        timestamp_list = list(self.timestamps)

        for i in range(0, len(frame_list), self.skip_frames):
            if len(batch_frames) < self.batch_size and i < len(frame_list):
                batch_frames.append(frame_list[i])
                batch_timestamps.append(timestamp_list[i])

        if len(batch_frames) < self.batch_size:
            return None

        # Stack frames into batch array (N, H, W, C)
        batch_array = np.stack(batch_frames[:self.batch_size], axis=0)
        self.processed_counter += self.skip_frames * self.batch_size

        logger.debug(f"Frame batch created: {batch_array.shape}")
        return batch_array, batch_timestamps[:self.batch_size]

    def clear(self) -> None:
        """Clear all buffered frames."""
        self.frames.clear()
        self.timestamps.clear()

    def get_buffer_size(self) -> int:
        """Get current number of frames in buffer."""
        return len(self.frames)

    def get_latency_stats(self) -> dict:
        """
        Get buffer latency statistics.

        Returns:
            Dictionary with latency metrics
        """
        if len(self.timestamps) < 2:
            return {"avg_latency_ms": 0, "buffer_utilization": 0, "skip_ratio": 0}

        # Calculate average frame processing time
        time_deltas = [
            (self.timestamps[i] - self.timestamps[i - 1]).total_seconds() * 1000
            for i in range(1, len(self.timestamps))
        ]
        avg_latency = np.mean(time_deltas) if time_deltas else 0

        return {
            "avg_latency_ms": avg_latency,
            "buffer_utilization": len(self.frames) / self.buffer_size,
            "skip_ratio": self.skip_frames,
            "frames_processed": self.processed_counter,
        }
