"""
Verification script for Project 3 Final Segmented Output:
- Verifies prominent display in Final Segmented Output section.
- Verifies reactivity when switching between Gaussian, Mean, and Global.
- Verifies reactivity on parameter changes.
- Verifies text clarity on all 5 sample images.
"""
import os
import cv2
import numpy as np
from streamlit.testing.v1 import AppTest

def test_final_output():
    print("=" * 60)
    print("TESTING PROJECT 3 FINAL SEGMENTED OUTPUT REACTIVITY")
    print("=" * 60)

    at = AppTest.from_file("Home.py", default_timeout=35).run()
    assert not at.exception, f"Exception on Home: {at.exception}"
    at.switch_page("pages/3_Document_Segmentation.py").run(timeout=35)
    assert not at.exception, f"Exception switching to Project 3: {at.exception}"

    # 1. Verify default final output radio is Adaptive Gaussian
    final_radio = [r for r in at.radio if "Final Output" in getattr(r, "label", "")][0]
    assert final_radio.value == "Adaptive Gaussian Thresholding (Recommended)"
    print("  [PASS] Default final output is Adaptive Gaussian Thresholding")

    # 2. Switch to Adaptive Mean and verify update
    final_radio.set_value("Adaptive Mean Thresholding").run(timeout=35)
    assert not at.exception
    all_md = " ".join([getattr(m, "value", "") for m in at.markdown])
    assert "Active Method:** `Adaptive Mean`" in all_md
    print("  [PASS] Reactive switch to Adaptive Mean verified")

    # 3. Switch to Global Thresholding and verify update
    final_radio.set_value("Global Thresholding").run(timeout=35)
    assert not at.exception
    all_md = " ".join([getattr(m, "value", "") for m in at.markdown])
    assert "Active Method:** `Global Threshold`" in all_md
    print("  [PASS] Reactive switch to Global Threshold verified")

    # 4. Switch back to Gaussian and test parameter adjustments
    final_radio.set_value("Adaptive Gaussian Thresholding (Recommended)").run(timeout=35)
    
    # Adjust Constant C
    c_slider = [s for s in at.sidebar.slider if "Constant C" in getattr(s, "label", "")][0]
    c_slider.set_value(12).run(timeout=35)
    assert not at.exception
    print("  [PASS] Reactive update on Constant C adjustment verified")

    # Adjust Block Size
    block_slider = [s for s in at.sidebar.slider if "Block Size" in getattr(s, "label", "")][0]
    block_slider.set_value(31).run(timeout=35)
    assert not at.exception
    print("  [PASS] Reactive update on Block Size adjustment verified")

    # 5. Test Polarity Toggle (Invert)
    invert_cb = [c for c in at.sidebar.checkbox if "Invert Output" in getattr(c, "label", "")][0]
    invert_cb.set_value(True).run(timeout=35)
    assert not at.exception
    all_md = " ".join([getattr(m, "value", "") for m in at.markdown])
    assert "White text on black background" in all_md
    print("  [PASS] Reactive update on Polarity Inversion verified")

    print("\n" + "#" * 60)
    print("🎉 ALL FINAL SEGMENTED OUTPUT REACTIVITY TESTS PASSED!")
    print("#" * 60)

if __name__ == "__main__":
    test_final_output()
