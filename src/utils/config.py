"""
Configuration Module

Centralized configuration management.
"""

import os
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class PipelineConfig:
    """Pipeline configuration."""

    buffer_size: int = 30
    batch_size: int = 4
    skip_frames: int = 2
    target_fps: int = 30
    target_latency_ms: float = 200.0


@dataclass
class DatabaseConfig:
    """Database configuration."""

    db_path: str = "data/medical_records.db"
    timeout: int = 10
    enable_wal: bool = True


@dataclass
class RAGConfig:
    """RAG system configuration."""

    top_k: int = 3
    similarity_threshold: float = 0.3
    max_corpus_size: int = 1000


@dataclass
class ModelConfig:
    """Model configuration."""

    vision_model: str = "sign-lang-detector"
    llm_model: str = "medical-adapter"
    device: str = "cuda"
    precision: str = "fp32"


@dataclass
class AppConfig:
    """Main application configuration."""

    pipeline: PipelineConfig = None
    database: DatabaseConfig = None
    rag: RAGConfig = None
    model: ModelConfig = None
    log_level: str = "INFO"
    debug_mode: bool = False

    def __post_init__(self):
        """Initialize nested configs if not provided."""
        if self.pipeline is None:
            self.pipeline = PipelineConfig()
        if self.database is None:
            self.database = DatabaseConfig()
        if self.rag is None:
            self.rag = RAGConfig()
        if self.model is None:
            self.model = ModelConfig()

    def to_dict(self):
        """Convert config to dictionary."""
        return {
            "pipeline": asdict(self.pipeline),
            "database": asdict(self.database),
            "rag": asdict(self.rag),
            "model": asdict(self.model),
            "log_level": self.log_level,
            "debug_mode": self.debug_mode,
        }


def load_config() -> AppConfig:
    """
    Load configuration from environment variables.

    Returns:
        AppConfig instance
    """
    return AppConfig(
        pipeline=PipelineConfig(
            buffer_size=int(os.getenv("BUFFER_SIZE", 30)),
            batch_size=int(os.getenv("BATCH_SIZE", 4)),
            skip_frames=int(os.getenv("SKIP_FRAMES", 2)),
            target_fps=int(os.getenv("TARGET_FPS", 30)),
            target_latency_ms=float(os.getenv("TARGET_LATENCY_MS", 200.0)),
        ),
        database=DatabaseConfig(
            db_path=os.getenv("DB_PATH", "data/medical_records.db"),
            timeout=int(os.getenv("DB_TIMEOUT", 10)),
        ),
        rag=RAGConfig(
            top_k=int(os.getenv("RAG_TOP_K", 3)),
            similarity_threshold=float(os.getenv("RAG_SIM_THRESHOLD", 0.3)),
        ),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        debug_mode=os.getenv("DEBUG_MODE", "False").lower() == "true",
    )
