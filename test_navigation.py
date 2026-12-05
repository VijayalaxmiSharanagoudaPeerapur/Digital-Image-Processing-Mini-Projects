"""
Automated Streamlit Navigation Test
Verifies all navigation paths, page rendering, and state transitions using Streamlit AppTest.
"""

import sys
from streamlit.testing.v1 import AppTest

def test_full_navigation():
    print("="*60)
    print("RUNNING STREAMLIT MULTIPAGE NAVIGATION VERIFICATION")
    print("="*60)

    # 1. Start on Home
    print("[TEST] 1. Loading Homepage (Home.py)...")
    at = AppTest.from_file("Home.py").run(timeout=30)
    assert not at.exception, f"Exception on Home: {at.exception}"
    assert len(at.title) > 0, "Homepage title missing!"
    print(f"  [PASS] Homepage Title: '{at.title[0].value}'")
    print(f"  [PASS] Homepage Subheaders: {[s.value for s in at.subheader]}")

    # 2. Flow: Home -> Project 1 -> Home
    print("\n[TEST] 2. Navigation Flow: Home -> Project 1 -> Home...")
    at.switch_page("pages/1_Noise_Removal.py").run(timeout=30)
    assert not at.exception, f"Exception on Project 1: {at.exception}"
    assert len(at.title) > 0, "Project 1 title missing!"
    print(f"  [PASS] Project 1 Loaded Title: '{at.title[0].value}'")
    
    at.switch_page("Home.py").run(timeout=30)
    assert not at.exception, f"Exception returning to Home: {at.exception}"
    print(f"  [PASS] Returned to Home. Title: '{at.title[0].value}'")

    # 3. Flow: Home -> Project 2 -> Home
    print("\n[TEST] 3. Navigation Flow: Home -> Project 2 -> Home...")
    at.switch_page("pages/2_Broken_Character_Restoration.py").run(timeout=30)
    assert not at.exception, f"Exception on Project 2: {at.exception}"
    assert len(at.title) > 0, "Project 2 title missing!"
    print(f"  [PASS] Project 2 Loaded Title: '{at.title[0].value}'")

    at.switch_page("Home.py").run(timeout=30)
    assert not at.exception, f"Exception returning to Home: {at.exception}"
    print(f"  [PASS] Returned to Home. Title: '{at.title[0].value}'")

    # 4. Flow: Home -> Project 3 -> Home
    print("\n[TEST] 4. Navigation Flow: Home -> Project 3 -> Home...")
    at.switch_page("pages/3_Document_Segmentation.py").run(timeout=30)
    assert not at.exception, f"Exception on Project 3: {at.exception}"
    assert len(at.title) > 0, "Project 3 title missing!"
    print(f"  [PASS] Project 3 Loaded Title: '{at.title[0].value}'")

    at.switch_page("Home.py").run(timeout=30)
    assert not at.exception, f"Exception returning to Home: {at.exception}"
    print(f"  [PASS] Returned to Home. Title: '{at.title[0].value}'")

    # 5. Flow: Home -> Project 4 -> Home
    print("\n[TEST] 5. Navigation Flow: Home -> Project 4 -> Home...")
    at.switch_page("pages/4_Leaf_Chain_Code.py").run(timeout=30)
    assert not at.exception, f"Exception on Project 4: {at.exception}"
    assert len(at.title) > 0, "Project 4 title missing!"
    print(f"  [PASS] Project 4 Loaded Title: '{at.title[0].value}'")

    at.switch_page("Home.py").run(timeout=30)
    assert not at.exception, f"Exception returning to Home: {at.exception}"
    print(f"  [PASS] Returned to Home. Title: '{at.title[0].value}'")

    # 6. Inter-project Navigation: P1 -> P2 -> P3 -> P4 -> Home
    print("\n[TEST] 6. Direct Inter-Project Transitions (P1 -> P2 -> P3 -> P4)...")
    at.switch_page("pages/1_Noise_Removal.py").run(timeout=30)
    assert not at.exception, "Exception on P1"
    print("  [PASS] On P1")

    at.switch_page("pages/2_Broken_Character_Restoration.py").run(timeout=30)
    assert not at.exception, "Exception on P2"
    print("  [PASS] Transferred directly to P2")

    at.switch_page("pages/3_Document_Segmentation.py").run(timeout=30)
    assert not at.exception, "Exception on P3"
    print("  [PASS] Transferred directly to P3")

    at.switch_page("pages/4_Leaf_Chain_Code.py").run(timeout=30)
    assert not at.exception, "Exception on P4"
    print("  [PASS] Transferred directly to P4")

    at.switch_page("Home.py").run(timeout=30)
    assert not at.exception, "Exception returning Home"
    print("  [PASS] Returned to Home from P4")

    print("\n" + "#"*60)
    print("🎉 ALL NAVIGATION FLOW TESTS COMPLETED WITH ZERO ERRORS!")
    print("#"*60)

if __name__ == "__main__":
    test_full_navigation()
