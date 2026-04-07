"""
Streamlit Dashboard Application

Main UI for Med-Vision system monitoring and interaction.
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
import cv2
import numpy as np
from datetime import datetime
import logging

from src import (
    MultimodalProcessor,
    DatabaseManager,
    RAGRetriever,
    MedicalLLMAdapter,
    VisionModelAdapter,
    setup_logging,
    load_config,
)

# Setup logging
logger = setup_logging("dashboard", "INFO")

# Page configuration
st.set_page_config(
    page_title="Med-Vision Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
    .metric-container {
        padding: 20px;
        border-radius: 10px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    .status-ok { color: #00CC44; font-weight: bold; }
    .status-warning { color: #FF9800; font-weight: bold; }
    .status-error { color: #FF4444; font-weight: bold; }
    </style>
    """,
    unsafe_allow_html=True,
)


def initialize_session_state():
    """Initialize Streamlit session state."""
    if "config" not in st.session_state:
        st.session_state.config = load_config()
    if "processor" not in st.session_state:
        st.session_state.processor = MultimodalProcessor(
            buffer_size=st.session_state.config.pipeline.buffer_size,
            batch_size=st.session_state.config.pipeline.batch_size,
            skip_frames=st.session_state.config.pipeline.skip_frames,
        )
    if "db_manager" not in st.session_state:
        st.session_state.db_manager = DatabaseManager(
            st.session_state.config.database.db_path
        )
    if "rag_retriever" not in st.session_state:
        st.session_state.rag_retriever = RAGRetriever(
            st.session_state.db_manager, st.session_state.config.rag.top_k
        )
    if "vision_model" not in st.session_state:
        st.session_state.vision_model = VisionModelAdapter()
        st.session_state.vision_model.load()
    if "llm_model" not in st.session_state:
        st.session_state.llm_model = MedicalLLMAdapter()
        st.session_state.llm_model.load()


def render_header():
    """Render page header."""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            "<h1 style='text-align: center; color: #667eea;'>🏥 Med-Vision Dashboard</h1>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p style='text-align: center; color: #666;'>Intelligent Clinical Assistant Orchestrator</p>",
            unsafe_allow_html=True,
        )


def render_performance_metrics():
    """Render performance metrics."""
    st.subheader("📊 System Performance Metrics")

    try:
        processor = st.session_state.processor
        metrics = processor.get_performance_metrics()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Avg Latency",
                f"{metrics.get('avg_latency_ms', 0):.2f}ms",
                f"Target: {metrics.get('target_latency_ms', 200):.0f}ms",
            )

        with col2:
            st.metric(
                "Max Latency",
                f"{metrics.get('max_latency_ms', 0):.2f}ms",
            )

        with col3:
            buffer_pct = metrics.get("buffer_utilization", 0) * 100
            st.metric(
                "Buffer Utilization",
                f"{buffer_pct:.1f}%",
            )

        with col4:
            st.metric(
                "Frames Processed",
                f"{metrics.get('frames_processed', 0)}",
            )
    except Exception as e:
        st.error(f"Error rendering metrics: {e}")
        logger.error(f"Metrics rendering error: {e}")


