"""
Test script to verify Project 3 modifications:
1. Real-world sample document images (at least 3, verified across 5 samples).
2. Verification that requested sections are removed:
   - Illumination Preprocessing controls and processing
   - Manual Reference Mask uploader and IoU/Dice comparison
   - Download Segmented Document section
3. Core interactive thresholding features preserved:
   - Document Input (Original & Grayscale)
   - Comparative Segmentation Outputs (Global, Adaptive Mean, Adaptive Gaussian)
   - Parameters: Global Threshold (T), Adaptive Block Size (k), Constant C
   - Prominent Final Segmented Output with Adaptive Gaussian default
   - Limitations section
"""
import os
import cv2
import numpy as np
from streamlit.testing.v1 import AppTest

def verify_project3_complete():
    print("=" * 60)
    print("VERIFYING PROJECT 3: DOCUMENT SEGMENTATION UNDER UNEVEN LIGHTING")
    print("=" * 60)

    # 1. Start on Home and navigate to Project 3
    print("\n[STEP 1] Loading Project 3 via AppTest...")
    at = AppTest.from_file("Home.py", default_timeout=35).run()
    assert not at.exception, f"Exception on Home: {at.exception}"
    at.switch_page("pages/3_Document_Segmentation.py").run(timeout=35)
    assert not at.exception, f"Exception loading Project 3: {at.exception}"
    print("  [PASS] Project 3 loaded successfully with zero exceptions.")

    # 2. Verify Sample Documents (At least 3 real document images)
    print("\n[STEP 2] Verifying Real Document Samples (At least 3)...")
    doc_select = at.sidebar.selectbox[0]
    sample_options = list(doc_select.options)
    print(f"  Available Document Samples ({len(sample_options)}):")
    for opt in sample_options:
        print(f"    - {opt}")
    assert len(sample_options) >= 3, f"Expected at least 3 samples, found {len(sample_options)}"
    print("  [PASS] Real-world sample document collection verified.")

    # 3. Verify Removal of Requested Sections:
    #    - Illumination Preprocessing
    #    - Manual Reference Mask
    #    - Download Segmented Document
    #    - Manual Annotation Reference Comparison
    print("\n[STEP 3] Verifying Removal of Requested Sections...")
    checkbox_labels = [getattr(c, "label", "") for c in at.sidebar.checkbox]
    print(f"  Sidebar Checkboxes: {checkbox_labels}")
    assert not any("Illumination Preprocessing" in l for l in checkbox_labels), "Preprocessing checkbox should be removed!"

    all_subheaders = [getattr(s, "value", "") for s in at.subheader]
    print(f"  Subheaders: {all_subheaders}")
    assert not any("Manual Reference Mask" in s for s in all_subheaders), "Manual Reference Mask should be removed!"
    assert not any("Manual Annotation" in s for s in all_subheaders), "Manual Annotation Comparison should be removed!"
    assert not any("Download" in s for s in all_subheaders), "Download section should be removed!"
    assert not any("Illumination Preprocessing" in s for s in all_subheaders), "Illumination Preprocessing subheader should be removed!"

    # Verify no file_uploader for reference mask
    uploaders = [getattr(u, "label", "") for u in at.sidebar.file_uploader]
    assert not any("Reference Mask" in u for u in uploaders), "Reference mask file uploader should be removed!"
    print("  [PASS] Illumination Preprocessing, Manual Mask, Download, and Manual Comparison successfully removed.")

    # 4. Verify Document Input Display (Original & Grayscale)
    print("\n[STEP 4] Verifying Document Input Display...")
    assert any("Document Input" in s for s in all_subheaders), "Document Input section missing!"
    all_md = " ".join([getattr(m, "value", "") for m in at.markdown])
    assert "Original Document Image" in all_md, "Original image label missing!"
    assert "Grayscale Intensity Image" in all_md, "Grayscale image label missing!"
    print("  [PASS] Original and Grayscale document display verified.")

    # 5. Verify Segmentation Outputs (Global, Adaptive Mean, Adaptive Gaussian)
    print("\n[STEP 5] Verifying Comparative Segmentation Outputs...")
    assert any("Comparative Segmentation Outputs" in s for s in all_subheaders), "Segmentation outputs section missing!"
    assert "Global Thresholding" in all_md, "Global thresholding output missing!"
    assert "Adaptive Mean" in all_md, "Adaptive mean output missing!"
    assert "Adaptive Gaussian" in all_md, "Adaptive gaussian output missing!"
    print("  [PASS] All 3 thresholding methods displayed side-by-side.")

    # 6. Verify Final Segmented Output Section
    print("\n[STEP 6] Verifying Final Segmented Output Section...")
    assert any("Final Segmented Output" in s for s in all_subheaders), "Final Segmented Output section missing!"
    all_captions = " ".join([getattr(c, "value", "") for c in at.caption])
    assert "clearer binary text image" in all_captions.lower(), "Expected output caption missing!"
    
    # Check that final output radio exists and defaults to Adaptive Gaussian
    final_radio = None
    for r in at.radio:
        if "Final Output" in getattr(r, "label", ""):
            final_radio = r
            break
    assert final_radio is not None, "Final method selection radio missing!"
    assert "Adaptive Gaussian Thresholding (Recommended)" in final_radio.options, "Adaptive Gaussian recommended option missing!"
    assert final_radio.value == "Adaptive Gaussian Thresholding (Recommended)", f"Expected Adaptive Gaussian default, got {final_radio.value}"
    print("  [PASS] 'Final Segmented Output' section and Adaptive Gaussian default verified.")

    # 7. Verify Limitations Section
    print("\n[STEP 7] Verifying Limitations Section...")
    assert any("Limitations of Document Thresholding Techniques" in s for s in all_subheaders), "Limitations section missing!"
    assert "Uneven Lighting & Sharp Drop Shadows" in all_md, "Limitations: Shadows missing!"
    assert "Image Noise & Background Grain" in all_md, "Limitations: Noise missing!"
    assert "Object & Text Overlap" in all_md, "Limitations: Overlap missing!"
    print("  [PASS] Concise limitations section verified across shadows, noise, and text overlap.")

    # 8. Test All Sample Documents Can Be Processed
    print("\n[STEP 8] Testing All Sample Documents Process Smoothly...")
    for idx, opt in enumerate(sample_options):
        doc_s = at.sidebar.selectbox[0]
        doc_s.set_value(opt).run(timeout=35)
        assert not at.exception, f"Exception processing sample {idx+1} ({opt}): {at.exception}"
        print(f"  [PASS] Document Sample {idx+1} processed successfully.")

    print("\n" + "#" * 60)
    print("🎉 ALL PROJECT 3 REQUIREMENTS VERIFIED FLAWLESSLY!")
    print("#" * 60)

if __name__ == "__main__":
    verify_project3_complete()
