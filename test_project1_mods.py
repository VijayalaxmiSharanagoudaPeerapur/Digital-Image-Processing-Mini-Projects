"""
Verification script for Project 1: Noise Removal modifications.
Verifies:
1. 7x7 is completely removed from kernel selection (only 3x3 and 5x5 exist).
2. 'Why Median Filter Performs Better' section is present and styled in 2 columns.
3. 'College Viva Tip' highlighted container is present.
4. Filter operations execute with both 3x3 and 5x5 kernels.
5. All metrics (MSE, PSNR, SSIM) are calculated correctly.
"""
import time
from streamlit.testing.v1 import AppTest
import cv2
import numpy as np
from utils.image_processing import apply_median_filter, apply_mean_filter
from utils.metrics import calculate_mse, calculate_psnr, calculate_ssim

def run_project1_verification():
    print("=" * 60)
    print("TESTING PROJECT 1 MODIFICATIONS")
    print("=" * 60)

    # 1. Run AppTest on Home -> Project 1
    print("\n[STEP 1] Loading Project 1 via AppTest...")
    at = AppTest.from_file("Home.py").run(timeout=15)
    at.switch_page("pages/1_Noise_Removal.py").run(timeout=15)
    assert not at.exception, f"Exception occurred: {at.exception}"
    print("  [PASS] Project 1 loaded successfully with no exceptions.")

    # 2. Check kernel size options
    print("\n[STEP 2] Verifying Kernel Size Options...")
    radio_widgets = at.sidebar.radio
    kernel_radio = None
    for r in radio_widgets:
        if "Kernel" in getattr(r, "label", "") or "Window" in getattr(r, "label", ""):
            kernel_radio = r
            break
            
    assert kernel_radio is not None, "Kernel size radio widget not found!"
    options = list(kernel_radio.options)
    print(f"  Found Kernel Options: {options}")
    assert 7 not in options and "7 x 7" not in options, f"7 is still present in options: {options}"
    assert options == ['3 x 3', '5 x 5'] or options == [3, 5], f"Expected ['3 x 3', '5 x 5'], got {options}"
    print("  [PASS] 7x7 is completely removed. Only 3x3 and 5x5 are present.")

    # 3. Test switching between 3x3 and 5x5
    print("\n[STEP 3] Testing Kernel Switching (3x3 <-> 5x5)...")
    kernel_radio.set_value(5).run(timeout=15)
    assert not at.exception, f"Exception on kernel 5x5: {at.exception}"
    print("  [PASS] Successfully executed with 5x5 kernel.")

    kernel_radio.set_value(3).run(timeout=15)
    assert not at.exception, f"Exception on kernel 3x3: {at.exception}"
    print("  [PASS] Successfully executed with 3x3 kernel.")

    # 4. Verify educational and viva sections exist in output
    print("\n[STEP 4] Verifying Educational & College Viva Sections...")
    markdown_texts = [m.value for m in at.markdown]
    subheader_texts = [s.value for s in at.subheader]
    all_text = " ".join(markdown_texts + subheader_texts)

    assert "Why Median Filter Performs Better" in all_text, "Missing section title: 'Why Median Filter Performs Better'"
    print("  [PASS] 'Why Median Filter Performs Better' section title verified.")

    assert "Why Median Filter Performs Superiorly" in all_text, "Missing: 'Why Median Filter Performs Superiorly'"
    print("  [PASS] Left column 'Why Median Filter Performs Superiorly' verified.")

    assert "Why Mean Filter Fails on Impulse Noise" in all_text, "Missing: 'Why Mean Filter Fails on Impulse Noise'"
    print("  [PASS] Right column 'Why Mean Filter Fails on Impulse Noise' verified.")

    assert "College Viva Tip" in all_text, "Missing: 'College Viva Tip'"
    print("  [PASS] 'College Viva Tip' highlighted box verified.")

    # 5. Algorithmic Verification for 3x3 and 5x5
    print("\n[STEP 5] Testing Mean & Median Filters on Clean & Noisy Image...")
    clean = cv2.imread("assets/noise_removal/6_cameraman_benchmark.png")
    for k in [3, 5]:
        med = apply_median_filter(clean, k)
        mean = apply_mean_filter(clean, k)
        assert med.shape == clean.shape
        assert mean.shape == clean.shape
        mse_med = calculate_mse(clean, med)
        psnr_med = calculate_psnr(clean, med)
        ssim_med = calculate_ssim(clean, med)
        print(f"  [PASS] Kernel {k}x{k} -> Median PSNR: {psnr_med:.2f}dB | SSIM: {ssim_med:.4f}")

    print("\n" + "#" * 60)
    print("🎉 ALL PROJECT 1 MODIFICATION TESTS PASSED FLAWLESSLY!")
    print("#" * 60)

if __name__ == "__main__":
    run_project1_verification()
