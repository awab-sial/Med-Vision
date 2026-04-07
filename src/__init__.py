"""
Med-Vision: Intelligent Clinical Assistant Orchestrator

Main package for multimodal medical AI system.
"""

from .pipeline import MultimodalProcessor, FrameBuffer, FrameTextSynchronizer
from .database import DatabaseManager
from .rag import RAGRetriever
from .models import MedicalLLMAdapter, VisionModelAdapter
from .utils import setup_logging, load_config

__version__ = "1.0.0"
__author__ = "Muhammad Awab Sial"

__all__ = [
    "MultimodalProcessor",
    "FrameBuffer",
    "FrameTextSynchronizer",
    "DatabaseManager",
    "RAGRetriever",
    "MedicalLLMAdapter",
    "VisionModelAdapter",
    "setup_logging",
    "load_config",
]
