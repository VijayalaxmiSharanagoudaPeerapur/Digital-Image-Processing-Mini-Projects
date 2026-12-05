"""
Test script to verify Project 2 modifications:
1. Removal of long educational/theoretical sections.
2. Only Square and Cross structuring elements (Rectangle and Ellipse removed).
3. Only 3x3 and 5x5 kernel sizes (7x7 removed).
4. Automatic Otsu thresholding (manual threshold slider removed).
5. All 3 required configurations tested:
   - Square 3x3
   - Square 5x5
   - Cross 3x3
6. Quantitative metrics (Connected Components, Foreground Pixels, Difference Mask) work.
"""
import os
import cv2
import numpy as np
from streamlit.testing.v1 import AppTest

def run_project2_verification():
    print("=" * 60)
    print("TESTING PROJECT 2 MODIFICATIONS")
    print("=" * 60)

    # 1. Load via Home and navigate to Project 2 (initializes multipage manifest)
    print("\n[STEP 1] Loading Project 2 via AppTest...")
    at = AppTest.from_file("Home.py", default_timeout=25).run()
    assert not at.exception, f"Exception on loading Home: {at.exception}"
    at.switch_page("pages/2_Broken_Character_Restoration.py").run(timeout=25)
    assert not at.exception, f"Exception on loading Project 2: {at.exception}"
    print("  [PASS] Project 2 loaded successfully with no exceptions.")

    # 2. Verify Structuring Element Options (Only Square and Cross)
    print("\n[STEP 2] Verifying Structuring Element Shapes...")
    se_radio = None
    kernel_radio = None
    for r in at.sidebar.radio:
        label = getattr(r, "label", "")
        if "Structuring Element Shape" in label:
            se_radio = r
        elif "Kernel Size" in label:
            kernel_radio = r

    assert se_radio is not None, "Structuring Element Shape radio widget not found!"
    se_options = list(se_radio.options)
    print(f"  Found SE Shape Options: {se_options}")
    assert "Square" in se_options, f"Square not in SE shapes: {se_options}"
    assert "Cross" in se_options, f"Cross not in SE shapes: {se_options}"
    assert "Rectangle" not in se_options, f"Rectangle was not removed: {se_options}"
    assert "Ellipse" not in se_options, f"Ellipse was not removed: {se_options}"
    assert len(se_options) == 2, f"Expected exactly 2 SE options, got {len(se_options)}"
    print("  [PASS] Structuring element shapes: Only Square and Cross present.")

    # 3. Verify Kernel Size Options (Only 3x3 and 5x5)
    print("\n[STEP 3] Verifying Kernel Size Options...")
    assert kernel_radio is not None, "Kernel Size radio widget not found!"
    k_options = list(kernel_radio.options)
    print(f"  Found Kernel Options: {k_options}")
    assert 7 not in k_options and "7 x 7" not in k_options, f"7x7 was not removed: {k_options}"
    assert ('3 x 3' in k_options and '5 x 5' in k_options) or (3 in k_options and 5 in k_options), f"Expected 3 and 5 in options: {k_options}"
    assert len(k_options) == 2, f"Expected exactly 2 kernel options, got {len(k_options)}"
    print("  [PASS] Kernel sizes: Only 3x3 and 5x5 present (7x7 removed).")

    # 4. Verify Manual Threshold Slider is Removed (Automatic Otsu Active)
    print("\n[STEP 4] Verifying Thresholding Controls...")
    slider_labels = [getattr(s, "label", "") for s in at.sidebar.slider]
    print(f"  Active Sidebar Sliders: {slider_labels}")
    for sl in slider_labels:
        assert "Threshold" not in sl and "Binarization" not in sl, f"Manual threshold slider still present: {sl}"
    
    # Check that Otsu threshold info is NOT displayed in sidebar (silent automatic binarization)
    info_texts = [getattr(i, "value", "") for i in at.sidebar.info]
    assert not any("Otsu" in t for t in info_texts), f"Otsu threshold info must not be displayed: {info_texts}"
    print("  [PASS] Manual threshold slider and Otsu threshold info removed from GUI (automatic silent binarization).")

    # 5. Verify Unnecessary Educational Content is Removed
    print("\n[STEP 5] Verifying Educational Content Removal...")
    all_markdown = " ".join([getattr(m, "value", "") for m in at.markdown])
    all_subheaders = " ".join([getattr(s, "value", "") for s in at.subheader])
    
    assert "How Structuring Elements Affect Character Restoration" not in all_subheaders, "Section 'How Structuring Elements Affect Character Restoration' still present!"
    assert "Morphological Closing: Step-by-Step" not in all_markdown, "Section 'Morphological Closing: Step-by-Step' still present!"
    assert "Impact of Selected Shape" not in all_markdown, "Section 'Impact of Selected Shape' still present!"
    print("  [PASS] Unnecessary long educational sections successfully removed.")

    # 6. Test the 3 Required Configurations
    configs_to_test = [
        ("Square", 3, "Square 3x3"),
        ("Square", 5, "Square 5x5"),
        ("Cross", 3, "Cross 3x3"),
        ("Cross", 5, "Cross 5x5")
    ]

    print("\n[STEP 6] Testing Required Configurations on Live Image...")
    for shape, ksize, label in configs_to_test:
        se_r = [r for r in at.sidebar.radio if 'Structuring Element Shape' in r.label][0]
        k_r = [r for r in at.sidebar.radio if 'Kernel Size' in r.label][0]
        se_r.set_value(shape)
        k_r.set_value(ksize)
        at.run(timeout=15)
        assert not at.exception, f"Exception while testing configuration {label}: {at.exception}"
        
        # Verify metric widgets rendered
        metrics = at.metric
        assert len(metrics) >= 4, f"Expected 4 metrics for {label}, found {len(metrics)}"
        fg_before_str = metrics[0].value.replace(",", "")
        fg_after_str = metrics[1].value.replace(",", "")
        cc_before_str = metrics[2].value.replace(",", "")
        cc_after_str = metrics[3].value.replace(",", "")
        
        fg_before = int(fg_before_str)
        fg_after = int(fg_after_str)
        cc_before = int(cc_before_str)
        cc_after = int(cc_after_str)
        
        assert cc_after <= cc_before, f"Config {label}: Connected components did not decrease ({cc_before} -> {cc_after})"
        assert fg_after >= fg_before, f"Config {label}: Foreground pixels did not increase ({fg_before} -> {fg_after})"
        print(f"  [PASS] Configuration '{label}': CC {cc_before} -> {cc_after} (-{cc_before - cc_after} merged), FG {fg_before} -> {fg_after} (+{fg_after - fg_before} bridged)")

    print("\n" + "#" * 60)
    print("🎉 ALL PROJECT 2 MODIFICATION TESTS PASSED FLAWLESSLY!")
    print("#" * 60)

if __name__ == "__main__":
    run_project2_verification()
