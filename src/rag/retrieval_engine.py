"""
RAG System Module

Implements Retrieval-Augmented Generation with SQL backend for clinical context.
"""

import numpy as np
from typing import List, Dict, Any, Optional
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..database.db_manager import DatabaseManager

logger = logging.getLogger(__name__)


class RAGRetriever:
    """
    Retrieves relevant clinical context from SQL database using TF-IDF similarity.

    Implements keyword-based retrieval augmented generation for medical context.
    """

    def __init__(self, db_manager: DatabaseManager, top_k: int = 3):
        """
        Initialize RAG retriever.

        Args:
            db_manager: DatabaseManager instance
            top_k: Number of top results to retrieve
        """
        self.db_manager = db_manager
        self.top_k = top_k
        self.vectorizer = TfidfVectorizer(
            max_features=500, ngram_range=(1, 2), stop_words="english"
        )
        self.clinical_corpus: List[str] = []
        self.corpus_sources: List[Dict[str, Any]] = []

    def build_corpus(self, patient_id: str) -> bool:
        """
        Build clinical corpus from patient history.

        Args:
            patient_id: Patient identifier

        Returns:
            True if corpus built successfully
        """
        try:
            patient = self.db_manager.get_patient(patient_id)
            if not patient:
                logger.warning(f"Patient {patient_id} not found")
                return False

            history = self.db_manager.get_patient_history(patient_id)
            diagnostics = self.db_manager.get_diagnostic_records(patient_id)

            self.clinical_corpus = []
            self.corpus_sources = []

            # Add patient demographics
            demo_text = f"{patient['first_name']} {patient['last_name']} "
            f"Gender: {patient.get('gender', 'Unknown')} "
            f"Blood Type: {patient.get('blood_type', 'Unknown')}"
            self.clinical_corpus.append(demo_text)
            self.corpus_sources.append({"type": "demographics", "data": patient})

            # Add medical history
            for record in history:
                history_text = f"{record['diagnosis']} {record.get('treatment', '')} "
                f"{record.get('medications', '')}"
                self.clinical_corpus.append(history_text)
                self.corpus_sources.append({"type": "medical_history", "data": record})

            # Add diagnostic records
            for record in diagnostics:
                diag_text = f"{record['diagnosis_type']} {record['description']}"
                self.clinical_corpus.append(diag_text)
                self.corpus_sources.append({"type": "diagnostic", "data": record})

            if self.clinical_corpus:
                try:
                    self.vectorizer.fit(self.clinical_corpus)
                    logger.info(f"Corpus built for patient {patient_id} with {len(self.clinical_corpus)} documents")
                    return True
                except ValueError:
                    logger.warning("Insufficient corpus for vectorization")
                    return False

            return False

        except Exception as e:
            logger.error(f"Error building corpus: {e}")
            return False

    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """
        Retrieve relevant clinical context for query.

        Args:
            query: Query text

        Returns:
            List of relevant documents with scores
        """
        if not self.clinical_corpus:
            logger.warning("No corpus available for retrieval")
            return []

        try:
            # Vectorize query
            query_vector = self.vectorizer.transform([query])
            corpus_vectors = self.vectorizer.transform(self.clinical_corpus)

            # Compute similarities
            similarities = cosine_similarity(query_vector, corpus_vectors)[0]

            # Get top-k indices
            top_indices = np.argsort(similarities)[-self.top_k:][::-1]

            results = []
            for idx in top_indices:
                if similarities[idx] > 0:
                    results.append(
                        {
                            "score": float(similarities[idx]),
                            "source": self.corpus_sources[idx],
                            "text": self.clinical_corpus[idx],
                        }
                    )

            logger.debug(f"Retrieved {len(results)} documents for query")
            return results

        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            return []

    def clear_corpus(self) -> None:
        """Clear clinical corpus."""
        self.clinical_corpus = []
        self.corpus_sources = []
