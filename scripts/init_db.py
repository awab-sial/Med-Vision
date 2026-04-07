#!/usr/bin/env python
"""
Initialization script for Med-Vision database and sample data.

Run this script to set up a development environment with sample patient records.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import DatabaseManager
from src.utils import setup_logging

logger = setup_logging("init_db", "INFO")


def initialize_database():
    """Initialize database with sample data."""
    logger.info("Initializing Med-Vision database...")

    # Create database manager
    db = DatabaseManager("data/medical_records.db")
    logger.info("✓ Database schema created")

    # Add sample patients
    sample_patients = [
        ("P001", "John", "Doe", "1980-05-15", "Male", "O+"),
        ("P002", "Jane", "Smith", "1975-03-22", "Female", "A+"),
        ("P003", "Michael", "Johnson", "1985-11-08", "Male", "B+"),
        ("P004", "Sarah", "Williams", "1990-07-19", "Female", "O-"),
        ("P005", "Robert", "Brown", "1978-09-03", "Male", "AB+"),
    ]

    for patient_id, fname, lname, dob, gender, blood in sample_patients:
        success = db.add_patient(
            patient_id=patient_id,
            first_name=fname,
            last_name=lname,
            date_of_birth=dob,
            gender=gender,
            blood_type=blood,
        )
        if success:
            logger.info(f"✓ Added patient: {fname} {lname} ({patient_id})")
        else:
            logger.warning(f"Patient already exists: {patient_id}")

    # Add sample medical history
    medical_records = [
        ("P001", "Type 2 Diabetes", "Insulin therapy", "Metformin, Lisinopril"),
        ("P001", "Hypertension", "Lifestyle modification", "Amlodipine"),
        ("P002", "Asthma", "Inhalers", "Albuterol, Fluticasone"),
        ("P003", "COPD", "Bronchodilators", "Tiotropium"),
        ("P004", "Hypothyroidism", "Hormone replacement", "Levothyroxine"),
    ]

    for patient_id, diagnosis, treatment, medications in medical_records:
        success = db.add_medical_history(
            patient_id=patient_id,
            diagnosis=diagnosis,
            treatment=treatment,
            medications=medications,
        )
        if success:
            logger.info(f"✓ Added medical history for {patient_id}: {diagnosis}")

    # Add sample diagnostic records
    diagnostic_records = [
        ("P001", "Blood Test", "Elevated glucose levels", 0.92),
        ("P001", "ECG", "Normal sinus rhythm", 0.98),
        ("P002", "Chest X-ray", "Clear lungs", 0.95),
        ("P003", "Spirometry", "Reduced FEV1", 0.87),
    ]

    for patient_id, diag_type, description, confidence in diagnostic_records:
        success = db.add_diagnostic_record(
            patient_id=patient_id,
            diagnosis_type=diag_type,
            description=description,
            confidence_score=confidence,
        )
        if success:
            logger.info(f"✓ Added diagnostic record for {patient_id}: {diag_type}")

    logger.info("\n" + "=" * 50)
    logger.info("Database initialization complete!")
    logger.info("=" * 50)
    logger.info(f"\nSample Data Summary:")
    logger.info(f"- Patients added: {len(sample_patients)}")
    logger.info(f"- Medical records: {len(medical_records)}")
    logger.info(f"- Diagnostic records: {len(diagnostic_records)}")
    logger.info(f"\nDatabase location: data/medical_records.db")
    logger.info(f"\nTo use in dashboard: streamlit run dashboard/app.py")


if __name__ == "__main__":
    try:
        initialize_database()
    except Exception as e:
        logger.error(f"Error during initialization: {e}", exc_info=True)
        sys.exit(1)
