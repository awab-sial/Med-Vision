"""
Comprehensive test suite for Med-Vision system.
"""

import pytest
import numpy as np
from datetime import datetime, timedelta
import tempfile
import sqlite3

from src import (
    FrameBuffer,
    FrameTextSynchronizer,
    MultimodalProcessor,
    DatabaseManager,
    RAGRetriever,
    MedicalLLMAdapter,
    VisionModelAdapter,
    validate_frame,
    validate_confidence_score,
    validate_patient_id,
)


class TestFrameBuffer:
    """Test frame buffer functionality."""

    def test_add_frame(self):
        """Test adding frames to buffer."""
        buffer = FrameBuffer(buffer_size=10)
        frame = np.random.rand(480, 640, 3).astype(np.uint8)
        buffer.add_frame(frame)
        assert buffer.get_buffer_size() == 1

    def test_empty_frame_rejection(self):
        """Test that empty frames are rejected."""
        buffer = FrameBuffer()
        empty_frame = np.array([])
        buffer.add_frame(empty_frame)
        assert buffer.get_buffer_size() == 0

    def test_batch_retrieval(self):
        """Test batch retrieval from buffer."""
        buffer = FrameBuffer(batch_size=4)
        for _ in range(5):
            frame = np.random.rand(480, 640, 3).astype(np.uint8)
            buffer.add_frame(frame)

        batch = buffer.get_batch()
        assert batch is not None
        frames, timestamps = batch
        assert frames.shape[0] == 4

    def test_buffer_overflow(self):
        """Test buffer max size constraint."""
        buffer = FrameBuffer(buffer_size=5)
        for _ in range(10):
            frame = np.random.rand(480, 640, 3).astype(np.uint8)
            buffer.add_frame(frame)

        assert buffer.get_buffer_size() <= 5

    def test_latency_stats(self):
        """Test latency statistics."""
        buffer = FrameBuffer()
        for _ in range(3):
            frame = np.random.rand(480, 640, 3).astype(np.uint8)
            buffer.add_frame(frame)

        stats = buffer.get_latency_stats()
        assert "avg_latency_ms" in stats
        assert "buffer_utilization" in stats


class TestFrameTextSynchronizer:
    """Test frame-text synchronization."""

    def test_add_text_output(self):
        """Test adding text outputs."""
        sync = FrameTextSynchronizer()
        sync.add_text_output("Normal ECG reading")
        assert len(sync.sync_pairs) == 1

    def test_invalid_text_rejection(self):
        """Test that invalid text is rejected."""
        sync = FrameTextSynchronizer()
        with pytest.raises(ValueError):
            sync.add_text_output("")
        with pytest.raises(ValueError):
            sync.add_text_output(None)

    def test_find_synchronized_text(self):
        """Test finding synchronized text."""
        sync = FrameTextSynchronizer()
        now = datetime.now()
        sync.add_text_output("Test diagnosis", timestamp=now)

        result = sync.find_synchronized_text(now)
        assert result is not None
        assert result[0] == "Test diagnosis"

    def test_synchronize_batch(self):
        """Test batch synchronization."""
        sync = FrameTextSynchronizer()
        now = datetime.now()

        for i in range(3):
            sync.add_text_output(f"Diagnosis {i}", timestamp=now + timedelta(milliseconds=i*100))

        timestamps = [now + timedelta(milliseconds=i*100) for i in range(3)]
        results = sync.synchronize_batch(timestamps)

        assert len(results) == 3
        assert any(r is not None for r in results)


class TestMultimodalProcessor:
    """Test multimodal processor."""

    def test_initialization(self):
        """Test processor initialization."""
        processor = MultimodalProcessor()
        assert processor.is_ready() == False

    def test_frame_processing(self):
        """Test frame processing."""
        processor = MultimodalProcessor()
        frame = np.random.rand(480, 640, 3).astype(np.uint8)
        success = processor.process_frame(frame)
        assert success == True

    def test_text_processing(self):
        """Test text processing."""
        processor = MultimodalProcessor()
        success = processor.process_text_output("Normal reading")
        assert success == True

    def test_invalid_frame_rejection(self):
        """Test that invalid frames are rejected."""
        processor = MultimodalProcessor()
        success = processor.process_frame(None)
        assert success == False

    def test_performance_metrics(self):
        """Test performance metrics generation."""
        processor = MultimodalProcessor()
        metrics = processor.get_performance_metrics()

        assert "avg_latency_ms" in metrics
        assert "max_latency_ms" in metrics
        assert "latency_compliant" in metrics

    def test_reset(self):
        """Test processor reset."""
        processor = MultimodalProcessor()
        frame = np.random.rand(480, 640, 3).astype(np.uint8)
        processor.process_frame(frame)
        processor.reset()
        assert processor.get_buffer_status()["buffered_frames"] == 0


