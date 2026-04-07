"""Complete test runner - runs all tests in sequence."""

import sys
from pathlib import Path
import subprocess
import time

sys.path.insert(0, str(Path(__file__).parent))

print("\n" + "=" * 70)
print("COMPLETE MED-VISION TEST SUITE")
print("=" * 70)

start_time = time.time()
test_results = []

# Test 1: Unit Tests
print("\n" + "-" * 70)
print("[1/4] Running Unit Tests (pytest)")
print("-" * 70)
try:
    result = subprocess.run(
        ["pytest", "tests/", "-v", "--tb=short"],
        capture_output=False,
        timeout=60
    )
    test_results.append(("Unit Tests", result.returncode == 0))
except Exception as e:
    print(f"✗ Error running unit tests: {e}")
    test_results.append(("Unit Tests", False))

# Test 2: Demo Script
print("\n" + "-" * 70)
print("[2/4] Running Demo Script")
print("-" * 70)
try:
    result = subprocess.run(
        ["python", "scripts/run_demo.py"],
        capture_output=False,
        timeout=30
    )
    test_results.append(("Demo Script", result.returncode == 0))
except Exception as e:
    print(f"✗ Error running demo: {e}")
    test_results.append(("Demo Script", False))

# Test 3: Database Manual Tests
print("\n" + "-" * 70)
print("[3/4] Running Database Tests")
print("-" * 70)
try:
    result = subprocess.run(
        ["python", "test_database_manual.py"],
        capture_output=False,
        timeout=30
    )
    test_results.append(("Database Tests", result.returncode == 0))
except Exception as e:
    print(f"✗ Error running database tests: {e}")
    test_results.append(("Database Tests", False))

# Test 4: Pipeline Manual Tests
print("\n" + "-" * 70)
print("[4/4] Running Pipeline Tests")
print("-" * 70)
try:
    result = subprocess.run(
        ["python", "test_pipeline_manual.py"],
        capture_output=False,
        timeout=30
    )
    test_results.append(("Pipeline Tests", result.returncode == 0))
except Exception as e:
    print(f"✗ Error running pipeline tests: {e}")
    test_results.append(("Pipeline Tests", False))

# Test 5: RAG Manual Tests
print("\n" + "-" * 70)
print("[5/5] Running RAG Tests")
print("-" * 70)
try:
    result = subprocess.run(
        ["python", "test_rag_manual.py"],
        capture_output=False,
        timeout=30
    )
    test_results.append(("RAG Tests", result.returncode == 0))
except Exception as e:
    print(f"✗ Error running RAG tests: {e}")
    test_results.append(("RAG Tests", False))

# Summary
elapsed = time.time() - start_time
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print(f"{'Test Name':<30} {'Status':<15} {'Result'}")
print("-" * 70)

passed = 0
for test_name, success in test_results:
    status = "PASSED" if success else "FAILED"
    symbol = "✓" if success else "✗"
    print(f"{test_name:<30} {symbol} {status:<13}")
    if success:
        passed += 1

print("-" * 70)
print(f"Total: {passed}/{len(test_results)} tests passed")
print(f"Time: {elapsed:.2f} seconds")
print("=" * 70)

if passed == len(test_results):
    print("\n✓ ALL TESTS PASSED - System is working correctly!")
    sys.exit(0)
else:
    print(f"\n✗ {len(test_results) - passed} test(s) failed")
    sys.exit(1)
