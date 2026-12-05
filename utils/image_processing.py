"""
DIP Image Processing Utilities:
Provides core DIP algorithms for:
- Noise injection and spatial filtering (Median, Mean)
- Morphological operations (Closing with Rectangle, Ellipse, Cross)
- Document thresholding (Global, Adaptive Mean, Adaptive Gaussian)
- Contour extraction and Freeman Chain Code (4-dir & 8-dir)
- Shape feature extraction and leaf matching
"""

import cv2
import numpy as np


# =========================================================================
# 1. NOISE AND FILTERING (PROJECT 1)
# =========================================================================

def add_salt_and_pepper_noise(image: np.ndarray, noise_ratio: float, seed: int = 42) -> np.ndarray:
    """
    Add Salt-and-Pepper noise to an image.
    - noise_ratio: fraction of pixels to corrupt (e.g., 0.05 for 5%)
    - Salt (intensity 255) and Pepper (intensity 0) are evenly distributed.
    """
    np.random.seed(seed)
    noisy = image.copy()
    num_noise = int(noise_ratio * image.shape[0] * image.shape[1])
    
    # Coordinates for salt noise (white pixels)
    num_salt = num_noise // 2
    y_salt = np.random.randint(0, image.shape[0], num_salt)
    x_salt = np.random.randint(0, image.shape[1], num_salt)
    noisy[y_salt, x_salt] = 255

    # Coordinates for pepper noise (black pixels)
    num_pepper = num_noise - num_salt
    y_pepper = np.random.randint(0, image.shape[0], num_pepper)
    x_pepper = np.random.randint(0, image.shape[1], num_pepper)
    noisy[y_pepper, x_pepper] = 0

    return noisy


def apply_median_filter(image: np.ndarray, kernel_size: int) -> np.ndarray:
    """
    Apply Median Filter.
    Ideal for salt-and-pepper noise because it replaces noisy outliers
    with the statistical median of neighborhood pixel values.
    """
    # Kernel size must be an odd positive integer (3, 5, 7, etc.)
    if kernel_size % 2 == 0:
        kernel_size += 1
    return cv2.medianBlur(image, kernel_size)


def apply_mean_filter(image: np.ndarray, kernel_size: int) -> np.ndarray:
    """
    Apply Mean (Box/Average) Filter.
    Computes local arithmetic average. Smears salt and pepper noise into surrounding pixels.
    """
    return cv2.blur(image, (kernel_size, kernel_size))


def apply_gamma_correction(image: np.ndarray, gamma: float = 1.0) -> np.ndarray:
    """
    Apply power-law (Gamma) intensity transformation: s = c * (r ^ gamma)
    gamma < 1.0 expands dark regions (brightens shadows)
    gamma > 1.0 compresses dark regions (darkens highlights)
    """
    if abs(gamma - 1.0) < 0.01:
        return image.copy()
    inv_gamma = 1.0 / max(0.01, gamma)
    # Pre-build 256-element lookup table for fast execution
    table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in range(256)]).astype(np.uint8)
    return cv2.LUT(image, table)


def apply_sharpening(image: np.ndarray, strength: float = 1.0) -> np.ndarray:
    """
    Apply unsharp masking edge sharpening:
    Sharpened = Original + strength * (Original - GaussianBlur)
    Highlights edges softened by filtering.
    """
    if strength <= 0.0:
        return image.copy()
    blurred = cv2.GaussianBlur(image, (0, 0), sigmaX=2.0)
    # Unsharp mask formula
    sharpened = cv2.addWeighted(image, 1.0 + strength, blurred, -strength, 0)
    return np.clip(sharpened, 0, 255).astype(np.uint8)


