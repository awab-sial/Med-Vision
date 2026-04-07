"""
Frame-Text Synchronizer Module

Handles synchronization between video frames and medical diagnostic text output.
"""

import numpy as np
from typing import List, Tuple, Optional, Dict
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class FrameTextSynchronizer:
    """
    Synchronizes video frames with medical diagnostic text output.

    This class ensures that diagnostic text is properly aligned with the
    corresponding video frames during multimodal processing.
    """

    def __init__(self, sync_window_ms: float = 500.0):
        """
        Initialize the synchronizer.

        Args:
            sync_window_ms: Time window for synchronization in milliseconds
        """
        self.sync_window_ms = sync_window_ms
        self.sync_pairs: List[Tuple[int, str, datetime]] = []

    def add_text_output(self, text: str, timestamp: Optional[datetime] = None) -> None:
        """
        Register a medical text output with timestamp.

        Args:
            text: Diagnostic text output
            timestamp: Output timestamp (defaults to current time)

        Raises:
            ValueError: If text is empty or invalid
        """
        if not text or not isinstance(text, str):
            raise ValueError("Text output must be a non-empty string")

        timestamp = timestamp or datetime.now()
        self.sync_pairs.append((len(self.sync_pairs), text, timestamp))
        logger.debug(f"Registered text output: {text[:50]}...")

    def find_synchronized_text(
        self, frame_timestamp: datetime, max_offset_ms: float = 100.0
    ) -> Optional[Tuple[str, float]]:
        """
        Find synchronized text for a given frame timestamp.

        Args:
            frame_timestamp: Timestamp of the frame
            max_offset_ms: Maximum time offset in milliseconds

        Returns:
            Tuple of (text, offset_ms) or None if no match found
        """
        if not self.sync_pairs:
            return None

        best_match = None
        min_offset = float("inf")

        for _, text, text_timestamp in self.sync_pairs:
            offset_ms = abs((frame_timestamp - text_timestamp).total_seconds() * 1000)

            if offset_ms <= max_offset_ms and offset_ms < min_offset:
                min_offset = offset_ms
                best_match = (text, offset_ms)

        return best_match

    def synchronize_batch(
        self,
        frame_timestamps: List[datetime],
        max_offset_ms: float = 100.0,
    ) -> List[Optional[str]]:
        """
        Synchronize a batch of frame timestamps with text outputs.

        Args:
            frame_timestamps: List of frame timestamps
            max_offset_ms: Maximum time offset for matching

        Returns:
            List of synchronized text outputs (None if no match)
        """
        if not self.sync_pairs:
            logger.warning("No text outputs registered for synchronization")
            return [None] * len(frame_timestamps)

        synchronized_texts = []
        for frame_ts in frame_timestamps:
            result = self.find_synchronized_text(frame_ts, max_offset_ms)
            synchronized_texts.append(result[0] if result else None)

        return synchronized_texts

    def get_sync_statistics(self) -> Dict:
        """
        Get synchronization statistics.

        Returns:
            Dictionary with sync metrics
        """
        if not self.sync_pairs:
            return {
                "total_pairs": 0,
                "average_offset_ms": 0,
                "sync_window_ms": self.sync_window_ms,
            }

        return {
            "total_pairs": len(self.sync_pairs),
            "sync_window_ms": self.sync_window_ms,
            "last_text_registered": self.sync_pairs[-1][2].isoformat(),
        }

    def clear(self) -> None:
        """Clear all synchronized pairs."""
        self.sync_pairs.clear()
