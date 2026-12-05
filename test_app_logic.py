"""
Automated Pipeline and Logic Test Suite for DIP Web Application
Validates image processing algorithms, filters, morphology, segmentation, and chain coding.
"""

import os
import cv2
import numpy as np

from utils.image_processing import (
    add_salt_and_pepper_noise,
    apply_median_filter,
    apply_mean_filter,
    apply_gamma_correction,
    apply_sharpening,
    apply_morphological_closing,
    apply_global_threshold,
    apply_adaptive_mean_threshold,
    apply_adaptive_gaussian_threshold,
    apply_illumination_correction,
    segment_leaf,
    extract_leaf_boundary,
    generate_8_directional_chain_code,
    generate_4_directional_chain_code,
    extract_shape_features,
    compute_shape_similarity
)
from utils.metrics import (
    calculate_mse,
    calculate_psnr,
    calculate_ssim,
    count_foreground_pixels,
    count_connected_components,
    calculate_iou,
    calculate_dice
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def test_project1():
    print("\n" + "="*50)
    print("TESTING PROJECT 1: SALT-AND-PEPPER NOISE REMOVAL")
    print("="*50)
    
    asset_dir = os.path.join(BASE_DIR, "assets", "noise_removal")
    samples = [
        "1_natural_landscape.jpg",
        "2_flower_butterfly.jpg",
        "3_building_architecture.jpg",
        "4_portrait_astronaut.jpg",
        "5_detailed_texture_brick.jpg",
        "6_cameraman_benchmark.png"
    ]
    
    # 1. Load all real sample images
    for s in samples:
        p = os.path.join(asset_dir, s)
        assert os.path.exists(p), f"Missing asset file: {p}"
        img = cv2.imread(p)
        assert img is not None, f"Failed to load image: {p}"
        print(f"  [PASS] Real Asset loaded: {s} (Shape: {img.shape})")

    # 2. Test noise injection, filtering, and metric calculation
    test_img = cv2.imread(os.path.join(asset_dir, samples[0]))
    for noise_pct in [5, 15, 30]:
        noisy = add_salt_and_pepper_noise(test_img, noise_pct / 100.0)
        assert noisy.shape == test_img.shape
        
        for k in [3, 5]:
            med = apply_median_filter(noisy, k)
            mean = apply_mean_filter(noisy, k)
            assert med.shape == test_img.shape
            assert mean.shape == test_img.shape
            
            mse_med = calculate_mse(test_img, med)
            psnr_med = calculate_psnr(test_img, med)
            ssim_med = calculate_ssim(test_img, med)

            mse_mean = calculate_mse(test_img, mean)
            psnr_mean = calculate_psnr(test_img, mean)
            ssim_mean = calculate_ssim(test_img, mean)

            assert psnr_med > psnr_mean, f"Median filter should have higher PSNR than mean filter at noise={noise_pct}%, k={k}"
            print(f"  [PASS] Noise {noise_pct}%, Kernel {k}x{k} -> Med PSNR: {psnr_med:.2f}dB | Mean PSNR: {psnr_mean:.2f}dB | Med SSIM: {ssim_med:.4f}")

    # 3. Test Gamma and Sharpening enhancements
    for gamma in [0.5, 1.0, 1.8]:
        g_out = apply_gamma_correction(test_img, gamma)
        assert g_out.shape == test_img.shape
        assert g_out.dtype == np.uint8
    print("  [PASS] Gamma correction verified for gamma in [0.5, 1.0, 1.8]")

    for strength in [0.5, 1.0, 1.5]:
        s_out = apply_sharpening(test_img, strength)
        assert s_out.shape == test_img.shape
        assert s_out.dtype == np.uint8
    print("  [PASS] Unsharp masking sharpening verified for strength in [0.5, 1.0, 1.5]")
    print(">>> PROJECT 1 ALL TESTS PASSED!")

def test_project2():
    print("\n" + "="*50)
    print("TESTING PROJECT 2: RESTORATION OF BROKEN CHARACTERS")
    print("="*50)
    
    asset_dir = os.path.join(BASE_DIR, "assets", "broken_characters")
    samples = [
        "printed_book_page.png",
        "handwritten_notes.png",
        "faded_document.png",
        "photocopied_document.png",
        "1_scanned_book_page.png"
    ]
    
    for s in samples:
        p = os.path.join(asset_dir, s)
        assert os.path.exists(p), f"Missing document: {p}"
        img = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        assert img is not None
        print(f"  [PASS] Real Document loaded: {s} (Shape: {img.shape})")

    doc = cv2.imread(os.path.join(asset_dir, samples[3]), cv2.IMREAD_GRAYSCALE)
    _, binary = cv2.threshold(doc, 150, 255, cv2.THRESH_BINARY_INV)
    
    cc_orig = count_connected_components(binary)
    fg_orig = count_foreground_pixels(binary)
    assert cc_orig > 0
    assert fg_orig > 0
    print(f"  Initial binary document: {cc_orig} connected components, {fg_orig} foreground pixels")

    for shape in ["Rectangle", "Cross", "Ellipse"]:
        for k in [3, 5, 7]:
            closed = apply_morphological_closing(binary, shape, k)
            cc_closed = count_connected_components(closed)
            fg_closed = count_foreground_pixels(closed)
            
            assert cc_closed <= cc_orig, f"Closing with {shape} {k}x{k} failed to reduce or maintain CC count"
            assert fg_closed >= fg_orig, f"Closing with {shape} {k}x{k} failed to add bridged pixels"
            print(f"  [PASS] Shape {shape:9s} {k}x{k} -> CC: {cc_orig} -> {cc_closed} (-{cc_orig - cc_closed} merged) | FG: {fg_orig} -> {fg_closed}")

    # Test difference mask
    diff = cv2.subtract(closed, binary)
    assert diff.shape == binary.shape
    print("  [PASS] Difference mask correctly generated.")
    print(">>> PROJECT 2 ALL TESTS PASSED!")

def test_project3():
    print("\n" + "="*50)
    print("TESTING PROJECT 3: DOCUMENT SEGMENTATION UNDER UNEVEN LIGHTING")
    print("="*50)

    asset_dir = os.path.join(BASE_DIR, "assets", "document_segmentation")
    samples = [
        "1_page_diagonal_shadow.png",
        "2_mobile_shadow_document.png",
        "3_corner_vignette_notebook.png",
        "4_faded_uneven_document.png",
        "5_creased_book_spine_shadow.png"
    ]

    for s in samples:
        p = os.path.join(asset_dir, s)
        assert os.path.exists(p), f"Missing sample: {p}"
        img = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        assert img is not None
        print(f"  [PASS] Real Document loaded: {s} (Shape: {img.shape})")

    doc = cv2.imread(os.path.join(asset_dir, samples[0]), cv2.IMREAD_GRAYSCALE)

    # 1. Global threshold
    for t in [80, 127, 180]:
        g_out = apply_global_threshold(doc, t)
        assert g_out.shape == doc.shape
        assert g_out.dtype == np.uint8
    print("  [PASS] Global thresholding outputs verified across T in [80, 127, 180]")

    # 2. Adaptive Mean and Gaussian thresholds
    for b in [15, 21, 31]:
        for c in [3, 7, 12]:
            mean_th = apply_adaptive_mean_threshold(doc, b, c)
            gauss_th = apply_adaptive_gaussian_threshold(doc, b, c)
            assert mean_th.shape == doc.shape
            assert gauss_th.shape == doc.shape
            assert mean_th.dtype == np.uint8
            assert gauss_th.dtype == np.uint8
    print("  [PASS] Adaptive Mean and Gaussian thresholding verified across multiple block sizes & C offsets")

    # 3. Test Illumination Preprocessing
    for meth in ["Morphological Background Division", "CLAHE"]:
        prep = apply_illumination_correction(doc, method=meth)
        assert prep.shape == doc.shape
        assert prep.dtype == np.uint8
    print("  [PASS] Illumination correction (Background Division & CLAHE) verified")

    # 4. Test IoU & Dice calculation
    iou_self = calculate_iou(gauss_th, gauss_th)
    dice_self = calculate_dice(gauss_th, gauss_th)
    assert abs(iou_self - 1.0) < 1e-5
    assert abs(dice_self - 1.0) < 1e-5
    
    # Test disjoint masks
    zero_mask = np.zeros_like(gauss_th)
    iou_zero = calculate_iou(gauss_th, zero_mask)
    dice_zero = calculate_dice(gauss_th, zero_mask)
    assert iou_zero == 0.0
    assert dice_zero == 0.0
    print("  [PASS] IoU and Dice metric calculations verified")

    # 5. Test PNG export encoding
    success, encoded = cv2.imencode(".png", gauss_th)
    assert success
    assert len(encoded) > 0
    print(f"  [PASS] PNG download encoding verified ({len(encoded)} bytes)")
    print(">>> PROJECT 3 ALL TESTS PASSED!")

def test_project4():
    print("\n" + "="*50)
    print("TESTING PROJECT 4: LEAF CHAIN CODES & SHAPE CLASSIFICATION")
    print("="*50)

    asset_leaf_dir = os.path.join(BASE_DIR, "assets", "leaf_shapes")
    leaf_files = [
        "1_mango_leaf.png",
        "2_neem_leaf.png",
        "3_peepal_leaf.png",
        "4_maple_leaf.png",
        "5_oval_leaf.png",
        "6_bamboo_leaf.png",
        "7_oak_leaf.png",
        "8_serrated_leaf.png",
        "9_betel_leaf.png",
        "10_ginkgo_leaf.png"
    ]

    templates = {}
    
    # 1. Verify and extract boundary & chain codes for all 10 real leaf shapes
    for leaf_name in leaf_files:
        img_p = os.path.join(asset_leaf_dir, leaf_name)
        assert os.path.exists(img_p), f"Missing real leaf asset: {img_p}"
        img = cv2.imread(img_p)
        assert img is not None
        
        mask = segment_leaf(img)
        assert mask.shape[:2] == img.shape[:2]
        assert np.max(mask) == 255
        
        pts, cnt, peri, area = extract_leaf_boundary(mask)
        assert pts is not None and len(pts) > 10
        assert peri > 0
        assert area > 0
        
        c8, len8 = generate_8_directional_chain_code(pts)
        c4, len4 = generate_4_directional_chain_code(pts)
        assert len(c8) > 0
        assert len(c4) > 0
        assert all(0 <= c <= 7 for c in c8)
        assert all(0 <= c <= 3 for c in c4)
        
        feats = extract_shape_features(cnt, c8)
        assert len(feats) == 11
        templates[leaf_name] = feats
        print(f"  [PASS] Real Leaf: {leaf_name:20s} | Boundary nodes: {len(pts):5d} | 8-dir len: {len8:7.1f}px | 4-dir steps: {len4:5d}")

    # 2. Test 1-on-1 shape similarity between distinct leaf pairs
    sim_mango_peepal = compute_shape_similarity(templates["1_mango_leaf.png"], templates["3_peepal_leaf.png"])
    print(f"  [PASS] Mutual 1-on-1 similarity (Mango vs. Peepal): {sim_mango_peepal:.2f}%")
    assert 0 <= sim_mango_peepal <= 100

    sim_bamboo_betel = compute_shape_similarity(templates["6_bamboo_leaf.png"], templates["9_betel_leaf.png"])
    print(f"  [PASS] Mutual 1-on-1 similarity (Bamboo vs. Betel): {sim_bamboo_betel:.2f}%")
    assert 0 <= sim_bamboo_betel <= 100
    print(">>> PROJECT 4 ALL TESTS PASSED!")

if __name__ == "__main__":
    test_project1()
    test_project2()
    test_project3()
    test_project4()
    print("\n" + "#"*60)
    print("🎉 ALL 4 MINI-PROJECT TEST SUITES PASSED FLAWLESSLY!")
    print("#"*60)
