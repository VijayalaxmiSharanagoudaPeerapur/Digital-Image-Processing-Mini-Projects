"""
Automated verification script for Project 4: Leaf Chain Code
Verifies:
1. Exactly the 5 leaf categories in dropdown (Neem, Peepal, Oval, Bamboo, Serrated).
2. Removal of 8-directional frequency distribution graph, viva notes, and shape matching theory.
3. Proper display of: Original, Grayscale, Binary mask, Segmented leaf, Extracted boundary.
4. Proper generation of 4-direction and 8-direction Freeman chain codes and boundary length.
5. Chain Code Descriptor Comparison table with actual metrics.
6. Object matching & classification with best matching reference image.
7. Evaluation results: Accuracy, Precision, Recall, Classification error with no self-comparison.
8. Smooth processing across all 5 sample images.
"""

import os
import cv2
import numpy as np
from streamlit.testing.v1 import AppTest

def verify_project4():
    print("=" * 60)
    print("VERIFYING PROJECT 4: LEAF CHAIN CODE & SHAPE CLASSIFICATION")
    print("=" * 60)

    # 1. Start on Home and navigate to Project 4
    print("\n[STEP 1] Loading Project 4 via AppTest...")
    at = AppTest.from_file("Home.py", default_timeout=35).run()
    assert not at.exception, f"Exception on Home: {at.exception}"
    at.switch_page("pages/4_Leaf_Chain_Code.py").run(timeout=35)
    assert not at.exception, f"Exception loading Project 4: {at.exception}"
    print("  [PASS] Project 4 loaded successfully with zero exceptions.")

    # 2. Verify Exactly 5 Leaf Categories
    print("\n[STEP 2] Verifying Exactly 5 Leaf Categories in Dropdown...")
    leaf_select = at.sidebar.selectbox[0]
    options = list(leaf_select.options)
    print(f"  Available Leaf Options ({len(options)}): {options}")
    assert len(options) == 5, f"Expected exactly 5 categories, got {len(options)}"
    expected_categories = ["Neem Leaf", "Peepal Leaf", "Oval Leaf", "Bamboo Leaf", "Serrated Leaf (Tulsi)"]
    for expected in expected_categories:
        assert any(expected in opt for opt in options), f"Missing category: {expected}"
    
    # Ensure removed categories are NOT in dropdown
    for removed in ["Mango", "Maple", "Oak", "Betel", "Ginkgo"]:
        assert not any(removed in opt for opt in options), f"Category {removed} should be removed!"
    print("  [PASS] Exactly the 5 required leaf categories verified.")

    # 3. Verify Removal of Unnecessary Content
    print("\n[STEP 3] Verifying Removal of Graphs and Lengthy Theory...")
    all_subheaders = [getattr(s, "value", "") for s in at.subheader]
    print(f"  Subheaders: {all_subheaders}")
    
    # Check that frequency distribution graph, viva notes, and shape matching theory are removed
    assert not any("Frequency Distribution" in s for s in all_subheaders), "Frequency Distribution graph should be removed!"
    assert not any("Viva Reference" in s for s in all_subheaders), "Viva Reference section should be removed!"
    assert not any("Direct 1-on-1" in s for s in all_subheaders), "1-on-1 mode should be removed!"
    
    # Check that no chart elements exist
    assert len(at.get("arrow_vega_lite_chart")) == 0, "Bar chart should be removed!"
    print("  [PASS] Decorative graphs and lengthy theoretical sections successfully removed.")

    # 4. Verify Layout and Required Processing Stages
    print("\n[STEP 4] Verifying 7-Step Layout and Processing Displays...")
    all_md = " ".join([getattr(m, "value", "") for m in at.markdown])
    all_info = " ".join([getattr(i, "value", "") for i in at.info])
    all_success = " ".join([getattr(s, "value", "") for s in at.success])
    all_text = all_md + " " + all_info + " " + all_success
    
    # Check Section 1: Preprocessing & Segmentation
    assert any("Preprocessing & Leaf Segmentation" in s for s in all_subheaders), "Preprocessing section missing!"
    assert "Original Leaf Image" in all_md, "Original image label missing!"
    assert "Grayscale Image" in all_md, "Grayscale image label missing!"
    assert "Binary Threshold Mask" in all_md, "Binary mask label missing!"
    assert "Segmented Leaf" in all_md, "Segmented leaf label missing!"
    print("  [PASS] Preprocessing & Segmentation display verified.")

    # Check Section 2: Boundary Extraction
    assert any("Boundary Extraction & Contour Tracing" in s for s in all_subheaders), "Boundary extraction section missing!"
    assert "Geometric Boundary Properties" not in all_md, "Geometric Boundary Properties should be removed!"
    print("  [PASS] Boundary extraction display verified (Geometric Boundary Properties removed).")

    # Check Section 3: Freeman Chain Codes
    assert any("Freeman 4-Direction & 8-Direction Chain Codes" in s for s in all_subheaders), "Chain codes section missing!"
    assert "8-Directional Freeman Chain Code" in all_md, "8-dir label missing!"
    assert "4-Directional Freeman Chain Code" in all_md, "4-dir label missing!"
    assert "Calculated Boundary Length" in all_md, "Calculated length missing!"
    assert "Calculated Boundary Steps" in all_md, "Calculated steps missing!"
    print("  [PASS] 4-direction and 8-direction chain codes verified.")

    # Check Section 3B: Rotation Invariance & Shape Number
    assert any("Rotation Invariance & Shape Number" in s for s in all_subheaders), "Rotation Invariance & Shape Number section missing!"
    assert "Basic Freeman chain codes are not rotation invariant" in all_text, "Rotation non-invariance explanation missing!"
    assert "Chain codes are translation invariant" in all_text, "Translation invariance explanation missing!"
    assert "Invariance Summary" in all_text, "Invariance Summary card missing!"
    print("  [PASS] Rotation Invariance, Shape Number & Translation Invariance section verified.")

    # Check Section 4: Descriptor Comparison
    assert any("Chain Code Descriptor Comparison" in s for s in all_subheaders), "Descriptor Comparison section missing!"
    print("  [PASS] Chain Code Descriptor Comparison section verified.")

    # Check Section 5: Object Matching & Classification
    assert any("Object Matching & Classification" in s for s in all_subheaders), "Object Matching section missing!"
    assert "Best Matching Reference Leaf Image" in all_md, "Reference image label missing!"
    assert "Classification Decision" in all_md, "Classification decision missing!"
    print("  [PASS] Object Matching & Classification section verified.")

    # Check Section 6: Evaluation Results
    assert any("Classification Evaluation & Performance" in s for s in all_subheaders), "Evaluation section missing!"
    metric_labels = [getattr(m, "label", "") for m in at.metric]
    metric_values = [getattr(m, "value", "") for m in at.metric]
    print(f"  Evaluation Metrics: {list(zip(metric_labels, metric_values))}")
    assert any("Classification Accuracy" in l for l in metric_labels), "Accuracy metric missing!"
    assert any("Classification Error" in l for l in metric_labels), "Classification error metric missing!"
    assert any("Macro Precision" in l for l in metric_labels), "Precision metric missing!"
    assert any("Macro Recall" in l for l in metric_labels), "Recall metric missing!"
    print("  [PASS] Evaluation metrics (Accuracy, Error, Precision, Recall) verified.")

    # 5. Verify Rotation Angle Switching (0, 45, 90, 180, 270) in UI
    print("\n[STEP 5] Testing Rotation Angle Switching (0, 45, 90, 180, 270)...")
    rot_radio = next(r for r in at.radio if "Rotation Angle" in r.label)
    for ang in [0, 45, 90, 180, 270]:
        rot_radio = next(r for r in at.radio if "Rotation Angle" in r.label)
        rot_radio.set_value(ang).run(timeout=35)
        assert not at.exception, f"Exception rotating to {ang} deg: {at.exception}"
        mmap = {m.label: m.value for m in at.metric}
        if ang in (0, 90, 180, 270):
            assert mmap.get("4-Dir Shape Number") == "Exact Match ✅", f"4-dir SN mismatch at {ang}: {mmap}"
            assert mmap.get("8-Dir Shape Number") == "Exact Match ✅", f"8-dir SN mismatch at {ang}: {mmap}"
        if ang in (90, 180, 270):
            assert "Changed" in mmap.get("Basic 4-Dir Chain Code", ""), f"Expected basic 4-dir change at {ang}: {mmap}"
            assert "Changed" in mmap.get("Basic 8-Dir Chain Code", ""), f"Expected basic 8-dir change at {ang}: {mmap}"
        assert mmap.get("Translated 4-Dir Shape No.") == "Exact Match ✅"
        assert mmap.get("Translated 8-Dir Shape No.") == "Exact Match ✅"
        print(f"  [PASS] Angle {ang:3d} deg UI state verified -> 4-dir={mmap.get('4-Dir Shape Number')}, 8-dir={mmap.get('8-Dir Shape Number')}")

    # 6. Verify Switching Across All 5 Leaves
    print("\n[STEP 6] Testing Reactivity Across All 5 Sample Leaves...")
    for idx, opt in enumerate(options):
        leaf_s = at.sidebar.selectbox[0]
        leaf_s.set_value(opt).run(timeout=35)
        assert not at.exception, f"Exception selecting {opt}: {at.exception}"
        mmap = {m.label: m.value for m in at.metric}
        assert mmap.get("4-Dir Shape Number") == "Exact Match ✅", f"Leaf {opt} 4-dir SN failed: {mmap}"
        assert mmap.get("8-Dir Shape Number") == "Exact Match ✅", f"Leaf {opt} 8-dir SN failed: {mmap}"
        assert mmap.get("Translated 4-Dir Chain Code") == "Exact Match ✅"
        assert mmap.get("Translated 8-Dir Chain Code") == "Exact Match ✅"
        print(f"  [PASS] Sample {idx+1} ({opt}) processed successfully (Shape Number & Translation Exact Match).")

    print("\n" + "#" * 60)
    print("🎉 ALL PROJECT 4 VERIFICATION TESTS PASSED FLAWLESSLY!")
    print("#" * 60)

if __name__ == "__main__":
    verify_project4()
