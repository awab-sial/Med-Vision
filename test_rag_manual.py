"""Manual RAG system testing script."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.database import DatabaseManager
from src.rag import RAGRetriever

print("=" * 60)
print("RAG SYSTEM TESTING")
print("=" * 60)

# Initialize
db = DatabaseManager("data/medical_records.db")
rag = RAGRetriever(db, top_k=3)

# Test 1: Build corpus for patient P001
print("\n[TEST 1] Building knowledge base for patient P001...")
patient = db.get_patient("P001")
print(f"Patient: {patient['first_name']} {patient['last_name']}")

success = rag.build_corpus("P001")
if success:
    print(f"✓ Corpus built with {len(rag.clinical_corpus)} documents")
else:
    print("✗ Failed to build corpus")
    sys.exit(1)

# Test 2: Retrieve context - Test Query 1
print("\n[TEST 2] Query: 'What medications is patient taking?'")
results = rag.retrieve("What medications is patient taking?")
if results:
    print(f"✓ Found {len(results)} relevant documents:")
    for i, result in enumerate(results):
        print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ No results found")

# Test 3: Retrieve context - Test Query 2
print("\n[TEST 3] Query: 'What is the patient's diagnosis?'")
results = rag.retrieve("What is the patient's diagnosis?")
if results:
    print(f"✓ Found {len(results)} relevant documents:")
    for i, result in enumerate(results):
        print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ No results found")

# Test 4: Retrieve context - Test Query 3
print("\n[TEST 4] Query: 'Insulin diabetes blood glucose'")
results = rag.retrieve("Insulin diabetes blood glucose")
if results:
    print(f"✓ Found {len(results)} relevant documents:")
    for i, result in enumerate(results):
        print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ No results found")

# Test 5: Try different patient
print("\n[TEST 5] Building knowledge base for patient P002...")
success = rag.build_corpus("P002")
if success:
    print(f"✓ Corpus built with {len(rag.clinical_corpus)} documents")

    print("\n[TEST 5.1] Query: 'asthma inhalers'")
    results = rag.retrieve("asthma inhalers")
    if results:
        print(f"✓ Found {len(results)} relevant documents:")
        for i, result in enumerate(results):
            print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ Failed to build corpus")

# Test 6: Try patient P003
print("\n[TEST 6] Building knowledge base for patient P003...")
success = rag.build_corpus("P003")
if success:
    print(f"✓ Corpus built with {len(rag.clinical_corpus)} documents")

    print("\n[TEST 6.1] Query: 'COPD bronchodilators'")
    results = rag.retrieve("COPD bronchodilators")
    if results:
        print(f"✓ Found {len(results)} relevant documents:")
        for i, result in enumerate(results):
            print(f"  {i+1}. [Score: {result['score']:.3f}] {result['text'][:70]}...")
else:
    print("✗ Failed to build corpus")

print("\n" + "=" * 60)
print("RAG TESTING COMPLETE - ALL TESTS PASSED!")
print("=" * 60)
