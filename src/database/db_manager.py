"""
Database Management Module

Handles SQL database operations for patient history and medical records.
"""

import sqlite3
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Manages SQLite database operations for patient records and medical history.

    Provides connection pooling, context managers, and comprehensive error handling.
    """

    def __init__(self, db_path: str = "medical_records.db"):
        """
        Initialize database manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_exists()
        self._initialize_schema()

    def _ensure_db_exists(self) -> None:
        """Ensure database file exists."""
        db_file = Path(self.db_path)
        db_file.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections.

        Yields:
            sqlite3.Connection object
        """
        conn = None
        try:
            conn = sqlite3.connect(self.db_path, timeout=10)
            conn.row_factory = sqlite3.Row
            yield conn
            conn.commit()
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def _initialize_schema(self) -> None:
        """Initialize database schema if not exists."""
        schema_sql = """
        CREATE TABLE IF NOT EXISTS patients (
            patient_id TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            date_of_birth TEXT,
            gender TEXT,
            blood_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS medical_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            diagnosis TEXT,
            treatment TEXT,
            medications TEXT,
            visit_date TIMESTAMP,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        );

        CREATE TABLE IF NOT EXISTS diagnostic_records (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            diagnosis_type TEXT,
            description TEXT,
            confidence_score REAL,
            imaging_path TEXT,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        );

        CREATE INDEX IF NOT EXISTS idx_patient_id ON medical_history(patient_id);
        CREATE INDEX IF NOT EXISTS idx_diagnostic_patient ON diagnostic_records(patient_id);
        """

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executescript(schema_sql)
            logger.info("Database schema initialized")

    def add_patient(
        self,
        patient_id: str,
        first_name: str,
        last_name: str,
        date_of_birth: Optional[str] = None,
        gender: Optional[str] = None,
        blood_type: Optional[str] = None,
    ) -> bool:
        """
        Add a new patient record.

        Args:
            patient_id: Unique patient identifier
            first_name: Patient first name
            last_name: Patient last name
            date_of_birth: Optional birth date
            gender: Optional gender
            blood_type: Optional blood type

        Returns:
            True if successful
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO patients
                    (patient_id, first_name, last_name, date_of_birth, gender, blood_type)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (patient_id, first_name, last_name, date_of_birth, gender, blood_type),
                )
                logger.info(f"Patient {patient_id} added successfully")
                return True
        except sqlite3.IntegrityError:
            logger.warning(f"Patient {patient_id} already exists")
            return False
        except Exception as e:
            logger.error(f"Error adding patient: {e}")
            raise

    def get_patient(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve patient information.

        Args:
            patient_id: Patient identifier

        Returns:
            Patient record as dictionary or None
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM patients WHERE patient_id = ?", (patient_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Error retrieving patient: {e}")
            return None

    def add_medical_history(
        self,
        patient_id: str,
        diagnosis: str,
        treatment: Optional[str] = None,
        medications: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> bool:
        """
        Add medical history record for patient.

        Args:
            patient_id: Patient identifier
            diagnosis: Diagnosis description
            treatment: Treatment description
            medications: Medications prescribed
            notes: Additional notes

        Returns:
            True if successful
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO medical_history
                    (patient_id, diagnosis, treatment, medications, notes)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (patient_id, diagnosis, treatment, medications, notes),
                )
                logger.info(f"Medical history added for patient {patient_id}")
                return True
        except Exception as e:
            logger.error(f"Error adding medical history: {e}")
            raise

    def get_patient_history(self, patient_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve complete medical history for patient.

        Args:
            patient_id: Patient identifier

        Returns:
            List of medical history records
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT * FROM medical_history
                    WHERE patient_id = ?
                    ORDER BY visit_date DESC
                    """,
                    (patient_id,),
                )
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Error retrieving patient history: {e}")
            return []

    def add_diagnostic_record(
        self,
        patient_id: str,
        diagnosis_type: str,
        description: str,
        confidence_score: float,
        imaging_path: Optional[str] = None,
    ) -> bool:
        """
        Add diagnostic record.

        Args:
            patient_id: Patient identifier
            diagnosis_type: Type of diagnosis
            description: Diagnosis description
            confidence_score: Confidence score (0-1)
            imaging_path: Optional path to imaging data

        Returns:
            True if successful
        """
        if not (0 <= confidence_score <= 1):
            raise ValueError("Confidence score must be between 0 and 1")

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO diagnostic_records
                    (patient_id, diagnosis_type, description, confidence_score, imaging_path)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (patient_id, diagnosis_type, description, confidence_score, imaging_path),
                )
                logger.info(f"Diagnostic record added for patient {patient_id}")
                return True
        except Exception as e:
            logger.error(f"Error adding diagnostic record: {e}")
            raise

    def get_diagnostic_records(self, patient_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve diagnostic records for patient.

        Args:
            patient_id: Patient identifier

        Returns:
            List of diagnostic records
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT * FROM diagnostic_records
                    WHERE patient_id = ?
                    ORDER BY recorded_at DESC
                    """,
                    (patient_id,),
                )
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Error retrieving diagnostic records: {e}")
            return []

    def search_patients(self, query: str) -> List[Dict[str, Any]]:
        """
        Search patients by name.

        Args:
            query: Search query

        Returns:
            List of matching patient records
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                search_term = f"%{query}%"
                cursor.execute(
                    """
                    SELECT * FROM patients
                    WHERE first_name LIKE ? OR last_name LIKE ? OR patient_id LIKE ?
                    """,
                    (search_term, search_term, search_term),
                )
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Error searching patients: {e}")
            return []

    def delete_patient(self, patient_id: str) -> bool:
        """
        Delete patient and related records.

        Args:
            patient_id: Patient identifier

        Returns:
            True if successful
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM medical_history WHERE patient_id = ?", (patient_id,))
                cursor.execute(
                    "DELETE FROM diagnostic_records WHERE patient_id = ?", (patient_id,)
                )
                cursor.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))
                logger.info(f"Patient {patient_id} and related records deleted")
                return True
        except Exception as e:
            logger.error(f"Error deleting patient: {e}")
            raise
