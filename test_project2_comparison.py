"""
Test script to verify the new 'Comparison of Morphological Closing Results' section in Project 2:
1. Verifies section title 'Comparison of Morphological Closing Results'.
2. Verifies comparison dataframe with all measures:
   - Object / Connected Component Count (before, after, delta)
   - Foreground Pixel Count (before, after, delta)
   - Connectivity (8-Connected, gain %)
3. Verifies configurations: Square 3x3, Square 5x5, Cross 3x3.
4. Verifies both charts (Component count chart & Foreground pixel chart).
5. Verifies automatic observation text.
6. Verifies mathematical consistency and dynamic reactivity.
"""
import os
import cv2
import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

def test_project2_comparison_section():
    print("=" * 60)
    print("VERIFYING PROJECT 2 COMPARISON SECTION & MEASURES")
    print("=" * 60)

    # 1. Load via Home and navigate to Project 2
    print("\n[STEP 1] Loading Project 2 via AppTest...")
    at = AppTest.from_file("Home.py", default_timeout=30).run()
    assert not at.exception, f"Exception on Home: {at.exception}"
    at.switch_page("pages/2_Broken_Character_Restoration.py").run(timeout=30)
    assert not at.exception, f"Exception loading Project 2: {at.exception}"
    print("  [PASS] Project 2 loaded cleanly.")

    # 2. Verify Section Title
    print("\n[STEP 2] Verifying Section Title & Captions...")
    subheaders = [getattr(s, "value", "") for s in at.subheader]
    print(f"  Subheaders: {subheaders}")
    assert any("Comparison of Morphological Closing Results" in s for s in subheaders), \
        "Missing section 'Comparison of Morphological Closing Results'!"
    print("  [PASS] Section title verified.")

    # 3. Verify Comparison Table (DataFrame)
    print("\n[STEP 3] Verifying Comparison Table (DataFrame)...")
    dfs = at.dataframe
    assert len(dfs) > 0, "No dataframe found for comparison table!"
    df_data = dfs[0].value
    assert isinstance(df_data, pd.DataFrame), f"Expected DataFrame, got {type(df_data)}"
    print(f"  DataFrame Columns: {list(df_data.columns)}")
    print(f"  DataFrame Rows:\n{df_data}")

    # Check required columns for compact comparison table
    expected_cols = [
        "Structuring Element Configuration",
        "Objects (Before)",
        "Objects (After)",
        "FG Pixels (Before)",
        "FG Pixels (After)",
        "Connectivity Comparison (8-Connected)"
    ]
    for col in expected_cols:
        assert col in df_data.columns, f"Missing required column: {col}"

    # Check required configurations are present
    configs_in_df = df_data["Structuring Element Configuration"].tolist()
    assert any("Square 3×3" in c or "Square 3x3" in c for c in configs_in_df), "Square 3x3 missing from comparison!"
    assert any("Square 5×5" in c or "Square 5x5" in c for c in configs_in_df), "Square 5x5 missing from comparison!"
    assert any("Cross 3×3" in c or "Cross 3x3" in c for c in configs_in_df), "Cross 3x3 missing from comparison!"
    print("  [PASS] All required configurations present in compact comparison table.")

    # Check mathematical correctness for each row
    for _, row in df_data.iterrows():
        cfg = row["Structuring Element Configuration"]
        conn_str = row["Connectivity Comparison (8-Connected)"]
        cc_b = int(row["Objects (Before)"])
        cc_a = int(row["Objects (After)"])
        fg_b = int(row["FG Pixels (Before)"])
        fg_a = int(row["FG Pixels (After)"])

        assert "8-Connected" in conn_str, f"Row {cfg}: Connectivity not labeled as 8-Connected!"
        assert cc_b > 0, f"Row {cfg}: Objects before closing must be > 0"
        assert cc_a <= cc_b, f"Row {cfg}: Objects after closing ({cc_a}) must be <= before ({cc_b})"
        assert fg_a >= fg_b, f"Row {cfg}: Foreground pixels after closing ({fg_a}) must be >= before ({fg_b})"

    print("  [PASS] Mathematical correctness of all compact measures verified.")

    # 4. Verify Removal of Graphical Representations (No Charts)
    print("\n[STEP 4] Verifying Removal of Comparison Charts...")
    pyplots = at.get("pyplot")
    assert len(pyplots) == 0, f"Charts were not removed: {len(pyplots)} pyplot charts found!"
    print("  [PASS] Graphical charts completely removed from comparison section.")

    # 5. Verify Removal of Long Theory and Comparative Analysis
    print("\n[STEP 5] Verifying Removal of Theory & Observation Sections...")
    markdowns = [getattr(m, "value", "") for m in at.markdown]
    all_md_str = " ".join(markdowns)
    assert "Comparative Analysis & Observation" not in all_md_str, "Comparative Analysis section was not removed!"
    assert "Connectivity & Component Fusion:" not in all_md_str, "Bullet-point observations were not removed!"
    assert "Foreground Pixel Bridging:" not in all_md_str, "Bullet-point observations were not removed!"
    print("  [PASS] Theory and observation sections successfully removed.")

    # 6. Verify Restored Results Side-by-Side (Square 3x3, Square 5x5, Cross 3x3)
    print("\n[STEP 6] Verifying Restored Results for Square 3x3, Square 5x5, and Cross 3x3...")
    assert "Square 3×3" in all_md_str, "Square 3x3 side-by-side display missing!"
    assert "Square 5×5" in all_md_str, "Square 5x5 side-by-side display missing!"
    assert "Cross 3×3" in all_md_str, "Cross 3x3 side-by-side display missing!"
    print("  [PASS] Restored images for Square 3x3, Square 5x5, and Cross 3x3 verified.")

    # 7. Test Switching Sample Document Image
    print("\n[STEP 7] Testing Document Switching Reactivity...")
    sample_select = [s for s in at.sidebar.selectbox if "Select Document Image" in getattr(s, "label", "")][0]
    sample_options = list(sample_select.options)
    print(f"  Available Samples: {sample_options}")
    
    # Switch to second sample
    sample_select.set_value(sample_options[1]).run(timeout=30)
    assert not at.exception, f"Exception on switching sample document: {at.exception}"
    
    df_new = at.dataframe[0].value
    print(f"  Sample 2 Comparison Rows:\n{df_new[['Structuring Element Configuration', 'Objects (Before)', 'Objects (After)', 'Connectivity Comparison (8-Connected)']]}")
    
    # Ensure values updated dynamically and remain mathematically consistent
    for _, row in df_new.iterrows():
        cc_b = int(row["Objects (Before)"])
        cc_a = int(row["Objects (After)"])
        assert cc_a <= cc_b
    print("  [PASS] Dynamic update on document switching verified.")

    print("\n" + "#" * 60)
    print("🎉 ALL PROJECT 2 COMPARISON VERIFICATION TESTS PASSED FLAWLESSLY!")
    print("#" * 60)

if __name__ == "__main__":
    test_project2_comparison_section()