def generate_histogram_comparison_image(
    ref_img: np.ndarray,
    noisy_img: np.ndarray,
    med_img: np.ndarray,
    mean_img: np.ndarray,
    k_size: int = 3,
    noise_pct: int = 10
) -> np.ndarray:
    """
    Generate an ultra-fast, high-resolution 4-panel histogram comparison canvas.
    Replaces slow Matplotlib rendering (which took 8+ seconds) with vector OpenCV operations (<30ms).
    """
    w_p, h_p = 320, 185
    total_w = w_p * 4
    canvas = np.full((h_p, total_w, 3), 248, dtype=np.uint8)
    
    stages = [
        (ref_img, "1. Original Reference", (180, 100, 30)),                         # Blue
        (noisy_img, f"2. Noisy ({noise_pct}%) [0, 255 Spikes]", (40, 40, 210)),      # Red
        (med_img, f"3. Median Filter ({k_size}x{k_size})", (40, 160, 40)),         # Green
        (mean_img, f"4. Mean Filter ({k_size}x{k_size})", (20, 130, 220))          # Orange
    ]
    
    for idx, (img, title, col) in enumerate(stages):
        ox = idx * w_p
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).ravel()
        
        # Scaling: use 98th percentile of interior bins to prevent extreme noise spikes from crushing the plot
        interior = hist[2:-2]
        int_max = interior.max() if len(interior) > 0 and interior.max() > 0 else hist.max()
        scale_max = max(int_max * 1.25, hist.max() * 0.35, 1.0)
        norm_h = np.clip(hist / scale_max * 110, 0, 115).astype(np.int32)
        
        # Panel frame
        cv2.rectangle(canvas, (ox + 8, 8), (ox + w_p - 8, h_p - 18), (220, 224, 228), 1)
        cv2.rectangle(canvas, (ox + 9, 9), (ox + w_p - 9, h_p - 19), (255, 255, 255), -1)
        
        # Subtle horizontal guide lines
        for gy in [45, 80, 115]:
            cv2.line(canvas, (ox + 18, gy), (ox + w_p - 18, gy), (242, 244, 246), 1)
            
        # Draw filled curve and outline
        baseline = h_p - 28
        pts = [[ox + 18 + int(x * (w_p - 36) / 255), baseline - norm_h[x]] for x in range(256)]
        poly_pts = [[ox + 18, baseline]] + pts + [[ox + w_p - 18, baseline]]
        fill_col = (int(col[0]*0.18 + 209), int(col[1]*0.18 + 209), int(col[2]*0.18 + 209))
        cv2.fillPoly(canvas, [np.array(poly_pts, dtype=np.int32)], fill_col)
        cv2.polylines(canvas, [np.array(pts, dtype=np.int32)], False, col, 2, cv2.LINE_AA)
        
        # Highlight noise impulse spikes at 0 and 255 on noisy panel
        if idx == 1:
            if hist[0] > int_max * 0.4:
                cv2.circle(canvas, (ox + 18, baseline - norm_h[0]), 3, (0, 0, 255), -1)
            if hist[255] > int_max * 0.4:
                cv2.circle(canvas, (ox + w_p - 18, baseline - norm_h[255]), 3, (0, 0, 255), -1)
                
        # Header title and X-axis intensity markers
        cv2.putText(canvas, title, (ox + 16, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (30, 30, 30), 1, cv2.LINE_AA)
        cv2.putText(canvas, "0 (Black)", (ox + 16, h_p - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (120, 120, 120), 1)
        cv2.putText(canvas, "255 (White)", (ox + w_p - 68, h_p - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (120, 120, 120), 1)
        
    return canvas


# =========================================================================
# 2. MORPHOLOGICAL OPERATIONS (PROJECT 2)
# =========================================================================

MORPH_SHAPES = {
    "Rectangle": cv2.MORPH_RECT,
    "Square": cv2.MORPH_RECT,
    "Ellipse": cv2.MORPH_ELLIPSE,
    "Cross": cv2.MORPH_CROSS
}


def get_morphological_kernel(shape_name: str, kernel_size: int) -> np.ndarray:
    """Create the OpenCV structuring element for the selected shape and size."""
    shape_code = MORPH_SHAPES.get(shape_name, cv2.MORPH_RECT)
    return cv2.getStructuringElement(shape_code, (kernel_size, kernel_size))


def apply_morphological_dilation(binary_image: np.ndarray, shape_name: str, kernel_size: int) -> np.ndarray:
    """
    Apply Morphological Dilation: A dilation B.
    Expands foreground pixels to bridge gaps and connect broken character strokes.
    """
    kernel = get_morphological_kernel(shape_name, kernel_size)
    return cv2.dilate(binary_image, kernel)


def apply_morphological_erosion(binary_image: np.ndarray, shape_name: str, kernel_size: int) -> np.ndarray:
    """
    Apply Morphological Erosion: A erosion B.
    Reduces expanded foreground boundaries to help restore original character thickness.
    """
    kernel = get_morphological_kernel(shape_name, kernel_size)
    return cv2.erode(binary_image, kernel)


def apply_morphological_closing(binary_image: np.ndarray, shape_name: str, kernel_size: int) -> np.ndarray:
    """
    Apply Morphological Closing: A . B = Erosion(Dilation(A, B), B).
    Applies dilation followed by erosion using the exact same structuring element
    to bridge breaks while preserving character stroke thickness.
    """
    dilated = apply_morphological_dilation(binary_image, shape_name, kernel_size)
    closed = apply_morphological_erosion(dilated, shape_name, kernel_size)
    return closed


# =========================================================================
# 3. THRESHOLDING & DOCUMENT SEGMENTATION (PROJECT 3)
# =========================================================================

def apply_illumination_correction(gray_img: np.ndarray, method: str = "Morphological Background Division") -> np.ndarray:
    """
    Preprocessing for uneven illumination correction:
    - 'Morphological Background Division': Estimates the background surface via
      morphological closing (to bridge and remove dark text strokes) followed by Gaussian
      smoothing, then divides the input by the smoothed background to cancel out
      uneven illumination gradients and heavy shadows.
    - 'CLAHE': Contrast Limited Adaptive Histogram Equalization.
    """
    if "Morphological" in method:
        # Scale structuring element proportionally to text stroke and document scale
        h, w = gray_img.shape[:2]
        k_w = int(max(w * 0.05, 15)) | 1
        k_h = int(max(h * 0.05, 15)) | 1
        se = cv2.getStructuringElement(cv2.MORPH_RECT, (k_w, k_h))
        # Morphological closing fills dark text strokes, capturing the background illumination
        background = cv2.morphologyEx(gray_img, cv2.MORPH_CLOSE, se)
        # Gaussian blur background to smooth any remaining text impressions
        bg_smooth = cv2.GaussianBlur(background, (k_w | 1, k_h | 1), 0)
        bg_smooth = np.clip(bg_smooth, 1, 255)
        # Divide input by background: brightens shadow areas while maintaining text contrast
        corrected = cv2.divide(gray_img, bg_smooth, scale=255)
        return corrected.astype(np.uint8)
    elif "CLAHE" in method:
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        return clahe.apply(gray_img)
    return gray_img.copy()


def apply_global_threshold(gray_img: np.ndarray, thresh_val: int, invert: bool = False) -> np.ndarray:
    """
    Apply Global Thresholding using a fixed threshold value across the entire image.
    """
    t_type = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
    _, thresh = cv2.threshold(gray_img, thresh_val, 255, t_type)
    return thresh


def apply_adaptive_mean_threshold(gray_img: np.ndarray, block_size: int, C: int, invert: bool = False) -> np.ndarray:
    """
    Apply Adaptive Mean Thresholding.
    Threshold is the mean of the block_size x block_size neighborhood minus C.
    """
    if block_size % 2 == 0:
        block_size += 1
    block_size = max(3, block_size)
    t_type = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
    return cv2.adaptiveThreshold(gray_img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, t_type, block_size, C)


def apply_adaptive_gaussian_threshold(gray_img: np.ndarray, block_size: int, C: int, invert: bool = False) -> np.ndarray:
    """
    Apply Adaptive Gaussian Thresholding.
    Threshold is the Gaussian-weighted sum of neighborhood values minus C.
    """
    if block_size % 2 == 0:
        block_size += 1
    block_size = max(3, block_size)
    t_type = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
    return cv2.adaptiveThreshold(gray_img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, t_type, block_size, C)


# =========================================================================
# 4. LEAF SEGMENTATION & FREEMAN CHAIN CODE (PROJECT 4)
# =========================================================================

# Standard 8-directional Freeman vectors and their codes
# Image coordinate system: x increases right, y increases downward
# 0: E  ( 1,  0)
# 1: NE ( 1, -1)
# 2: N  ( 0, -1)
# 3: NW (-1, -1)
# 4: W  (-1,  0)
# 5: SW (-1,  1)
# 6: S  ( 0,  1)
# 7: SE ( 1,  1)
DIR_TO_CODE_8 = {
    (1, 0): 0,
    (1, -1): 1,
    (0, -1): 2,
    (-1, -1): 3,
    (-1, 0): 4,
    (-1, 1): 5,
    (0, 1): 6,
    (1, 1): 7
}

CODE_TO_NAME_8 = {
    0: "0 (East)",
    1: "1 (North-East)",
    2: "2 (North)",
    3: "3 (North-West)",
    4: "4 (West)",
    5: "5 (South-West)",
    6: "6 (South)",
    7: "7 (South-East)"
}

DIR_TO_CODE_4 = {
    (1, 0): 0,   # East
    (0, -1): 1,  # North
    (-1, 0): 2,  # West
    (0, 1): 3    # South
}


def _compute_otsu_separability(channel: np.ndarray, thresh_val: float) -> float:
    """Compute Otsu's normalized between-class variance ratio in [0, 1]."""
    vals = channel.ravel().astype(np.float64)
    total_var = float(np.var(vals))
    if total_var < 1e-6:
        return 0.0
    bg = vals[vals <= thresh_val]
    fg = vals[vals > thresh_val]
    if bg.size == 0 or fg.size == 0:
        return 0.0
    w0 = bg.size / vals.size
    w1 = fg.size / vals.size
    between_var = w0 * w1 * float((bg.mean() - fg.mean()) ** 2)
    return float(between_var / total_var)


def _orient_foreground_white(thresh_mask: np.ndarray):
    """Ensure leaf foreground is white (255) and outer background is black (0)."""
    h, w = thresh_mask.shape
    border = np.concatenate([
        thresh_mask[0, :],
        thresh_mask[-1, :],
        thresh_mask[:, 0],
        thresh_mask[:, -1]
    ])
    border_white = float(np.mean(border > 127))
    center = thresh_mask[h // 5 : 4 * h // 5, w // 5 : 4 * w // 5]
    center_white = float(np.mean(center > 127)) if center.size > 0 else 0.5
    if border_white > 0.50 or (border_white > 0.40 and center_white < border_white):
        thresh_mask = cv2.bitwise_not(thresh_mask)
        border_white = 1.0 - border_white
    return thresh_mask, border_white


def segment_leaf(img_bgr: np.ndarray) -> np.ndarray:
    """
    Segment the leaf from the background into a clean binary mask (leaf=255, background=0).
    Combines grayscale Otsu thresholding (and chromatic contrast evaluation for color images
    when luminance is confounded by textured neutral backgrounds), automatic polarity
    detection, connected-component noise removal, largest component retention, and small
    internal hole filling without over-smoothing serrated outer leaf edges.
    """
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY) if img_bgr.ndim == 3 else img_bgr.copy()
    gray_blur = cv2.GaussianBlur(gray, (3, 3), 0)
    t_gray, th_gray = cv2.threshold(gray_blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    th_gray, bw_gray = _orient_foreground_white(th_gray)
    best_score = _compute_otsu_separability(gray_blur, t_gray) - 0.35 * bw_gray
    best_thresh = th_gray

    # Evaluate color cues if multi-channel image has genuine chromatic foreground contrast
    if img_bgr.ndim == 3 and img_bgr.shape[2] == 3:
        lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
        a_border = np.concatenate([lab[0, :, 1], lab[-1, :, 1], lab[:, 0, 1], lab[:, -1, 1]])
        b_border = np.concatenate([lab[0, :, 2], lab[-1, :, 2], lab[:, 0, 2], lab[:, -1, 2]])
        dist_ab = np.sqrt((lab[:, :, 1] - np.median(a_border)) ** 2 + (lab[:, :, 2] - np.median(b_border)) ** 2)
        scale_ab = max(1.0, float(np.percentile(dist_ab, 99.5)))
        chroma_dist = np.clip(dist_ab * (255.0 / scale_ab), 0, 255).astype(np.uint8)

        a_inv = (255.0 - lab[:, :, 1])
        lum_green = np.clip(
            (gray.astype(np.float32) / 255.0) * np.clip(a_inv - 110.0, 0, 145.0) * 2.0,
            0, 255
        ).astype(np.uint8)

        for cand_ch in (chroma_dist, lum_green):
            if float(np.std(cand_ch)) < 5.0:
                continue
            cand_blur = cv2.GaussianBlur(cand_ch, (3, 3), 0)
            t_c, th_c = cv2.threshold(cand_blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            th_c, bw_c = _orient_foreground_white(th_c)
            score_c = _compute_otsu_separability(cand_blur, t_c) - 0.35 * bw_c
            if score_c > best_score + 0.03:
                best_score = score_c
                best_thresh = th_c

    # Connected component analysis: remove small isolated noise and retain largest leaf component
    h, w = best_thresh.shape
    min_noise_area = max(32, int(0.002 * h * w))
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
        (best_thresh > 0).astype(np.uint8), connectivity=8
    )
    if num_labels <= 1:
        return best_thresh

    valid_labels = [
        (lbl, int(stats[lbl, cv2.CC_STAT_AREA]))
        for lbl in range(1, num_labels)
        if int(stats[lbl, cv2.CC_STAT_AREA]) >= min_noise_area
    ]
    if valid_labels:
        largest_lbl, largest_area = max(valid_labels, key=lambda item: item[1])
    else:
        areas = stats[1:, cv2.CC_STAT_AREA]
        largest_lbl = 1 + int(np.argmax(areas))
        largest_area = int(areas[largest_lbl - 1])

    leaf_mask = np.where(labels == largest_lbl, 255, 0).astype(np.uint8)

    # Fill small internal holes via padded border flood-fill without smoothing outer edges
    padded = np.zeros((h + 2, w + 2), dtype=np.uint8)
    padded[1:-1, 1:-1] = leaf_mask
    flood = padded.copy()
    cv2.floodFill(flood, None, (0, 0), 255)
    holes_mask = cv2.bitwise_not(flood)[1:-1, 1:-1]

    if np.any(holes_mask > 0):
        max_hole_area = max(200, int(0.05 * largest_area))
        h_num, h_labels, h_stats, _ = cv2.connectedComponentsWithStats(
            (holes_mask > 0).astype(np.uint8), connectivity=8
        )
        for h_idx in range(1, h_num):
            if int(h_stats[h_idx, cv2.CC_STAT_AREA]) <= max_hole_area:
                leaf_mask[h_labels == h_idx] = 255

    return leaf_mask


def extract_leaf_boundary(binary_mask: np.ndarray):
    """
    Extract the external outer contour of the cleaned leaf mask and return:
    - pts: deduplicated, continuous, closed array of (x, y) coordinates
    - contour: OpenCV contour array synchronized with pts
    - perimeter: float arc length
    - area: float contour area
    """
    mask_u8 = (binary_mask > 0).astype(np.uint8) * 255
    contours, _ = cv2.findContours(mask_u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return None, None, 0.0, 0.0

    largest_contour = max(contours, key=cv2.contourArea)
    raw_pts = largest_contour.reshape(-1, 2)
    if len(raw_pts) == 0:
        return None, None, 0.0, 0.0

    # Remove consecutive duplicate coordinates (including closing wraparound)
    cleaned = [raw_pts[0]]
    for pt in raw_pts[1:]:
        if pt[0] != cleaned[-1][0] or pt[1] != cleaned[-1][1]:
            cleaned.append(pt)
    if len(cleaned) > 1 and (cleaned[-1][0] == cleaned[0][0] and cleaned[-1][1] == cleaned[0][1]):
        cleaned.pop()

    # Verify 8-connected continuity around the closed boundary; bridge any rare gap pixel-by-pixel
    continuous = []
    n_clean = len(cleaned)
    for i in range(n_clean):
        cx, cy = int(cleaned[i][0]), int(cleaned[i][1])
        nx, ny = int(cleaned[(i + 1) % n_clean][0]), int(cleaned[(i + 1) % n_clean][1])
        continuous.append([cx, cy])
        while max(abs(nx - cx), abs(ny - cy)) > 1:
            cx += int(np.sign(nx - cx))
            cy += int(np.sign(ny - cy))
            if cx != nx or cy != ny:
                continuous.append([cx, cy])

    pts = np.asarray(continuous, dtype=np.int32)
    cleaned_contour = pts.reshape(-1, 1, 2)
    area = float(cv2.contourArea(cleaned_contour))
    perimeter = float(cv2.arcLength(cleaned_contour, closed=True))
    return pts, cleaned_contour, perimeter, area


def generate_8_directional_chain_code(pts: np.ndarray):
    """
    Generate 8-directional Freeman Chain Code from closed boundary points.
    Orthogonal steps contribute distance 1.0; diagonal steps contribute sqrt(2).
    Returns (chain_code, total_boundary_length).
    """
    if pts is None or len(pts) < 2:
        return [], 0.0

    chain_code = []
    total_length = 0.0
    sqrt2 = float(np.sqrt(2.0))
    n = len(pts)

    for i in range(n):
        cx, cy = int(pts[i][0]), int(pts[i][1])
        nx, ny = int(pts[(i + 1) % n][0]), int(pts[(i + 1) % n][1])
        while cx != nx or cy != ny:
            step_x = int(np.sign(nx - cx))
            step_y = int(np.sign(ny - cy))
            code = DIR_TO_CODE_8.get((step_x, step_y))
            if code is not None:
                chain_code.append(code)
                total_length += 1.0 if (code % 2 == 0) else sqrt2
            cx += step_x
            cy += step_y

    return chain_code, total_length


def generate_4_directional_chain_code(pts: np.ndarray):
    """
    Generate rotation-equivariant 4-directional Freeman Chain Code (East=0, North=1, West=2, South=3).
    Decomposes diagonal steps into orthogonal unit steps along the contour's interior/foreground side
    so 90/180/270-degree rotations produce cyclically rotated codes without diagonal order bias.
    Returns (chain_code_4, total_steps).
    """
    if pts is None or len(pts) < 2:
        return [], 0

    signed_area = float(cv2.contourArea(np.asarray(pts, dtype=np.int32).reshape(-1, 1, 2), oriented=True))
    chain_code_4 = []
    n = len(pts)

    for i in range(n):
        cx, cy = int(pts[i][0]), int(pts[i][1])
        nx, ny = int(pts[(i + 1) % n][0]), int(pts[(i + 1) % n][1])
        while cx != nx or cy != ny:
            step_x = int(np.sign(nx - cx))
            step_y = int(np.sign(ny - cy))
            if step_x != 0 and step_y != 0:
                # Choose foreground-side orthogonal turn order consistently with contour winding
                x_first = (step_x * step_y < 0) if signed_area < 0 else (step_x * step_y > 0)
                if x_first:
                    chain_code_4.append(0 if step_x > 0 else 2)
                    chain_code_4.append(1 if step_y < 0 else 3)
                else:
                    chain_code_4.append(1 if step_y < 0 else 3)
                    chain_code_4.append(0 if step_x > 0 else 2)
            elif step_x != 0:
                chain_code_4.append(0 if step_x > 0 else 2)  # East / West
            elif step_y != 0:
                chain_code_4.append(1 if step_y < 0 else 3)  # North / South
            cx += step_x
            cy += step_y

    return chain_code_4, len(chain_code_4)


def compute_differential_chain_code(chain_code: list, modulus: int) -> list:
    """
    Compute circular first difference of a Freeman chain code:
    d[i] = (c[(i + 1) % N] - c[i]) mod modulus
    """
    n = len(chain_code)
    if n == 0:
        return []
    return [(int(chain_code[(i + 1) % n]) - int(chain_code[i])) % modulus for i in range(n)]


def _lex_min_circular_shift(seq: list) -> list:
    """Find lexicographically smallest circular shift in O(N) time via Booth's algorithm."""
    n = len(seq)
    if n <= 1:
        return list(seq)
    doubled = list(seq) + list(seq)
    failure = [-1] * (2 * n)
    k = 0
    for j in range(1, 2 * n):
        sj = doubled[j]
        i = failure[j - k - 1]
        while i != -1 and sj != doubled[k + i + 1]:
            if sj < doubled[k + i + 1]:
                k = j - i - 1
            i = failure[i]
        if sj != doubled[k + i + 1]:
            if sj < doubled[k]:
                k = j
            failure[j - k] = -1
        else:
            failure[j - k] = i + 1
    return list(doubled[k : k + n])


def compute_shape_number(chain_code: list, modulus: int):
    """
    Compute the differential chain code and normalized Shape Number
    (lexicographically smallest circular shift of the first-difference sequence).
    Returns (differential_code, shape_number).
    """
    diff_code = compute_differential_chain_code(chain_code, modulus)
    shape_number = _lex_min_circular_shift(diff_code)
    return diff_code, shape_number


def rotate_leaf_image(img_bgr: np.ndarray, angle_deg: float) -> np.ndarray:
    """
    Rotate leaf image around its center without cropping the leaf, filling any
    exposed outer corners with the natural border median color. Uses lossless
    pixel-exact rotation for 0, 90, 180, and 270 degrees.
    """
    norm_angle = float(angle_deg) % 360.0
    if abs(norm_angle) < 1e-6:
        return img_bgr.copy()
    if abs(norm_angle - 90.0) < 1e-6:
        return cv2.rotate(img_bgr, cv2.ROTATE_90_CLOCKWISE)
    if abs(norm_angle - 180.0) < 1e-6:
        return cv2.rotate(img_bgr, cv2.ROTATE_180)
    if abs(norm_angle - 270.0) < 1e-6:
        return cv2.rotate(img_bgr, cv2.ROTATE_90_COUNTERCLOCKWISE)

    border_pixels = np.concatenate(
        [img_bgr[0, :], img_bgr[-1, :], img_bgr[:, 0], img_bgr[:, -1]], axis=0
    )
    bg_color = tuple(int(v) for v in np.median(border_pixels, axis=0))
    h, w = img_bgr.shape[:2]
    cx, cy = w / 2.0, h / 2.0
    rot_matrix = cv2.getRotationMatrix2D((cx, cy), -norm_angle, 1.0)
    cos_a = abs(rot_matrix[0, 0])
    sin_a = abs(rot_matrix[0, 1])
    new_w = int(np.ceil(h * sin_a + w * cos_a))
    new_h = int(np.ceil(h * cos_a + w * sin_a))
    rot_matrix[0, 2] += (new_w / 2.0) - cx
    rot_matrix[1, 2] += (new_h / 2.0) - cy
    return cv2.warpAffine(
        img_bgr,
        rot_matrix,
        (new_w, new_h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=bg_color
    )


def translate_leaf_image_and_mask(
    img_bgr: np.ndarray,
    binary_mask: np.ndarray,
    dx: int,
    dy: int,
    max_pad: int = 80
):
    """
    Place the segmented leaf on a padded frame and translate it by (dx, dy)
    without cropping or altering leaf orientation/segmentation.
    Returns (orig_canvas, trans_canvas, orig_mask, trans_mask, orig_centroid, trans_centroid).
    """
    h, w = img_bgr.shape[:2]
    pad = max(abs(int(dx)), abs(int(dy)), int(max_pad))
    sx = max(-pad, min(pad, int(dx)))
    sy = max(-pad, min(pad, int(dy)))

    seg_fg = cv2.bitwise_and(img_bgr, img_bgr, mask=binary_mask)
    canvas_h, canvas_w = h + 2 * pad, w + 2 * pad

    orig_canvas = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)
    orig_mask = np.zeros((canvas_h, canvas_w), dtype=np.uint8)
    orig_canvas[pad : pad + h, pad : pad + w] = seg_fg
    orig_mask[pad : pad + h, pad : pad + w] = binary_mask

    trans_canvas = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)
    trans_mask = np.zeros((canvas_h, canvas_w), dtype=np.uint8)
    trans_canvas[pad + sy : pad + sy + h, pad + sx : pad + sx + w] = seg_fg
    trans_mask[pad + sy : pad + sy + h, pad + sx : pad + sx + w] = binary_mask

    moments = cv2.moments(binary_mask)
    if moments["m00"] > 0:
        cx_local = int(round(moments["m10"] / moments["m00"]))
        cy_local = int(round(moments["m01"] / moments["m00"]))
    else:
        cx_local, cy_local = w // 2, h // 2

    orig_centroid = (pad + cx_local, pad + cy_local)
    trans_centroid = (pad + sx + cx_local, pad + sy + cy_local)
    return orig_canvas, trans_canvas, orig_mask, trans_mask, orig_centroid, trans_centroid


def extract_shape_features(contour: np.ndarray, chain_code_8: list) -> np.ndarray:
    """
    Extract an 11-dimensional L2-normalized descriptor invariant to contour starting point,
    contour length/scale, and rotation:
    - 8 bins: blended normalized first-difference (differential) Freeman chain code histogram
      and normalized 64-point resampled boundary turning-angle histogram
    - 3 normalized geometric descriptors: Circularity, minAreaRect Elongation, Solidity
    """
    area = float(cv2.contourArea(contour))
    perimeter = float(cv2.arcLength(contour, closed=True))
    hull = cv2.convexHull(contour)
    hull_area = float(cv2.contourArea(hull))
    _, (mw, mh), _ = cv2.minAreaRect(contour)

    # 1. Normalized first-difference 8-direction chain code histogram (rotation + start invariant)
    diff_hist = np.zeros(8, dtype=np.float64)
    if chain_code_8 and len(chain_code_8) > 1:
        n_c = len(chain_code_8)
        for i in range(n_c):
            diff_code = (chain_code_8[(i + 1) % n_c] - chain_code_8[i]) % 8
            diff_hist[diff_code] += 1.0
        diff_hist /= float(n_c)

    # 2. Scale-normalized, starting-point-invariant turning-angle histogram over all N closed contour points
    turn_hist = np.zeros(8, dtype=np.float64)
    pts = contour.reshape(-1, 2).astype(np.float64)
    n_pts = len(pts)
    if n_pts >= 8:
        stride = max(1, n_pts // 64)
        v_in = pts - np.roll(pts, stride, axis=0)
        v_out = np.roll(pts, -stride, axis=0) - pts
        ang_in = np.arctan2(v_in[:, 1], v_in[:, 0])
        ang_out = np.arctan2(v_out[:, 1], v_out[:, 0])
        delta_angles = (ang_out - ang_in) % (2.0 * np.pi)
        angle_bins = np.floor((delta_angles + np.pi / 8.0) / (np.pi / 4.0)).astype(int) % 8
        turn_hist = np.bincount(angle_bins, minlength=8).astype(np.float64) / float(n_pts)
    else:
        turn_hist = diff_hist.copy()

    chain_desc = 0.5 * diff_hist + 0.5 * turn_hist
    chain_norm = float(np.linalg.norm(chain_desc))
    if chain_norm > 0:
        chain_desc = chain_desc / chain_norm

    # 3. Rotation- and scale-invariant region geometry strictly bounded in [0, 1]
    circularity = min(1.0, (4.0 * np.pi * area) / (perimeter ** 2)) if perimeter > 0 else 0.0
    elongation = min(mw, mh) / max(mw, mh) if max(mw, mh) > 0 else 1.0
    solidity = min(1.0, area / hull_area) if hull_area > 0 else 0.0
    geom_desc = np.array([circularity, elongation, solidity], dtype=np.float64) * 1.5

    feature_vec = np.hstack([chain_desc, geom_desc])
    vec_norm = float(np.linalg.norm(feature_vec))
    return (feature_vec / vec_norm) if vec_norm > 0 else feature_vec


def compute_shape_similarity(feat1: np.ndarray, feat2: np.ndarray) -> float:
    """
    Compute similarity percentage between two normalized feature vectors
    using cosine similarity clamped between 0% and 100%.
    """
    norm1 = np.linalg.norm(feat1)
    norm2 = np.linalg.norm(feat2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    cosine_sim = np.dot(feat1, feat2) / (norm1 * norm2)
    score = max(0.0, min(1.0, float(cosine_sim))) * 100.0
    return round(score, 2)
