#!/usr/bin/env python
"""
Demo script showing all Med-Vision components in action.

This script demonstrates:
- Multimodal pipeline processing
- RAG retrieval
- Database operations
- Model inference
"""

import sys
from pathlib import Path
import numpy as np
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src import (
    MultimodalProcessor,
    DatabaseManager,
    RAGRetriever,
    MedicalLLMAdapter,
    VisionModelAdapter,
    setup_logging,
)

logger = setup_logging("demo", "INFO")


def demo_multimodal_pipeline():
    """Demonstrate multimodal processing pipeline."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 1: Multimodal Pipeline")
    logger.info("=" * 60)

    # Initialize processor
    processor = MultimodalProcessor(buffer_size=30, batch_size=4, skip_frames=2)
    logger.info("✓ Initialized MultimodalProcessor")

    # Simulate video frames
    logger.info("\nProcessing 10 simulated frames...")
    for i in range(10):
        frame = np.random.rand(480, 640, 3).astype(np.uint8)
        success = processor.process_frame(frame)
        logger.info(f"  Frame {i+1}: {'✓' if success else '✗'}")

    # Add synchronized text
    logger.info("\nAddding synchronized text outputs...")
    for i in range(3):
        text = f"Diagnostic result {i+1}: Normal reading"
        success = processor.process_text_output(text)
        logger.info(f"  Text {i+1}: {'✓' if success else '✗'}")

    # Get batch for inference
    logger.info("\nRetrieving batch for inference...")
    batch = processor.get_batch_for_inference()

    if batch:
        logger.info(f"  ✓ Batch shape: {batch['frames'].shape}")
        logger.info(f"  ✓ Synchronized texts: {batch['texts']}")
    else:
        logger.info("  ℹ Batch not ready yet")

    # Show performance metrics
    metrics = processor.get_performance_metrics()
    logger.info("\nPerformance Metrics:")
    logger.info(f"  Avg Latency: {metrics['avg_latency_ms']:.2f}ms")
    logger.info(f"  Latency Compliant: {metrics['latency_compliant']}")


def demo_database_operations():
    """Demonstrate database operations."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 2: Database Operations")
    logger.info("=" * 60)

    db = DatabaseManager("data/medical_records_demo.db")
    logger.info("✓ Connected to database")

    # Add a patient
    logger.info("\nAdding patient...")
    db.add_patient(
        patient_id="DEMO001",
        first_name="Demo",
        last_name="Patient",
        gender="Male",
        blood_type="O+",
    )
    logger.info("✓ Patient added")

    # Retrieve patient
    logger.info("\nRetrieving patient...")
    patient = db.get_patient("DEMO001")
    if patient:
        logger.info(f"✓ Patient found: {patient['first_name']} {patient['last_name']}")

    # Add medical history
    logger.info("\nAdding medical history...")
    db.add_medical_history(
        patient_id="DEMO001",
        diagnosis="Hypertension",
        treatment="Beta blockers",
        medications="Metoprolol, Lisinopril",
    )
    logger.info("✓ Medical history added")

    # Add diagnostic record
    logger.info("\nAdding diagnostic record...")
    db.add_diagnostic_record(
        patient_id="DEMO001",
        diagnosis_type="Blood Pressure",
        description="Elevated BP: 150/95 mmHg",
        confidence_score=0.98,
    )
    logger.info("✓ Diagnostic record added")

    # Retrieve history
    logger.info("\nRetrieving medical history...")
    history = db.get_patient_history("DEMO001")
    for record in history:
        logger.info(f"  • {record['diagnosis']}: {record['treatment']}")

    # Retrieve diagnostics
    logger.info("\nRetrieving diagnostic records...")
    diagnostics = db.get_diagnostic_records("DEMO001")
    for record in diagnostics:
        logger.info(f"  • {record['diagnosis_type']}: {record['description']}")


def demo_rag_system():
    """Demonstrate RAG retrieval system."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 3: RAG Retrieval System")
    logger.info("=" * 60)

    # Setup
    db = DatabaseManager("data/medical_records_demo.db")

    # Ensure patient exists
    patient = db.get_patient("DEMO001")
    if not patient:
        logger.warning("Patient not found. Running database demo first...")
        demo_database_operations()

    # Create RAG retriever
    rag = RAGRetriever(db, top_k=3)
    logger.info("✓ Initialized RAG retriever")

    # Build corpus
    logger.info("\nBuilding knowledge base for patient...")
    success = rag.build_corpus("DEMO001")
    if success:
        logger.info(f"✓ Corpus built with {len(rag.clinical_corpus)} documents")
    else:
        logger.warning("Could not build corpus (no data)")
        return

    # Retrieve context
    logger.info("\nRetrieving clinical context...")
    queries = [
        "What medications is the patient taking?",
        "What is the patient's diagnosis?",
        "What diagnostic tests were performed?",
    ]

    for query in queries:
        logger.info(f"\nQuery: '{query}'")
        results = rag.retrieve(query)

        if results:
            logger.info(f"✓ Found {len(results)} relevant documents:")
            for i, result in enumerate(results):
                logger.info(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:50]}...")
        else:
            logger.info("  No relevant documents found")


def demo_model_adapters():
    """Demonstrate model adapters."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 4: Model Adapters")
    logger.info("=" * 60)

    # Vision Model
    logger.info("\nVision Model Adapter:")
    vision = VisionModelAdapter()
    if vision.load():
        logger.info("✓ Vision model loaded")

        # Detect gestures
        frames = np.random.rand(2, 480, 640, 3).astype(np.uint8)
        result = vision.detect_gestures(frames)
        logger.info(f"✓ Gesture detection: {result['detections']}")
        logger.info(f"  Confidence scores: {result['confidence_scores']}")

        # Extract features
        features = vision.extract_features(frames)
        if features is not None:
            logger.info(f"✓ Features extracted: shape {features.shape}")

    # Medical LLM
    logger.info("\nMedical LLM Adapter:")
    llm = MedicalLLMAdapter()
    if llm.load():
        logger.info("✓ Medical LLM loaded")

        # Generate text
        text = llm.generate("Patient with elevated blood pressure")
        logger.info(f"✓ Generated text: {text[:60]}...")

        # Get embedding
        embedding = llm.embed("Medical diagnosis")
        if embedding is not None:
            logger.info(f"✓ Embedding generated: dimension {len(embedding)}")


def cleanup_demo_files():
    """Clean up demo database."""
    import os

    demo_db = "data/medical_records_demo.db"
    if os.path.exists(demo_db):
        os.remove(demo_db)
        logger.info(f"\n✓ Cleaned up demo database: {demo_db}")


def main():
    """Run all demos."""
    logger.info("\n")
    logger.info("╔" + "=" * 58 + "╗")
    logger.info("║" + " " * 15 + "MED-VISION SYSTEM DEMO" + " " * 21 + "║")
    logger.info("╚" + "=" * 58 + "╝")

    try:
        demo_multimodal_pipeline()
        demo_database_operations()
        demo_rag_system()
        demo_model_adapters()

        logger.info("\n" + "=" * 60)
        logger.info("ALL DEMOS COMPLETED SUCCESSFULLY!")
        logger.info("=" * 60)

        cleanup_demo_files()

    except Exception as e:
        logger.error(f"Error during demo: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
