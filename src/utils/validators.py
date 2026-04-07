"""
Validators Module

Input validation utilities.
"""

import numpy as np
from typing import Any


def validate_frame(frame: Any) -> bool:
    """
    Validate frame input.

    Args:
        frame: Input frame

    Returns:
        True if valid
    """
    if frame is None:
        return False
    if not isinstance(frame, np.ndarray):
        return False
    if frame.size == 0:
        return False
    if len(frame.shape) < 2:
        return False
    return True


def validate_confidence_score(score: float) -> bool:
    """
    Validate confidence score (0-1).

    Args:
        score: Confidence score

    Returns:
        True if valid
    """
    return isinstance(score, (int, float)) and 0 <= score <= 1


def validate_patient_id(patient_id: Any) -> bool:
    """
    Validate patient ID.

    Args:
        patient_id: Patient identifier

    Returns:
        True if valid
    """
    return isinstance(patient_id, str) and len(patient_id.strip()) > 0