class TestDatabaseManager:
    """Test database operations."""

    @pytest.fixture
    def db(self):
        """Create temporary database for testing."""
        with tempfile.NamedTemporaryFile(suffix=".db") as tmp:
            db_mgr = DatabaseManager(tmp.name)
            yield db_mgr

    def test_add_patient(self, db):
        """Test adding patient."""
        success = db.add_patient("P001", "John", "Doe")
        assert success == True

    def test_duplicate_patient_rejection(self, db):
        """Test that duplicate patients are rejected."""
        db.add_patient("P001", "John", "Doe")
        success = db.add_patient("P001", "Jane", "Doe")
        assert success == False

    def test_get_patient(self, db):
        """Test retrieving patient."""
        db.add_patient("P001", "John", "Doe")
        patient = db.get_patient("P001")
        assert patient is not None
        assert patient["first_name"] == "John"

    def test_add_medical_history(self, db):
        """Test adding medical history."""
        db.add_patient("P001", "John", "Doe")
        success = db.add_medical_history(
            "P001", "Hypertension", treatment="Medication", medications="Metoprolol"
        )
        assert success == True

    def test_get_patient_history(self, db):
        """Test retrieving patient history."""
        db.add_patient("P001", "John", "Doe")
        db.add_medical_history("P001", "Hypertension")
        history = db.get_patient_history("P001")
        assert len(history) > 0

    def test_add_diagnostic_record(self, db):
        """Test adding diagnostic record."""
        db.add_patient("P001", "John", "Doe")
        success = db.add_diagnostic_record(
            "P001", "ECG", "Abnormal pattern", confidence_score=0.85
        )
        assert success == True

    def test_invalid_confidence_score(self, db):
        """Test that invalid confidence scores are rejected."""
        db.add_patient("P001", "John", "Doe")
        with pytest.raises(ValueError):
            db.add_diagnostic_record("P001", "ECG", "Test", confidence_score=1.5)

    def test_search_patients(self, db):
        """Test patient search."""
        db.add_patient("P001", "John", "Doe")
        db.add_patient("P002", "Jane", "Smith")

        results = db.search_patients("John")
        assert len(results) == 1
        assert results[0]["first_name"] == "John"

    def test_delete_patient(self, db):
        """Test patient deletion."""
        db.add_patient("P001", "John", "Doe")
        db.add_medical_history("P001", "Hypertension")

        success = db.delete_patient("P001")
        assert success == True

        patient = db.get_patient("P001")
        assert patient is None


class TestRAGRetriever:
    """Test RAG system."""

    @pytest.fixture
    def setup(self):
        """Setup RAG retriever with test data."""
        with tempfile.NamedTemporaryFile(suffix=".db") as tmp:
            db_mgr = DatabaseManager(tmp.name)
            db_mgr.add_patient("P001", "John", "Doe")
            db_mgr.add_medical_history(
                "P001", "Type 2 Diabetes", treatment="Insulin therapy", medications="Metformin"
            )
            db_mgr.add_diagnostic_record("P001", "Blood Test", "Elevated glucose levels", 0.92)

            retriever = RAGRetriever(db_mgr, top_k=3)
            yield retriever, db_mgr

    def test_build_corpus(self, setup):
        """Test corpus building."""
        retriever, db_mgr = setup
        success = retriever.build_corpus("P001")
        assert success == True
        assert len(retriever.clinical_corpus) > 0

    def test_retrieve(self, setup):
        """Test document retrieval."""
        retriever, db_mgr = setup
        retriever.build_corpus("P001")

        results = retriever.retrieve("What is the patient's diagnosis?")
        assert len(results) >= 0

    def test_clear_corpus(self, setup):
        """Test corpus clearing."""
        retriever, db_mgr = setup
        retriever.build_corpus("P001")
        retriever.clear_corpus()
        assert len(retriever.clinical_corpus) == 0


class TestModelAdapters:
    """Test model adapters."""

    def test_medical_llm_loading(self):
        """Test LLM model loading."""
        llm = MedicalLLMAdapter()
        success = llm.load()
        assert success == True
        assert llm.is_loaded == True

    def test_llm_generation(self):
        """Test LLM text generation."""
        llm = MedicalLLMAdapter()
        llm.load()
        text = llm.generate("Diagnose hypertension")
        assert len(text) > 0

    def test_llm_embedding(self):
        """Test LLM embeddings."""
        llm = MedicalLLMAdapter()
        llm.load()
        embedding = llm.embed("Medical text")
        assert embedding is not None
        assert len(embedding) > 0

    def test_vision_model_loading(self):
        """Test vision model loading."""
        vision = VisionModelAdapter()
        success = vision.load()
        assert success == True
        assert vision.is_loaded == True

    def test_gesture_detection(self):
        """Test gesture detection."""
        vision = VisionModelAdapter()
        vision.load()

        frames = np.random.rand(4, 480, 640, 3).astype(np.uint8)
        result = vision.detect_gestures(frames)

        assert "detections" in result
        assert "confidence_scores" in result
        assert len(result["detections"]) == 4

    def test_feature_extraction(self):
        """Test feature extraction."""
        vision = VisionModelAdapter()
        vision.load()

        frames = np.random.rand(4, 480, 640, 3).astype(np.uint8)
        features = vision.extract_features(frames)

        assert features is not None
        assert features.shape[0] == 4


class TestValidators:
    """Test validation functions."""

    def test_validate_frame(self):
        """Test frame validation."""
        valid_frame = np.random.rand(480, 640, 3)
        assert validate_frame(valid_frame) == True

        assert validate_frame(None) == False
        assert validate_frame(np.array([])) == False

    def test_validate_confidence_score(self):
        """Test confidence score validation."""
        assert validate_confidence_score(0.5) == True
        assert validate_confidence_score(0) == True
        assert validate_confidence_score(1) == True
        assert validate_confidence_score(1.5) == False
        assert validate_confidence_score(-0.1) == False

    def test_validate_patient_id(self):
        """Test patient ID validation."""
        assert validate_patient_id("P001") == True
        assert validate_patient_id("") == False
        assert validate_patient_id(None) == False


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
