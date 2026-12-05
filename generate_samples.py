"""
Script to generate standard, high-quality sample images for all 4 DIP mini-projects.
"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def ensure_dir(d):
    os.makedirs(d, exist_ok=True)

# -------------------------------------------------------------------------
# 1. NOISE REMOVAL SAMPLE IMAGES (5 images)
# -------------------------------------------------------------------------
def generate_noise_removal_samples():
    base = "sample_images/noise_removal"
    ensure_dir(base)
    
    # Image 1: Cameraman style scene
    img1 = np.full((320, 320, 3), 220, dtype=np.uint8)
    # Sky and ground
    cv2.rectangle(img1, (0, 200), (320, 320), (100, 100, 100), -1)
    # Buildings in background
    cv2.rectangle(img1, (30, 100), (70, 200), (160, 160, 160), -1)
    cv2.rectangle(img1, (80, 80), (130, 200), (140, 140, 140), -1)
    cv2.rectangle(img1, (140, 120), (180, 200), (170, 170, 170), -1)
    # Windows
    for r in range(100, 190, 18):
        cv2.rectangle(img1, (90, r), (100, r + 10), (240, 240, 240), -1)
        cv2.rectangle(img1, (110, r), (120, r + 10), (240, 240, 240), -1)
    # Cameraman coat and head
    cv2.circle(img1, (220, 130), 22, (30, 30, 30), -1) # Head
    pts_coat = np.array([[190, 260], [250, 260], [235, 150], [205, 150]], np.int32)
    cv2.fillPoly(img1, [pts_coat], (20, 20, 20))
    # Tripod & Camera
    cv2.rectangle(img1, (170, 125), (195, 145), (10, 10, 10), -1)
    cv2.line(img1, (185, 145), (160, 270), (10, 10, 10), 3)
    cv2.line(img1, (185, 145), (185, 270), (10, 10, 10), 3)
    cv2.line(img1, (185, 145), (210, 270), (10, 10, 10), 3)
    cv2.imwrite(os.path.join(base, "sample1_cameraman.png"), img1)

    # Image 2: Geometric Shapes (sharp edges & solid colors)
    img2 = np.full((320, 320, 3), 245, dtype=np.uint8)
    cv2.circle(img2, (100, 100), 55, (40, 60, 200), -1) # Red circle
    cv2.rectangle(img2, (180, 50), (280, 150), (40, 180, 60), -1) # Green square
    tri_pts = np.array([[160, 180], [270, 290], [50, 290]], np.int32)
    cv2.fillPoly(img2, [tri_pts], (200, 120, 30)) # Blue triangle
    cv2.circle(img2, (160, 220), 25, (255, 255, 255), -1)
    cv2.imwrite(os.path.join(base, "sample2_geometric_shapes.png"), img2)

    # Image 3: Scenic Lake Landscape
    img3 = np.zeros((320, 320, 3), dtype=np.uint8)
    for y in range(320):
        if y < 160: # Sky gradient
            img3[y, :] = [240 - int(y * 0.4), 180 - int(y * 0.3), 80 + int(y * 0.4)]
        else: # Lake reflection
            img3[y, :] = [180 + int((y - 160) * 0.3), 130 + int((y - 160) * 0.2), 60]
    # Mountains
    m1 = np.array([[0, 160], [80, 70], [160, 160]], np.int32)
    m2 = np.array([[120, 160], [210, 50], [300, 160]], np.int32)
    cv2.fillPoly(img3, [m1], (110, 90, 80))
    cv2.fillPoly(img3, [m2], (90, 70, 65))
    cv2.circle(img3, (70, 60), 24, (255, 255, 200), -1) # Sun
    cv2.imwrite(os.path.join(base, "sample3_scenery.png"), img3)

    # Image 4: Fine Texture / Pattern
    img4 = np.zeros((320, 320, 3), dtype=np.uint8)
    x = np.linspace(-3, 3, 320)
    y = np.linspace(-3, 3, 320)
    X, Y = np.meshgrid(x, y)
    R = np.sqrt(X**2 + Y**2)
    pattern = (np.sin(R * 10) * 127 + 128).astype(np.uint8)
    img4[:, :, 0] = pattern
    img4[:, :, 1] = np.rot90(pattern)
    img4[:, :, 2] = (img4[:, :, 0] // 2 + img4[:, :, 1] // 2)
    cv2.imwrite(os.path.join(base, "sample4_concentric_texture.png"), img4)

    # Image 5: Fruit Basket / Still Life
    img5 = np.full((320, 320, 3), 230, dtype=np.uint8)
    # Table
    cv2.rectangle(img5, (0, 220), (320, 320), (140, 100, 70), -1)
    # Basket
    cv2.ellipse(img5, (160, 220), (100, 50), 0, 0, 180, (70, 110, 180), -1)
    # Fruits (Orange, Apple, Lime)
    cv2.circle(img5, (130, 195), 32, (30, 140, 240), -1) # Orange
    cv2.circle(img5, (180, 190), 35, (40, 40, 220), -1)  # Red Apple
    cv2.circle(img5, (155, 175), 24, (60, 200, 80), -1)  # Green Lime
    cv2.imwrite(os.path.join(base, "sample5_fruits_still_life.png"), img5)
    print("Created 5 noise removal sample images.")

# -------------------------------------------------------------------------
# 2. RESTORATION OF BROKEN CHARACTERS (3 images)
# -------------------------------------------------------------------------
def generate_broken_character_samples():
    base = "sample_images/documents"
    ensure_dir(base)

    # Helper: create text image and introduce fine breaks
    def create_broken_doc(lines, title="DOCUMENT SAMPLE"):
        img = Image.new("L", (600, 340), color=255)
        draw = ImageDraw.Draw(img)
        # We can use default bitmap font or simple text
        y = 25
        draw.text((30, y), title, fill=0)
        y += 40
        draw.line([(30, y), (570, y)], fill=100, width=2)
        y += 20
        for line in lines:
            draw.text((30, y), line, fill=0)
            y += 32
        
        arr = np.array(img)
        
        # Now introduce deliberate horizontal and vertical micro-breaks into the characters
        # Text pixels are ~0 (black), background is 255 (white).
        # We introduce small white slits (width 1 to 2 pixels) across character strokes
        broken = arr.copy()
        h, w = broken.shape
        # Add random horizontal break slits
        for _ in range(45):
            bx = np.random.randint(30, 550)
            by = np.random.randint(25, 300)
            length = np.random.randint(3, 7)
            broken[by, bx:min(bx + length, w)] = 255
        
        # Add random vertical break slits
        for _ in range(45):
            bx = np.random.randint(30, 550)
            by = np.random.randint(25, 300)
            height = np.random.randint(3, 6)
            broken[by:min(by + height, h), bx] = 255
            
        # Add a light paper grain
        noise = np.random.normal(0, 5, broken.shape).astype(np.int16)
        doc_noisy = np.clip(broken.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        return doc_noisy

    doc1 = create_broken_doc([
        "DIGITAL IMAGE PROCESSING",
        "LAB EXPERIMENT: MORPHOLOGICAL CLOSING",
        "Problem: Restoration of broken characters in scanned texts.",
        "Dilation bridges small fractures across character strokes.",
        "Erosion subsequently restores nominal stroke thickness."
    ], "SAMPLE 1: TECHNICAL REPORT")
    cv2.imwrite(os.path.join(base, "sample1_broken_text.png"), doc1)

    doc2 = create_broken_doc([
        "SUPERMARKET RETAIL RECEIPT #88412",
        "ITEM 01: MILK 1L           $ 2.49",
        "ITEM 02: WHOLE WHEAT BREAD $ 3.15",
        "ITEM 03: FRESH APPLES 1KG  $ 4.80",
        "SUBTOTAL                   $10.44",
        "STATUS: TRANSACTION VERIFIED"
    ], "SAMPLE 2: SCANNED THERMAL RECEIPT")
    cv2.imwrite(os.path.join(base, "sample2_scanned_receipt.png"), doc2)

    doc3 = create_broken_doc([
        "MATHEMATICAL MORPHOLOGY PRINCIPLES",
        "A closing B = (A dilation B) erosion B",
        "Connected components count decreases after closing.",
        "Discontinuous character strokes are reunited.",
        "Structuring element shape controls bridging direction."
    ], "SAMPLE 3: THEORETICAL NOTES")
    cv2.imwrite(os.path.join(base, "sample3_handwritten_breaks.png"), doc3)
    print("Created 3 broken characters document samples.")

# -------------------------------------------------------------------------
# 3. DOCUMENT SEGMENTATION UNDER UNEVEN LIGHTING (3 images)
# -------------------------------------------------------------------------
def generate_uneven_lighting_samples():
    base = "sample_images/uneven_lighting"
    ensure_dir(base)

    def make_clean_document(lines, title):
        img = Image.new("L", (620, 380), color=240)
        draw = ImageDraw.Draw(img)
        draw.text((40, 30), title, fill=20)
        draw.line([(40, 60), (580, 60)], fill=50, width=2)
        y = 80
        for l in lines:
            draw.text((40, y), l, fill=25)
            y += 30
        return np.array(img)

    lines_common = [
        "Digital Image Processing Mini Project",
        "Topic: Document Segmentation Under Uneven Lighting",
        "Standard global thresholding uses a single fixed threshold.",
        "When illumination is non-uniform or shadows are present,",
        "global thresholding erroneously misclassifies text regions.",
        "Adaptive thresholding calculates localized thresholds per pixel,",
        "enabling robust extraction of text even in dark shadowed zones."
    ]

    clean_doc = make_clean_document(lines_common, "DOCUMENT SAMPLE - ILLUMINATION TEST")
    h, w = clean_doc.shape

    # Sample 1: Diagonal Strong Shadow
    # Create smooth diagonal shadow mask across bottom right
    X, Y = np.meshgrid(np.arange(w), np.arange(h))
    diag = (X + Y) / (w + h) # 0 at top-left, 1 at bottom-right
    # Sharp shadow boundary with smooth transition
    shadow_mask = 1.0 - 0.75 / (1.0 + np.exp(-(diag - 0.5) * 20))
    sample1 = np.clip(clean_doc * shadow_mask, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(base, "sample1_diagonal_shadow.png"), sample1)

    # Sample 2: Corner Flash / Vignette
    # Bright center-left spotlight, very dim corners
    cx, cy = int(w * 0.35), int(h * 0.4)
    dist = np.sqrt((X - cx)**2 + (Y - cy)**2)
    max_d = np.sqrt(w**2 + h**2) * 0.6
    vignette = np.clip(1.1 - (dist / max_d)**1.5 * 0.85, 0.2, 1.0)
    sample2 = np.clip(clean_doc * vignette, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(base, "sample2_corner_flash.png"), sample2)

    # Sample 3: Linear Horizontal Illumination Gradient
    # Very dark on left (0.25), bright on right (1.0)
    grad = np.linspace(0.28, 1.0, w)[None, :]
    grad = np.repeat(grad, h, axis=0)
    sample3 = np.clip(clean_doc * grad, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(base, "sample3_gradient_lighting.png"), sample3)
    print("Created 3 uneven lighting document samples.")

# -------------------------------------------------------------------------
# 4. LEAF SHAPE SAMPLES (5 categories, 2 samples each = 10 images)
# -------------------------------------------------------------------------
def generate_leaf_samples():
    base = "sample_images/leaves"
    categories = ["maple", "oak", "mango", "betel", "ginkgo"]
    for cat in categories:
        ensure_dir(os.path.join(base, cat))

    def save_leaf_image(path, mask):
        # Place leaf mask on realistic light background
        h, w = mask.shape
        img = np.full((h, w, 3), 245, dtype=np.uint8) # light background
        # Give leaf a nice natural green color with subtle variation
        leaf_color = np.array([34, 139, 34], dtype=np.uint8) # BGR: Forest Green
        img[mask > 0] = leaf_color
        # Add smooth border
        cv2.imwrite(path, img)

    size = (360, 360)

    # Category 1: Maple (Palmate 5-lobed)
    for i, scale in enumerate([1.0, 0.9], 1):
        mask = np.zeros(size, dtype=np.uint8)
        cx, cy = 180, 200
        # Draw central lobe, lateral lobes, basal lobes and petiole
        pts_maple = [
            (cx, int(cy - 140 * scale)),       # Tip of center lobe
            (cx + int(30 * scale), cy - int(90 * scale)),
            (cx + int(110 * scale), cy - int(90 * scale)),  # Tip right upper lobe
            (cx + int(60 * scale), cy - int(40 * scale)),
            (cx + int(100 * scale), cy + int(10 * scale)),   # Tip right lower lobe
            (cx + int(30 * scale), cy + int(30 * scale)),
            (cx, cy + int(70 * scale)),         # Base
            (cx - int(30 * scale), cy + int(30 * scale)),
            (cx - int(100 * scale), cy + int(10 * scale)),  # Tip left lower lobe
            (cx - int(60 * scale), cy - int(40 * scale)),
            (cx - int(110 * scale), cy - int(90 * scale)),  # Tip left upper lobe
            (cx - int(30 * scale), cy - int(90 * scale)),
        ]
        cv2.fillPoly(mask, [np.array(pts_maple, np.int32)], 255)
        # Petiole (stem)
        cv2.line(mask, (cx, cy + int(70 * scale)), (cx, cy + int(120 * scale)), 255, 4)
        # Smooth contour slightly
        mask = cv2.GaussianBlur(mask, (7, 7), 2)
        _, mask = cv2.threshold(mask, 100, 255, cv2.THRESH_BINARY)
        save_leaf_image(f"{base}/maple/maple_sample_{i}.png", mask)

    # Category 2: Oak (Sinuate / multi-lobed elongated)
    for i, scale in enumerate([1.0, 0.88], 1):
        mask = np.zeros(size, dtype=np.uint8)
        cx, cy = 180, 180
        # Draw wavy lobed silhouette
        pts_oak = []
        angles = np.linspace(-np.pi/2, 3*np.pi/2, 120)
        for a in angles:
            # Radius modulated by sinusoidal lobes
            r = (110 + 25 * np.cos(6 * a)) * scale
            # Elongate vertically
            px = int(cx + r * 0.55 * np.cos(a))
            py = int(cy + r * 1.05 * np.sin(a))
            pts_oak.append((px, py))
        cv2.fillPoly(mask, [np.array(pts_oak, np.int32)], 255)
        cv2.line(mask, (cx, cy + int(115 * scale)), (cx, cy + int(155 * scale)), 255, 4)
        mask = cv2.GaussianBlur(mask, (7, 7), 2)
        _, mask = cv2.threshold(mask, 100, 255, cv2.THRESH_BINARY)
        save_leaf_image(f"{base}/oak/oak_sample_{i}.png", mask)

    # Category 3: Mango (Lanceolate / elongated narrow smooth)
    for i, scale in enumerate([1.0, 0.9], 1):
        mask = np.zeros(size, dtype=np.uint8)
        cx, cy = 180, 180
        # Smooth lanceolate ellipse with pointed tips
        pts_mango = []
        for t in np.linspace(0, 2 * np.pi, 100):
            # Narrow width, long length
            px = int(cx + (40 * np.sin(t)) * scale)
            py = int(cy - (130 * np.cos(t) - 15 * np.cos(2*t)) * scale)
            pts_mango.append((px, py))
        cv2.fillPoly(mask, [np.array(pts_mango, np.int32)], 255)
        cv2.line(mask, (cx, cy + int(135 * scale)), (cx, cy + int(165 * scale)), 255, 3)
        mask = cv2.GaussianBlur(mask, (5, 5), 1.5)
        _, mask = cv2.threshold(mask, 100, 255, cv2.THRESH_BINARY)
        save_leaf_image(f"{base}/mango/mango_sample_{i}.png", mask)

    # Category 4: Betel (Cordate / Heart-shaped wide)
    for i, scale in enumerate([1.0, 0.92], 1):
        mask = np.zeros(size, dtype=np.uint8)
        cx, cy = 180, 175
        # Mathematical cardioid / heart curve
        pts_betel = []
        for t in np.linspace(0, 2 * np.pi, 120):
            px = int(cx + 105 * np.sin(t)**3 * scale)
            py = int(cy - (90 * np.cos(t) - 35 * np.cos(2*t) - 15 * np.cos(3*t) - 10 * np.cos(4*t)) * scale)
            pts_betel.append((px, py))
        cv2.fillPoly(mask, [np.array(pts_betel, np.int32)], 255)
        cv2.line(mask, (cx, cy + int(100 * scale)), (cx, cy + int(140 * scale)), 255, 4)
        mask = cv2.GaussianBlur(mask, (5, 5), 1.5)
        _, mask = cv2.threshold(mask, 100, 255, cv2.THRESH_BINARY)
        save_leaf_image(f"{base}/betel/betel_sample_{i}.png", mask)

    # Category 5: Ginkgo (Fan-shaped bilobed)
    for i, scale in enumerate([1.0, 0.9], 1):
        mask = np.zeros(size, dtype=np.uint8)
        cx, cy = 180, 220
        # Fan shape: wedge with wavy top margin and central notch
        pts_ginkgo = [(cx, cy)]
        for angle in np.linspace(-130, -50, 70):
            rad = np.radians(angle)
            r = (130 + 15 * np.sin(rad * 4) - 20 * np.exp(-((angle + 90)/12)**2)) * scale
            px = int(cx + r * np.cos(rad))
            py = int(cy + r * np.sin(rad))
            pts_ginkgo.append((px, py))
        cv2.fillPoly(mask, [np.array(pts_ginkgo, np.int32)], 255)
        cv2.line(mask, (cx, cy), (cx, cy + int(60 * scale)), 255, 4)
        mask = cv2.GaussianBlur(mask, (5, 5), 1.5)
        _, mask = cv2.threshold(mask, 100, 255, cv2.THRESH_BINARY)
        save_leaf_image(f"{base}/ginkgo/ginkgo_sample_{i}.png", mask)
    print("Created 10 leaf samples across 5 categories.")

if __name__ == "__main__":
    generate_noise_removal_samples()
    generate_broken_character_samples()
    generate_uneven_lighting_samples()
    generate_leaf_samples()
    print("All sample images successfully generated!")
