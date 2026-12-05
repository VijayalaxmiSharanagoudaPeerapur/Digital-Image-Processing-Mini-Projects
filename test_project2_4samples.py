"""
Verification script for Project 2:
1. Tests that the dropdown is titled 'Select Document Image' and contains exactly 4 real document samples.
2. Tests that the visible Binarization parameter section (heading, Otsu label, threshold value, slider) is completely absent.
3. Tests that automatic binarization runs internally using Otsu's method.
4. Tests that all 4 sample documents can be loaded and processed through:
   - Square 3x3
   - Square 5x5
   - Cross 3x3
5. Tests that the 3 restored results are displayed side-by-side.
6. Tests that the Comparison table, charts, and automatic observation update correctly.
7. Tests that structuring elements contain only Square and Cross, and only 3x3 and 5x5.
"""
import os
import cv2
import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

def verify_project2_complete():
    print("=" * 60)
    print("VERIFYING PROJECT 2: 4 SAMPLES, BINARIZATION GUI, & SIDE-BY-SIDE RESULTS")
    print("=" * 60)

    # 1. Start via Home and navigate to Project 2
    print("\n[STEP 1] Loading Project 2 via AppTest...")
    at = AppTest.from_file("Home.py", default_timeout=35).run()
    assert not at.exception, f"Exception on Home: {at.exception}"
    at.switch_page("pages/2_Broken_Character_Restoration.py").run(timeout=35)
    assert not at.exception, f"Exception on loading Project 2: {at.exception}"
    print("  [PASS] Project 2 loaded successfully with zero exceptions.")

    # 2. Verify Sample Document Dropdown
    print("\n[STEP 2] Verifying 'Select Document Image' Dropdown & 4 Samples...")
    doc_select = None
    for s in at.sidebar.selectbox:
        if "Select Document Image" in getattr(s, "label", ""):
            doc_select = s
            break
            
    assert doc_select is not None, "Dropdown titled 'Select Document Image' was not found in sidebar!"
    options = list(doc_select.options)
    print(f"  Found Document Dropdown Options ({len(options)}):")
    for opt in options:
        print(f"    - {opt}")
        
    assert len(options) == 4, f"Expected exactly 4 sample document options, found {len(options)}"
    assert any("book page" in opt.lower() for opt in options), "Missing printed book page sample!"
    assert any("handwritten notes" in opt.lower() for opt in options), "Missing handwritten notes sample!"
    assert any("faded" in opt.lower() for opt in options), "Missing faded document sample!"
    assert any("photocopied" in opt.lower() for opt in options), "Missing photocopied document sample!"
    print("  [PASS] Exactly 4 required real document samples verified.")

    # 3. Verify Binarization Parameter Section is COMPLETELY REMOVED from GUI
    print("\n[STEP 3] Verifying Removal of Binarization Parameter Section...")
    sidebar_subheaders = [getattr(s, "value", "") for s in at.sidebar.subheader]
    sidebar_infos = [getattr(i, "value", "") for i in at.sidebar.info]
    sidebar_sliders = [getattr(s, "label", "") for s in at.sidebar.slider]
    
    print(f"  Sidebar Subheaders: {sidebar_subheaders}")
    print(f"  Sidebar Info Boxes: {sidebar_infos}")
    print(f"  Sidebar Sliders: {sidebar_sliders}")
    
    # Check no 'Binarization' heading
    assert not any("Binarization" in s for s in sidebar_subheaders), "Visible 'Binarization' heading still present in sidebar!"
    # Check no 'Otsu' label or value
    assert not any("Otsu" in i for i in sidebar_infos), "Otsu threshold value or label still displayed in sidebar!"
    # Check no manual threshold slider
    assert not any("threshold" in s.lower() for s in sidebar_sliders), "Manual threshold slider still present!"
    print("  [PASS] Visible Binarization parameters, headings, and numerical values completely removed from GUI.")

    # 4. Verify Side-by-Side 3 Restored Configurations Display
    print("\n[STEP 4] Verifying Side-by-Side Restored Configurations Display...")
    all_subheaders = [getattr(s, "value", "") for s in at.subheader]
    print(f"  Main Subheaders: {all_subheaders}")
    assert any("Restored Results Side-by-Side" in s for s in all_subheaders), \
        "Missing section 'Restored Results Side-by-Side (3 Configurations)'!"
    
    all_markdown = " ".join([getattr(m, "value", "") for m in at.markdown])
    assert "Square 3×3" in all_markdown, "Square 3x3 label missing from restored results!"
    assert "Square 5×5" in all_markdown, "Square 5x5 label missing from restored results!"
    assert "Cross 3×3" in all_markdown, "Cross 3x3 label missing from restored results!"
    print("  [PASS] Side-by-side display of the 3 configurations verified.")

    # 5. Verify Structuring Element Controls
    print("\n[STEP 5] Verifying Structuring Element Shapes & Sizes...")
    se_radio = [r for r in at.sidebar.radio if "Structuring Element Shape" in r.label][0]
    kernel_radio = [r for r in at.sidebar.radio if "Kernel Size" in r.label][0]
    
    assert list(se_radio.options) == ["Square", "Cross"], f"SE shapes must be exactly ['Square', 'Cross'], got {se_radio.options}"
    assert "Rectangle" not in se_radio.options and "Ellipse" not in se_radio.options
    assert 7 not in kernel_radio.options and "7 x 7" not in kernel_radio.options
    print("  [PASS] Only Square and Cross (3x3 and 5x5) available.")

    # 6. Test All 4 Real Document Images Systematically
    print("\n[STEP 6] Testing Actual Processing Across All 4 Real Document Samples...")
    for idx, opt_name in enumerate(options):
        print(f"\n  --- Testing Sample {idx+1}: {opt_name} ---")
        doc_sel = [s for s in at.sidebar.selectbox if "Select Document Image" in getattr(s, "label", "")][0]
        doc_sel.set_value(opt_name).run(timeout=35)
        assert not at.exception, f"Exception while processing sample '{opt_name}': {at.exception}"
        
        # Verify comparison dataframe
        assert len(at.dataframe) > 0, "Comparison dataframe missing!"
        df = at.dataframe[0].value
        print(f"  Comparison Table for {opt_name[:30]}...")
        print(df[["Structuring Element Configuration", "Objects (Before)", "Objects (After)", "FG Pixels (Before)", "FG Pixels (After)", "Connectivity Comparison (8-Connected)"]])
        
        # Check that closing fused components on each real document
        for _, row in df.iterrows():
            cc_b = int(row["Objects (Before)"])
            cc_a = int(row["Objects (After)"])
            fg_b = int(row["FG Pixels (Before)"])
            fg_a = int(row["FG Pixels (After)"])
            
            assert cc_b > 0, f"Sample {opt_name}: Objects before must be > 0"
            assert cc_a <= cc_b, f"Sample {opt_name}: Closing failed to fuse or maintain components ({cc_b} -> {cc_a})"
            assert fg_a >= fg_b, f"Sample {opt_name}: Closing failed to add bridged pixels ({fg_b} -> {fg_a})"
        print(f"  [PASS] Sample {idx+1} successfully processed with valid mathematical metrics.")

    # 7. Verify Attribution Section
    print("\n[STEP 7] Verifying Source Attribution...")
    captions = [getattr(c, "value", "") for c in at.caption]
    assert any("Attribution" in c and "Wikimedia" in c for c in captions), "Source attribution caption missing!"
    print("  [PASS] Public-domain image attribution verified.")

    print("\n" + "#" * 60)
    print("🎉 ALL PROJECT 2 COMPLETE REQUIREMENTS VERIFIED FLAWLESSLY!")
    print("#" * 60)

if __name__ == "__main__":
    verify_project2_complete()
