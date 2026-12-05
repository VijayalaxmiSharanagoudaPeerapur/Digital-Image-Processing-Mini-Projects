"""
DIP Metrics Module:
Provides standard evaluation metrics for image quality and morphological analysis:
- MSE (Mean Squared Error)
- PSNR (Peak Signal-to-Noise Ratio)
- SSIM (Structural Similarity Index)
- Foreground Pixel Counting
- Connected Component Analysis
"""

import numpy as np
import cv2
from skimage.metrics import structural_similarity as ssim_func


def calculate_mse(image_ref: np.ndarray, image_test: np.ndarray) -> float:
    """
    Calculate Mean Squared Error (MSE) between reference and test image.
    Formula: MSE = (1 / (M * N)) * sum((I_ref - I_test)^2)
    Lower MSE indicates closer resemblance to the reference image.
    """
    # Ensure both images have the same shape and type float
    ref = image_ref.astype(np.float64)
    test = image_test.astype(np.float64)
    
    # In case dimensions differ slightly, resize test to ref
    if ref.shape != test.shape:
        test = cv2.resize(test, (ref.shape[1], ref.shape[0]))
        
    mse_val = np.mean((ref - test) ** 2)
    return float(mse_val)


def calculate_psnr(image_ref: np.ndarray, image_test: np.ndarray) -> float:
    """
    Calculate Peak Signal-to-Noise Ratio (PSNR) in decibels (dB).
    Formula: PSNR = 10 * log10(MAX_I^2 / MSE)
    Higher PSNR indicates superior reconstruction quality.
    """
    mse_val = calculate_mse(image_ref, image_test)
    if mse_val == 0.0:
        return 100.0  # Perfect reconstruction (infinite PSNR capped for UI display)
    
    max_pixel = 255.0
    psnr_val = 10.0 * np.log10((max_pixel ** 2) / mse_val)
    return float(psnr_val)


def calculate_ssim(image_ref: np.ndarray, image_test: np.ndarray) -> float:
    """
    Calculate Structural Similarity Index (SSIM).
    SSIM measures luminance, contrast, and structural correlation.
    Range: [-1, 1], where 1 represents identical structural fidelity.
    """
    # SSIM is traditionally calculated on luminance/grayscale
    if image_ref.ndim == 3 and image_ref.shape[2] == 3:
        ref_gray = cv2.cvtColor(image_ref, cv2.COLOR_BGR2GRAY)
    else:
        ref_gray = image_ref.copy()
        
    if image_test.ndim == 3 and image_test.shape[2] == 3:
        test_gray = cv2.cvtColor(image_test, cv2.COLOR_BGR2GRAY)
    else:
        test_gray = image_test.copy()
        
    if ref_gray.shape != test_gray.shape:
        test_gray = cv2.resize(test_gray, (ref_gray.shape[1], ref_gray.shape[0]))
        
    # Scale large images to max dimension 384 for fast real-time interactive computation
    max_dim = max(ref_gray.shape[0], ref_gray.shape[1])
    if max_dim > 384:
        scale = 384.0 / max_dim
        new_w = max(16, int(ref_gray.shape[1] * scale))
        new_h = max(16, int(ref_gray.shape[0] * scale))
        ref_gray = cv2.resize(ref_gray, (new_w, new_h), interpolation=cv2.INTER_AREA)
        test_gray = cv2.resize(test_gray, (new_w, new_h), interpolation=cv2.INTER_AREA)

    score = ssim_func(ref_gray, test_gray, full=False, data_range=255)
    return float(score)


def count_foreground_pixels(binary_image: np.ndarray) -> int:
    """
    Count the number of non-zero (white/foreground) pixels in a binary image.
    """
    return int(np.count_nonzero(binary_image > 0))


def count_connected_components(binary_image: np.ndarray) -> int:
    """
    Compute the number of connected components (individual character fragments)
    in a binary foreground image using 8-connectivity.
    Note: Label 0 is background, so connected objects = num_labels - 1.
    """
    bin_u8 = (binary_image > 0).astype(np.uint8)
    num_labels, _ = cv2.connectedComponents(bin_u8, connectivity=8)
    # Deduct background label 0
    return max(0, num_labels - 1)


def calculate_iou(mask_pred: np.ndarray, mask_gt: np.ndarray) -> float:
    """
    Calculate Intersection over Union (IoU) / Jaccard Index between two binary masks.
    IoU = |A ∩ B| / |A ∪ B|
    """
    if mask_pred.shape != mask_gt.shape:
        mask_gt = cv2.resize(mask_gt, (mask_pred.shape[1], mask_pred.shape[0]), interpolation=cv2.INTER_NEAREST)
    
    bin_pred = (mask_pred > 0)
    bin_gt = (mask_gt > 0)
    
    intersection = np.logical_and(bin_pred, bin_gt).sum()
    union = np.logical_or(bin_pred, bin_gt).sum()
    
    if union == 0:
        return 1.0 if intersection == 0 else 0.0
    return float(intersection / union)


def calculate_dice(mask_pred: np.ndarray, mask_gt: np.ndarray) -> float:
    """
    Calculate Dice Similarity Coefficient (DSC) / F1-Score between two binary masks.
    Dice = 2 * |A ∩ B| / (|A| + |B|)
    """
    if mask_pred.shape != mask_gt.shape:
        mask_gt = cv2.resize(mask_gt, (mask_pred.shape[1], mask_pred.shape[0]), interpolation=cv2.INTER_NEAREST)
    
    bin_pred = (mask_pred > 0)
    bin_gt = (mask_gt > 0)
    
    intersection = np.logical_and(bin_pred, bin_gt).sum()
    total_fg = bin_pred.sum() + bin_gt.sum()
    
    if total_fg == 0:
        return 1.0 if intersection == 0 else 0.0
    return float((2.0 * intersection) / total_fg)