def render_patient_section():
    """Render patient search and management section."""
    st.subheader("👤 Patient Management")

    tab1, tab2, tab3 = st.tabs(["Search", "Add Patient", "Add Medical History"])

    with tab1:
        search_query = st.text_input("Search by name or ID")
        if search_query:
            try:
                results = st.session_state.db_manager.search_patients(search_query)
                if results:
                    st.success(f"Found {len(results)} patient(s)")
                    for patient in results:
                        with st.expander(f"{patient['first_name']} {patient['last_name']} (ID: {patient['patient_id']})"):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.write(f"**DOB:** {patient.get('date_of_birth', 'N/A')}")
                                st.write(f"**Gender:** {patient.get('gender', 'N/A')}")
                            with col2:
                                st.write(f"**Blood Type:** {patient.get('blood_type', 'N/A')}")

                            # Show medical history
                            if st.button(f"View History", key=f"view_{patient['patient_id']}"):
                                history = st.session_state.db_manager.get_patient_history(
                                    patient["patient_id"]
                                )
                                if history:
                                    st.write("**Medical History:**")
                                    for record in history:
                                        st.write(f"- {record['diagnosis']}")
                else:
                    st.info("No patients found")
            except Exception as e:
                st.error(f"Error searching patients: {e}")
                logger.error(f"Patient search error: {e}")

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            patient_id = st.text_input("Patient ID")
            first_name = st.text_input("First Name")
        with col2:
            last_name = st.text_input("Last Name")
            dob = st.date_input("Date of Birth", value=None)

        col1, col2 = st.columns(2)
        with col1:
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            blood_type = st.selectbox("Blood Type", ["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"])

        if st.button("Add Patient"):
            if patient_id and first_name and last_name:
                try:
                    success = st.session_state.db_manager.add_patient(
                        patient_id=patient_id,
                        first_name=first_name,
                        last_name=last_name,
                        date_of_birth=str(dob) if dob else None,
                        gender=gender,
                        blood_type=blood_type,
                    )
                    if success:
                        st.success(f"Patient {patient_id} added successfully!")
                    else:
                        st.error("Failed to add patient (may already exist)")
                except Exception as e:
                    st.error(f"Error adding patient: {e}")
                    logger.error(f"Add patient error: {e}")
            else:
                st.error("Please fill required fields")

    with tab3:
        patient_id = st.text_input("Select Patient ID")
        if patient_id:
            diagnosis = st.text_area("Diagnosis")
            treatment = st.text_area("Treatment")
            medications = st.text_area("Medications")
            notes = st.text_area("Additional Notes")

            if st.button("Add Medical History"):
                try:
                    success = st.session_state.db_manager.add_medical_history(
                        patient_id=patient_id,
                        diagnosis=diagnosis,
                        treatment=treatment,
                        medications=medications,
                        notes=notes,
                    )
                    if success:
                        st.success("Medical history added!")
                    else:
                        st.error("Failed to add medical history")
                except Exception as e:
                    st.error(f"Error adding medical history: {e}")
                    logger.error(f"Add history error: {e}")


def render_rag_section():
    """Render RAG retrieval section."""
    st.subheader("🔍 Clinical Context Retrieval")

    patient_id = st.text_input("Retrieve context for Patient ID")

    if patient_id:
        if st.button("Build Knowledge Base"):
            with st.spinner("Building corpus..."):
                try:
                    success = st.session_state.rag_retriever.build_corpus(patient_id)
                    if success:
                        st.success("Knowledge base built!")
                    else:
                        st.error("Failed to build knowledge base")
                except Exception as e:
                    st.error(f"Error building corpus: {e}")
                    logger.error(f"Corpus build error: {e}")

        query = st.text_area("Enter clinical query")
        if query and st.button("Retrieve Context"):
            try:
                results = st.session_state.rag_retriever.retrieve(query)
                if results:
                    st.success(f"Retrieved {len(results)} relevant documents")
                    for i, result in enumerate(results):
                        with st.expander(f"Document {i+1} (Score: {result['score']:.3f})"):
                            st.write(f"**Type:** {result['source']['type']}")
                            st.write(f"**Content:** {result['text']}")
                else:
                    st.info("No relevant documents found")
            except Exception as e:
                st.error(f"Error retrieving context: {e}")
                logger.error(f"Retrieval error: {e}")


def render_vision_section():
    """Render vision processing section."""
    st.subheader("👁️ Vision Processing")

    st.info("Vision processing pipeline ready for integration with video feeds")

    col1, col2 = st.columns(2)
    with col1:
        st.write("**Frame Buffer Status**")
        buffer_stats = st.session_state.processor.get_buffer_status()
        st.json(buffer_stats)

    with col2:
        st.write("**Model Status**")
        st.write("✅ Vision Model: Loaded")
        st.write("✅ LLM Model: Loaded")


def main():
    """Main dashboard application."""
    initialize_session_state()
    render_header()

    # Sidebar
    with st.sidebar:
        st.markdown("### Navigation")
        page = st.radio(
            "Select Section",
            [
                "🏠 Overview",
                "👤 Patients",
                "🔍 RAG System",
                "👁️ Vision",
                "⚙️ Settings",
            ]
        )

    # Main content
    if page == "🏠 Overview":
        render_performance_metrics()
        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("System Status")
            st.write("✅ Pipeline: Active")
            st.write("✅ Database: Connected")
            st.write("✅ RAG Engine: Ready")
        with col2:
            st.subheader("Configuration")
            st.json(st.session_state.config.to_dict())

    elif page == "👤 Patients":
        render_patient_section()

    elif page == "🔍 RAG System":
        render_rag_section()

    elif page == "👁️ Vision":
        render_vision_section()

    elif page == "⚙️ Settings":
        st.subheader("⚙️ System Settings")
        st.write("**Current Configuration:**")
        st.json(st.session_state.config.to_dict())
        st.info("Configuration is loaded from environment variables or defaults")


if __name__ == "__main__":
    main()
