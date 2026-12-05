"""
PROJECT 4: LEAF SHAPE REPRESENTATION USING CHAIN CODES
Demonstrates Freeman 4-directional and 8-directional Chain Codes,
boundary length calculation, descriptor comparison, object matching/classification,
and evaluation across 5 real leaf categories.
"""

import hashlib
import importlib
import os
import cv2
import numpy as np
import pandas as pd
import streamlit as st

import utils.image_processing as _ip_mod
if (
    not hasattr(_ip_mod, "compute_shape_number")
    or not hasattr(_ip_mod, "rotate_leaf_image")
    or not hasattr(_ip_mod, "translate_leaf_image_and_mask")
):
    _ip_mod = importlib.reload(_ip_mod)
    st.cache_data.clear()

from utils.image_processing import (
    segment_leaf,
    extract_leaf_boundary,
    generate_8_directional_chain_code,
    generate_4_directional_chain_code,
    compute_shape_number,
    rotate_leaf_image,
    translate_leaf_image_and_mask,
    extract_shape_features,
    compute_shape_similarity
)

st.set_page_config(page_title="Project 4: Leaf Chain Codes", page_icon="🍃", layout="wide")

# Safe path resolution
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_LEAF_DIR = os.path.join(BASE_DIR, "assets", "leaf_shapes")
FALLBACK_LEAF_DIR = os.path.join(BASE_DIR, "sample_images", "leaves")

def resolve_leaf_path(filename: str) -> str:
    primary = os.path.join(ASSET_LEAF_DIR, filename)
    if os.path.exists(primary):
        return primary
    for root, _, files in os.walk(FALLBACK_LEAF_DIR):
        if filename in files:
            return os.path.join(root, filename)
    return primary

# Navigation header
col_nav, col_title = st.columns([1, 5])
with col_nav:
    st.page_link("Home.py", label="Back to Home", icon="🏠")
with col_title:
    st.title("Project 4: Leaf Shape Representation Using Chain Codes")
    st.caption("Represent leaf contours using 4-directional and 8-directional Freeman Chain Codes and perform shape classification.")

st.markdown("---")

# Sidebar Navigation & Controls
st.sidebar.title("📌 Navigation")
st.sidebar.page_link("Home.py", label="Home", icon="🏠")
st.sidebar.page_link("pages/1_Noise_Removal.py", label="1. Noise Removal", icon="🔬")
st.sidebar.page_link("pages/2_Broken_Character_Restoration.py", label="2. Broken Characters", icon="📝")
st.sidebar.page_link("pages/3_Document_Segmentation.py", label="3. Document Segmentation", icon="💡")
st.sidebar.page_link("pages/4_Leaf_Chain_Code.py", label="4. Leaf Chain Codes", icon="🍃")
st.sidebar.markdown("---")
st.sidebar.header("⚙️ Leaf Image Selection")

# Exactly the 5 Required Leaf Categories
LEAF_CATEGORIES = {
    "neem": {
        "name": "Neem Leaf",
        "scientific": "Azadirachta indica",
        "icon": "🌱",
        "train_file": "2_neem_leaf.png",
        "test_file": "neem_sample_2.png"
    },
    "peepal": {
        "name": "Peepal Leaf",
        "scientific": "Ficus religiosa",
        "icon": "🍃",
        "train_file": "3_peepal_leaf.png",
        "test_file": "peepal_sample_2.png"
    },
    "oval": {
        "name": "Oval Leaf",
        "scientific": "Apple / Ovate",
        "icon": "🍏",
        "train_file": "5_oval_leaf.png",
        "test_file": "oval_sample_2.png"
    },
    "bamboo": {
        "name": "Bamboo Leaf",
        "scientific": "Linear / Narrow",
        "icon": "🎋",
        "train_file": "6_bamboo_leaf.png",
        "test_file": "bamboo_sample_2.png"
    },
    "serrated": {
        "name": "Serrated Leaf (Tulsi)",
        "scientific": "Holy Basil / Ocimum",
        "icon": "🌿",
        "train_file": "8_serrated_leaf.png",
        "test_file": "serrated_sample_2.png"
    }
}

def _compute_file_sha256(filepath: str) -> str:
    """Compute SHA-256 digest of a file for duplicate detection."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@st.cache_data
def load_reference_dataset():
    """
    Load and pre-extract descriptors for the 5 reference leaf categories.
    """
    dataset = {}
    for cat_id, meta in LEAF_CATEGORIES.items():
        ref_path = resolve_leaf_path(meta["train_file"])
        if os.path.exists(ref_path):
            img = cv2.imread(ref_path)
            if img is None:
                continue
            mask = segment_leaf(img)
            pts, cnt, peri, area = extract_leaf_boundary(mask)
            if pts is not None and len(pts) > 5:
                c8, len8 = generate_8_directional_chain_code(pts)
                c4, len4 = generate_4_directional_chain_code(pts)
                feats = extract_shape_features(cnt, c8)
                dataset[cat_id] = {
                    "id": cat_id,
                    "name": meta["name"],
                    "icon": meta["icon"],
                    "filename": meta["train_file"],
                    "filepath": os.path.abspath(ref_path),
                    "file_hash": _compute_file_sha256(ref_path),
                    "img": img,
                    "mask": mask,
                    "pts": pts,
                    "contour": cnt,
                    "perimeter": peri,
                    "area": area,
                    "chain_code_8": c8,
                    "length_8": len8,
                    "chain_code_4": c4,
                    "length_4": len4,
                    "features": feats
                }
    return dataset

REF_DATASET = load_reference_dataset()

# -----------------------------------------------------------------------------
# 1. Leaf Image Selection or Upload
# -----------------------------------------------------------------------------
source_choice = st.sidebar.radio("Choose Input Method:", ["Select Sample Leaf", "Upload Custom Leaf"])

sample_options = {
    "1. Neem Leaf": "neem",
    "2. Peepal Leaf": "peepal",
    "3. Oval Leaf": "oval",
    "4. Bamboo Leaf": "bamboo",
    "5. Serrated Leaf (Tulsi)": "serrated"
}

leaf_bgr = None
leaf_title = ""
ground_truth_category = None

if source_choice == "Select Sample Leaf":
    chosen_label = st.sidebar.selectbox("Choose a Sample Leaf:", list(sample_options.keys()))
    cat_key = sample_options[chosen_label]
    meta = LEAF_CATEGORIES[cat_key]
    sample_path = resolve_leaf_path(meta["train_file"])
    if os.path.exists(sample_path):
        leaf_bgr = cv2.imread(sample_path)
        leaf_title = f"{meta['icon']} {meta['name']} ({meta['train_file']})"
        ground_truth_category = meta["name"]
    else:
        st.sidebar.error(f"Sample image not found: {sample_path}")
else:
    uploaded_leaf = st.sidebar.file_uploader("Upload Leaf Image (PNG, JPG):", type=["png", "jpg", "jpeg"])
    if uploaded_leaf is not None:
        try:
            raw_bytes = uploaded_leaf.getvalue()
            if not raw_bytes or len(raw_bytes) == 0:
                if hasattr(uploaded_leaf, "seek"):
                    uploaded_leaf.seek(0)
                raw_bytes = uploaded_leaf.read()

            if raw_bytes and len(raw_bytes) > 0:
                file_bytes = np.frombuffer(raw_bytes, dtype=np.uint8)
                decoded = None
                if file_bytes is not None and file_bytes.size > 0:
                    try:
                        decoded = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                    except Exception:
                        decoded = None

                # Fallback to PIL in case of unusual encoding (e.g. RGBA, CMYK, EXIF)
                if decoded is None or (hasattr(decoded, "size") and decoded.size == 0):
                    try:
                        import io
                        from PIL import Image, ImageOps
                        pil_img = Image.open(io.BytesIO(raw_bytes))
                        pil_img = ImageOps.exif_transpose(pil_img).convert("RGB")
                        decoded = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                    except Exception:
                        pass

                if decoded is not None and decoded.size > 0:
                    leaf_bgr = decoded
                    leaf_title = f"Uploaded Leaf: {uploaded_leaf.name}"
                else:
                    st.sidebar.error("Could not decode the uploaded leaf image. Please check the file format.")
            else:
                st.sidebar.warning("Uploaded leaf file is empty.")
        except Exception as e:
            st.sidebar.error(f"Error loading image: {e}")

if leaf_bgr is None:
    st.info("👈 Please select a sample leaf or upload an image from the sidebar to begin analysis.")
    st.markdown("""
    ### 📌 What This Project Demonstrates:
    1. **Preprocessing & Segmentation:** Converts leaf image to grayscale, applies Otsu thresholding, and isolates foreground.
    2. **Boundary Extraction:** Traces the single continuous external contour of the leaf.
    3. **Freeman Chain Codes:** Generates 8-directional and 4-directional directional vector representations.
    4. **Descriptor Comparison:** Compares chain code descriptors and boundary lengths against the 5 leaf categories.
    5. **Object Matching & Classification:** Identifies the closest leaf category using cosine shape similarity.
    6. **Evaluation Metrics:** Evaluates accuracy, precision, recall, and classification error on an independent test set.
    """)
    st.stop()

# -----------------------------------------------------------------------------
# 2. Preprocessing and Segmentation
# -----------------------------------------------------------------------------
st.subheader("🖼️ 1. Preprocessing & Leaf Segmentation")

gray_leaf = cv2.cvtColor(leaf_bgr, cv2.COLOR_BGR2GRAY) if leaf_bgr.ndim == 3 else leaf_bgr.copy()
binary_mask = segment_leaf(leaf_bgr)
segmented_leaf = cv2.bitwise_and(leaf_bgr, leaf_bgr, mask=binary_mask)

pcol1, pcol2, pcol3, pcol4 = st.columns(4)
with pcol1:
    st.markdown("**1. Original Leaf Image**")
    st.image(cv2.cvtColor(leaf_bgr, cv2.COLOR_BGR2RGB), caption=leaf_title)
with pcol2:
    st.markdown("**2. Grayscale Image**")
    st.image(gray_leaf, channels="GRAY", caption="Single-channel intensity")
with pcol3:
    st.markdown("**3. Binary Threshold Mask**")
    st.image(binary_mask, channels="GRAY", caption="Cleaned binary leaf mask (leaf foreground white, noise & small holes removed)")
with pcol4:
    st.markdown("**4. Segmented Leaf**")
    st.image(cv2.cvtColor(segmented_leaf, cv2.COLOR_BGR2RGB), caption="Foreground isolated from background")

st.markdown("---")

# -----------------------------------------------------------------------------
# 3. Boundary Extraction
# -----------------------------------------------------------------------------
st.subheader("📐 2. Boundary Extraction & Contour Tracing")

pts, contour, perimeter_cv, area_cv = extract_leaf_boundary(binary_mask)
if pts is None or len(pts) < 5:
    st.error("Could not extract a valid leaf boundary contour. Please try a cleaner image with distinct contrast.")
    st.stop()

# Create boundary overlay visualization
boundary_vis = cv2.cvtColor(leaf_bgr, cv2.COLOR_BGR2RGB)
cv2.drawContours(boundary_vis, [contour], -1, (255, 0, 0), 2)  # Red outer contour

bcol_l, bcol_c, bcol_r = st.columns([1, 2, 1])
with bcol_c:
    st.image(boundary_vis, caption="Extracted Leaf Outer Boundary Contour")

st.markdown("---")

# -----------------------------------------------------------------------------
# 4. 4-Direction and 8-Direction Chain Codes
# -----------------------------------------------------------------------------
st.subheader("🔢 3. Freeman 4-Direction & 8-Direction Chain Codes")

chain_code_8, length_8 = generate_8_directional_chain_code(pts)
chain_code_4, length_4 = generate_4_directional_chain_code(pts)
orig_d8, orig_sn8 = compute_shape_number(chain_code_8, 8)
orig_d4, orig_sn4 = compute_shape_number(chain_code_4, 4)


def _copy_to_clipboard(text: str) -> bool:
    """Attempt copying full text to the Windows clipboard silently."""
    try:
        import subprocess
        subprocess.run(
            ["clip"],
            input=text.encode("utf-8"),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        return True
    except Exception:
        return False


def _render_shape_number_panel(title: str, mod_n: int, diff_code: list, shape_number: list, key_suffix: str):
    """Display differential info, full untruncated Shape Number, and Copy button."""
    sn_str = "".join(str(d) for d in shape_number)
    diff_preview = "".join(str(d) for d in diff_code[:25]) + ("..." if len(diff_code) > 25 else "")
    st.markdown(f"##### 🔷 {title}")
    st.markdown(
        f"- **Difference Formula:** `d[i] = (c[(i+1) % n] - c[i]) mod {mod_n}` *(circular indexing)*\n"
        f"- **Differential Chain Code Preview:** `{diff_preview}` *({len(diff_code):,} differences)*\n"
        f"- **Total Shape Number Digits:** `{len(shape_number):,}` steps *(smallest circular shift)*"
    )
    st.markdown("**Complete Normalized Shape Number (Full Sequence):**")
    st.code(sn_str, language="text", wrap_lines=True, height=140)
    if st.button("📋 Copy Shape Number", key=f"copy_sn_{key_suffix}"):
        if _copy_to_clipboard(sn_str):
            st.success(f"Copied complete {mod_n}-directional Shape Number ({len(shape_number):,} digits) to clipboard!")
        else:
            st.info(
                f"Use the copy icon at the top-right corner of the {mod_n}-directional Shape Number box above "
                f"({len(shape_number):,} digits)."
            )


cc_col1, cc_col2 = st.columns(2)
with cc_col1:
    st.markdown("#### 🧭 8-Directional Freeman Chain Code")
    preview_8 = "".join(str(c) for c in chain_code_8[:25])
    st.markdown(f"""
    - **Total Generated Codes:** `{len(chain_code_8):,}` steps
    - **Calculated Boundary Length:** `{length_8:.2f} px` (orthogonal: `1.0`, diagonal: `√2 ≈ 1.414`)
    - **Allowed Directions:** `0` (E), `1` (NE), `2` (N), `3` (NW), `4` (W), `5` (SW), `6` (S), `7` (SE)
    - **Preview (First 25 codes):** `{preview_8}...`
    """)
    with st.expander("📄 View Full 8-Directional Chain Code Sequence"):
        st.code("".join(str(c) for c in chain_code_8), language="text")

    _render_shape_number_panel(
        "Shape Number (8-Directional)",
        mod_n=8,
        diff_code=orig_d8,
        shape_number=orig_sn8,
        key_suffix="8dir"
    )

with cc_col2:
    st.markdown("#### 📐 4-Directional Freeman Chain Code")
    preview_4 = "".join(str(c) for c in chain_code_4[:25])
    st.markdown(f"""
    - **Total Generated Codes:** `{len(chain_code_4):,}` steps
    - **Calculated Boundary Steps:** `{length_4:,}` orthogonal steps (Manhattan: `1.0`)
    - **Allowed Directions:** `0` (East), `1` (North), `2` (West), `3` (South)
    - **Preview (First 25 codes):** `{preview_4}...`
    """)
    with st.expander("📄 View Full 4-Directional Chain Code Sequence"):
        st.code("".join(str(c) for c in chain_code_4), language="text")

    _render_shape_number_panel(
        "Shape Number (4-Directional)",
        mod_n=4,
        diff_code=orig_d4,
        shape_number=orig_sn4,
        key_suffix="4dir"
    )

st.markdown("---")

# -----------------------------------------------------------------------------
# 4B. Rotation Invariance & Shape Number
# -----------------------------------------------------------------------------
st.subheader("🔄 4. Rotation Invariance & Shape Number")
st.caption(
    "Demonstrates rotation non-invariance of basic Freeman chain codes, rotation & starting-point "
    "invariance via normalized Shape Numbers, and translation invariance."
)


def _fmt_seq_preview(seq: list, limit: int = 24) -> str:
    """Return compact preview string showing step count and leading codes."""
    if not seq:
        return "Empty"
    s = "".join(str(x) for x in seq[:limit])
    suffix = "..." if len(seq) > limit else ""
    return f"{s}{suffix} ({len(seq):,})"


# --- Part A: Leaf Rotation Controls & Visualization ---
st.markdown("#### 🔁 Rotation Non-Invariance & Normalized Shape Number")
rot_c1, rot_c2 = st.columns([2, 1])
with rot_c1:
    rot_preset = st.radio(
        "Select Rotation Angle (Degrees):",
        [0, 45, 90, 180, 270],
        index=2,
        horizontal=True,
        key="rot_preset_angle"
    )
with rot_c2:
    use_custom_rot = st.checkbox("Use Custom Angle Slider", value=False, key="use_custom_rot")
    if use_custom_rot:
        rot_angle = st.slider("Custom Angle (Degrees):", min_value=0, max_value=360, value=int(rot_preset), step=15, key="rot_custom_slider")
    else:
        rot_angle = rot_preset

# Apply rotation around center without cropping and run the exact same pipeline
rot_bgr = rotate_leaf_image(leaf_bgr, rot_angle)
rot_mask = segment_leaf(rot_bgr)
rot_pts, rot_contour, _, _ = extract_leaf_boundary(rot_mask)

if rot_pts is None or len(rot_pts) < 5:
    st.error("Could not extract boundary from rotated leaf image.")
else:
    rot_c8, rot_len8 = generate_8_directional_chain_code(rot_pts)
    rot_c4, rot_len4 = generate_4_directional_chain_code(rot_pts)

    # Calculate differential chain codes and normalized Shape Numbers for rotated leaf
    rot_d8, rot_sn8 = compute_shape_number(rot_c8, 8)
    rot_d4, rot_sn4 = compute_shape_number(rot_c4, 4)

    # Draw boundaries on original & rotated images
    rot_boundary_vis = cv2.cvtColor(rot_bgr, cv2.COLOR_BGR2RGB)
    cv2.drawContours(rot_boundary_vis, [rot_contour], -1, (255, 0, 0), 2)

    rv1, rv2, rv3, rv4 = st.columns(4)
    with rv1:
        st.markdown("**Original Leaf (0°)**")
        st.image(cv2.cvtColor(leaf_bgr, cv2.COLOR_BGR2RGB), caption="Reference orientation: 0°")
    with rv2:
        st.markdown(f"**Rotated Leaf ({rot_angle}°)**")
        st.image(cv2.cvtColor(rot_bgr, cv2.COLOR_BGR2RGB), caption=f"Rotated clockwise by {rot_angle}° (uncropped)")
    with rv3:
        st.markdown("**Original Boundary (0°)**")
        st.image(boundary_vis, caption="Outer contour at 0°")
    with rv4:
        st.markdown(f"**Rotated Boundary ({rot_angle}°)**")
        st.image(rot_boundary_vis, caption=f"Extracted outer contour at {rot_angle}°")

    st.info(
        "**Why Basic Chain Codes Fail Under Rotation:** "
        "Basic Freeman chain codes are not rotation invariant because rotating an object changes the absolute "
        "directions of its boundary steps."
    )

    # Verification metrics for basic chain codes vs Shape Number
    basic_4_same = (chain_code_4 == rot_c4)
    basic_8_same = (chain_code_8 == rot_c8)
    sn_4_match = (orig_sn4 == rot_sn4)
    sn_8_match = (orig_sn8 == rot_sn8)

    mc1, mc2, mc3, mc4 = st.columns(4)
    mc1.metric(
        "Basic 4-Dir Chain Code",
        "Identical" if basic_4_same else "Changed ❌",
        delta="0° identity" if rot_angle % 360 == 0 else "Directions shifted"
    )
    mc2.metric(
        "Basic 8-Dir Chain Code",
        "Identical" if basic_8_same else "Changed ❌",
        delta="0° identity" if rot_angle % 360 == 0 else "Directions shifted"
    )
    mc3.metric(
        "4-Dir Shape Number",
        "Exact Match ✅" if sn_4_match else "Grid Resampled",
        delta="Invariance verified" if sn_4_match else f"Δsteps={len(rot_sn4) - len(orig_sn4):+d}"
    )
    mc4.metric(
        "8-Dir Shape Number",
        "Exact Match ✅" if sn_8_match else "Grid Resampled",
        delta="Invariance verified" if sn_8_match else f"Δsteps={len(rot_sn8) - len(orig_sn8):+d}"
    )

    if rot_angle not in (0, 90, 180, 270) and not (sn_4_match and sn_8_match):
        st.caption(
            f"Note: At {rot_angle}° (non-90° angle), raster interpolation resamples pixels onto diagonal grid steps, "
            "changing the discrete contour length compared to pixel-aligned 90° multiples (0°, 90°, 180°, 270°) "
            "where normalized Shape Numbers match bit-for-bit."
        )

    # Display Shape Number calculation details (4-Dir and 8-Dir)
    st.markdown("##### 🧮 First-Difference (`d[i] = (c[i+1] - c[i]) mod n`) & Normalized Shape Number")
    sn_col1, sn_col2 = st.columns(2)
    with sn_col1:
        st.markdown("**8-Directional Representation (`n = 8`)**")
        st.markdown(f"""
        - **Original Chain Code:** `{_fmt_seq_preview(chain_code_8)}`
        - **Rotated Chain Code ({rot_angle}°):** `{_fmt_seq_preview(rot_c8)}`
        - **Original Differential Code:** `{_fmt_seq_preview(orig_d8)}`
        - **Rotated Differential Code:** `{_fmt_seq_preview(rot_d8)}`
        - **Original Shape Number:** `{_fmt_seq_preview(orig_sn8)}`
        - **Rotated Shape Number:** `{_fmt_seq_preview(rot_sn8)}`
        - **Shape Number Match:** `{"Yes — Exact Match ✅" if sn_8_match else "Differs (non-90° grid resampling)"}`
        """)

    with sn_col2:
        st.markdown("**4-Directional Representation (`n = 4`)**")
        st.markdown(f"""
        - **Original Chain Code:** `{_fmt_seq_preview(chain_code_4)}`
        - **Rotated Chain Code ({rot_angle}°):** `{_fmt_seq_preview(rot_c4)}`
        - **Original Differential Code:** `{_fmt_seq_preview(orig_d4)}`
        - **Rotated Differential Code:** `{_fmt_seq_preview(rot_d4)}`
        - **Original Shape Number:** `{_fmt_seq_preview(orig_sn4)}`
        - **Rotated Shape Number:** `{_fmt_seq_preview(rot_sn4)}`
        - **Shape Number Match:** `{"Yes — Exact Match ✅" if sn_4_match else "Differs (non-90° grid resampling)"}`
        """)

    st.markdown("---")

    # --- Part B: Translation Invariance Demonstration ---
    st.markdown("#### ↔️ Translation Invariance Demonstration")
    tr_c1, tr_c2 = st.columns(2)
    with tr_c1:
        tx = st.slider("Horizontal Shift Δx (Left ← → Right px):", min_value=-60, max_value=60, value=40, step=10, key="trans_dx")
    with tr_c2:
        ty = st.slider("Vertical Shift Δy (Up ↑ ↓ Down px):", min_value=-60, max_value=60, value=-30, step=10, key="trans_dy")

    orig_t_canvas, trans_canvas, orig_t_mask, trans_mask, c_orig, c_trans = translate_leaf_image_and_mask(
        leaf_bgr, binary_mask, tx, ty, max_pad=70
    )
    _, orig_t_cnt, _, _ = extract_leaf_boundary(orig_t_mask)
    trans_pts, trans_cnt, _, _ = extract_leaf_boundary(trans_mask)

    trans_c8, _ = generate_8_directional_chain_code(trans_pts)
    trans_c4, _ = generate_4_directional_chain_code(trans_pts)
    trans_d8, trans_sn8 = compute_shape_number(trans_c8, 8)
    trans_d4, trans_sn4 = compute_shape_number(trans_c4, 4)

    orig_t_vis = cv2.cvtColor(orig_t_canvas, cv2.COLOR_BGR2RGB)
    trans_vis = cv2.cvtColor(trans_canvas, cv2.COLOR_BGR2RGB)
    if orig_t_cnt is not None:
        cv2.drawContours(orig_t_vis, [orig_t_cnt], -1, (255, 0, 0), 2)
    if trans_cnt is not None:
        cv2.drawContours(trans_vis, [trans_cnt], -1, (255, 0, 0), 2)
    cv2.circle(orig_t_vis, c_orig, 6, (0, 255, 0), -1)
    cv2.circle(trans_vis, c_trans, 6, (0, 255, 0), -1)

    tv1, tv2 = st.columns(2)
    with tv1:
        st.image(orig_t_vis, caption=f"Original Leaf Position | Centroid: ({c_orig[0]}, {c_orig[1]})")
    with tv2:
        st.image(trans_vis, caption=f"Translated Leaf (Δx={tx:+d} px, Δy={ty:+d} px) | Centroid: ({c_trans[0]}, {c_trans[1]})")

    st.info(
        "**Why Chain Codes Are Translation Invariant:** "
        "Chain codes are translation invariant because translation changes the position of the object "
        "but does not change the directions between consecutive boundary pixels."
    )

    tc1, tc2, tc3, tc4 = st.columns(4)
    tc1.metric("Translated 4-Dir Chain Code", "Exact Match ✅" if trans_c4 == chain_code_4 else "Changed")
    tc2.metric("Translated 8-Dir Chain Code", "Exact Match ✅" if trans_c8 == chain_code_8 else "Changed")
    tc3.metric("Translated 4-Dir Shape No.", "Exact Match ✅" if trans_sn4 == orig_sn4 else "Changed")
    tc4.metric("Translated 8-Dir Shape No.", "Exact Match ✅" if trans_sn8 == orig_sn8 else "Changed")

    st.markdown("---")

    # --- Part C: Comparison Table ---
    st.markdown("#### 📋 Comparison: Original vs. Rotated vs. Translated Leaf")
    rot_trans_table = pd.DataFrame([
        {
            "Property": "8-Dir Chain Code",
            "Original Leaf": _fmt_seq_preview(chain_code_8),
            f"Rotated Leaf ({rot_angle}°)": _fmt_seq_preview(rot_c8),
            f"Translated Leaf ({tx:+d}, {ty:+d})": _fmt_seq_preview(trans_c8),
        },
        {
            "Property": "8-Dir Differential Chain Code",
            "Original Leaf": _fmt_seq_preview(orig_d8),
            f"Rotated Leaf ({rot_angle}°)": _fmt_seq_preview(rot_d8),
            f"Translated Leaf ({tx:+d}, {ty:+d})": _fmt_seq_preview(trans_d8),
        },
        {
            "Property": "8-Dir Shape Number",
            "Original Leaf": _fmt_seq_preview(orig_sn8),
            f"Rotated Leaf ({rot_angle}°)": _fmt_seq_preview(rot_sn8),
            f"Translated Leaf ({tx:+d}, {ty:+d})": _fmt_seq_preview(trans_sn8),
        },
        {
            "Property": "4-Dir Chain Code",
            "Original Leaf": _fmt_seq_preview(chain_code_4),
            f"Rotated Leaf ({rot_angle}°)": _fmt_seq_preview(rot_c4),
            f"Translated Leaf ({tx:+d}, {ty:+d})": _fmt_seq_preview(trans_c4),
        },
        {
            "Property": "4-Dir Differential Chain Code",
            "Original Leaf": _fmt_seq_preview(orig_d4),
            f"Rotated Leaf ({rot_angle}°)": _fmt_seq_preview(rot_d4),
            f"Translated Leaf ({tx:+d}, {ty:+d})": _fmt_seq_preview(trans_d4),
        },
        {
            "Property": "4-Dir Shape Number",
            "Original Leaf": _fmt_seq_preview(orig_sn4),
            f"Rotated Leaf ({rot_angle}°)": _fmt_seq_preview(rot_sn4),
            f"Translated Leaf ({tx:+d}, {ty:+d})": _fmt_seq_preview(trans_sn4),
        },
    ])
    st.table(rot_trans_table)

    with st.expander("📄 View Full Sequences (Original, Rotated & Translated — Chain Codes, Differential Codes & Shape Numbers)"):
        st.markdown("**8-Directional Sequences:**")
        st.code(
            f"Original 8-Dir Chain Code     ({len(chain_code_8)}): {''.join(str(x) for x in chain_code_8)}\n"
            f"Rotated 8-Dir Chain Code      ({len(rot_c8)}): {''.join(str(x) for x in rot_c8)}\n"
            f"Translated 8-Dir Chain Code   ({len(trans_c8)}): {''.join(str(x) for x in trans_c8)}\n"
            f"Original 8-Dir Diff Code      ({len(orig_d8)}): {''.join(str(x) for x in orig_d8)}\n"
            f"Rotated 8-Dir Diff Code       ({len(rot_d8)}): {''.join(str(x) for x in rot_d8)}\n"
            f"Original 8-Dir Shape Number   ({len(orig_sn8)}): {''.join(str(x) for x in orig_sn8)}\n"
            f"Rotated 8-Dir Shape Number    ({len(rot_sn8)}): {''.join(str(x) for x in rot_sn8)}\n"
            f"Translated 8-Dir Shape Number ({len(trans_sn8)}): {''.join(str(x) for x in trans_sn8)}",
            language="text"
        )
        st.markdown("**4-Directional Sequences:**")
        st.code(
            f"Original 4-Dir Chain Code     ({len(chain_code_4)}): {''.join(str(x) for x in chain_code_4)}\n"
            f"Rotated 4-Dir Chain Code      ({len(rot_c4)}): {''.join(str(x) for x in rot_c4)}\n"
            f"Translated 4-Dir Chain Code   ({len(trans_c4)}): {''.join(str(x) for x in trans_c4)}\n"
            f"Original 4-Dir Diff Code      ({len(orig_d4)}): {''.join(str(x) for x in orig_d4)}\n"
            f"Rotated 4-Dir Diff Code       ({len(rot_d4)}): {''.join(str(x) for x in rot_d4)}\n"
            f"Original 4-Dir Shape Number   ({len(orig_sn4)}): {''.join(str(x) for x in orig_sn4)}\n"
            f"Rotated 4-Dir Shape Number    ({len(rot_sn4)}): {''.join(str(x) for x in rot_sn4)}\n"
            f"Translated 4-Dir Shape Number ({len(trans_sn4)}): {''.join(str(x) for x in trans_sn4)}",
            language="text"
        )

    # --- Part D: Summary Card ---
    st.success(
        "### 📌 Invariance Summary\n"
        "- **Basic Freeman chain code:** **Translation invariant** — shifting an object leaves relative step directions unchanged.\n"
        "- **Basic Freeman chain code:** **Not rotation invariant** — rotating an object adds a constant shift to absolute step directions.\n"
        "- **Normalized Shape Number:** **Translation invariant** — unaffected by spatial position shifts.\n"
        "- **Normalized Shape Number:** **Rotation invariant** — computed from the circular first-difference differential chain code "
        "`d[i] = (c[i+1] - c[i]) mod n` (which cancels constant rotation direction shifts) and normalized by taking the "
        "lexicographically smallest circular rotation (which eliminates sensitivity to the contour starting pixel)."
    )

st.markdown("---")

# -----------------------------------------------------------------------------
# 5. Descriptor Comparison
# -----------------------------------------------------------------------------
st.subheader("📊 5. Chain Code Descriptor Comparison")
st.caption(
    "Compares L2-normalized rotation-invariant and starting-point-invariant descriptors "
    "(differential first-difference chain-code histogram + resampled turning distribution + "
    "circularity, minimum-area elongation, and solidity) extracted directly from each closed leaf boundary."
)

# Extract query features
query_feats = extract_shape_features(contour, chain_code_8)

comparison_rows = []
for cat_id, ref in REF_DATASET.items():
    sim_score = compute_shape_similarity(query_feats, ref["features"])
    euclidean_dist = float(np.linalg.norm(query_feats - ref["features"]))

    comparison_rows.append({
        "Leaf Category": f"{ref['icon']} {ref['name']}",
        "4-Direction Length": f"{len(ref['chain_code_4']):,} steps",
        "8-Direction Length": f"{len(ref['chain_code_8']):,} steps",
        "Boundary Length": f"{ref['length_8']:.1f} px",
        "Descriptor Similarity": f"{sim_score:.2f}%",
        "Feature Distance": f"{euclidean_dist:.4f}",
        "_raw_score": sim_score,
        "_raw_dist": euclidean_dist,
        "_cat_id": cat_id
    })

# Sort by similarity
comparison_rows.sort(key=lambda x: x["_raw_score"], reverse=True)

# Build compact and readable display table
display_df = pd.DataFrame([
    {
        "Category": r["Leaf Category"],
        "4-Dir Code Length": r["4-Direction Length"],
        "8-Dir Code Length": r["8-Direction Length"],
        "Boundary Length": r["Boundary Length"],
        "Similarity": r["Descriptor Similarity"],
        "Distance": r["Feature Distance"]
    }
    for r in comparison_rows
])

st.table(display_df)

st.markdown("---")

# -----------------------------------------------------------------------------
# 6. Object Matching and Classification
# -----------------------------------------------------------------------------
st.subheader("🎯 6. Object Matching & Classification")

best_match_row = comparison_rows[0]
best_cat_id = best_match_row["_cat_id"]
best_ref_data = REF_DATASET[best_cat_id]

mcol1, mcol2 = st.columns([1, 2])
with mcol1:
    st.markdown("**Best Matching Reference Leaf Image:**")
    st.image(
        cv2.cvtColor(best_ref_data["img"], cv2.COLOR_BGR2RGB),
        caption=f"Reference: {best_ref_data['icon']} {best_ref_data['name']}"
    )

with mcol2:
    st.markdown("#### 🏆 Classification Decision")
    st.success(f"""
    ### {best_ref_data['icon']} {best_ref_data['name']}
    - **Scientific / Variety:** *{LEAF_CATEGORIES[best_cat_id]['scientific']}*
    - **Cosine Shape Similarity:** **`{best_match_row['Descriptor Similarity']}`**
    - **Euclidean Feature Distance:** **`{best_match_row['Feature Distance']}`**
    """)

    st.markdown("##### 🏅 Ranked Category Proximity:")
    ranked_summary = pd.DataFrame([
        {
            "Rank": f"#{rank}",
            "Category": r["Leaf Category"],
            "Similarity": r["Descriptor Similarity"],
            "Distance": r["Feature Distance"]
        }
        for rank, r in enumerate(comparison_rows, 1)
    ])
    st.table(ranked_summary)

st.markdown("---")

# -----------------------------------------------------------------------------
# 7. Evaluation Results
# -----------------------------------------------------------------------------
st.subheader("📈 7. Classification Evaluation & Performance")
st.caption(
    "Evaluates test leaf images against the 5 training reference templates with automated "
    "duplicate detection so identical training images are never tested against themselves."
)


def _check_test_vs_references(test_path: str, test_hash: str, test_img: np.ndarray, ref_dataset: dict):
    """
    Verify whether a candidate test image is identical to or a simple geometric
    transform (flip / 180-deg rotation) of any reference image in ref_dataset.
    Returns (relationship_type, detail_message).
    """
    abs_test = os.path.abspath(test_path)
    for _, ref in ref_dataset.items():
        if abs_test == ref["filepath"] or test_hash == ref["file_hash"]:
            return "identical", f"Exact duplicate of {ref['filename']}"
        ref_img = ref["img"]
        if test_img.shape == ref_img.shape:
            if np.array_equal(test_img, ref_img):
                return "identical", f"Pixel-identical to {ref['filename']}"
            if float(np.mean(np.abs(cv2.flip(test_img, 1).astype(np.float32) - ref_img.astype(np.float32)))) < 1.0:
                return "transformed", f"Horizontally flipped copy of {ref['filename']}"
            if float(np.mean(np.abs(cv2.flip(test_img, 0).astype(np.float32) - ref_img.astype(np.float32)))) < 1.0:
                return "transformed", f"Vertically flipped copy of {ref['filename']}"
            if float(np.mean(np.abs(cv2.rotate(test_img, cv2.ROTATE_180).astype(np.float32) - ref_img.astype(np.float32)))) < 1.0:
                return "transformed", f"180° rotated copy of {ref['filename']}"
    return "independent", "Independent test sample"


@st.cache_data
def evaluate_dataset_performance():
    """
    Evaluates classification performance across the 5 categories using test samples
    checked for duplicates/overlap against reference training templates.
    """
    y_true = []
    y_pred = []
    eval_details = []
    excluded_identical = 0
    transformed_copies = 0

    for cat_id, meta in LEAF_CATEGORIES.items():
        candidate_files = [meta["test_file"]]
        # Also include any additional independent test images placed under assets/leaf_shapes/test/<cat_id>/
        extra_dir = os.path.join(ASSET_LEAF_DIR, "test", cat_id)
        if os.path.isdir(extra_dir):
            for fname in sorted(os.listdir(extra_dir)):
                if fname.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
                    candidate_files.append(os.path.join("test", cat_id, fname))

        for rel_file in candidate_files:
            test_path = resolve_leaf_path(rel_file)
            if not os.path.exists(test_path):
                continue
            t_img = cv2.imread(test_path)
            if t_img is None:
                continue
            t_hash = _compute_file_sha256(test_path)
            rel_type, rel_msg = _check_test_vs_references(test_path, t_hash, t_img, REF_DATASET)

            if rel_type == "identical":
                excluded_identical += 1
                eval_details.append({
                    "Test Sample Image": os.path.basename(rel_file),
                    "Ground-Truth Category": f"{meta['icon']} {meta['name']}",
                    "Predicted Category": "⛔ Excluded",
                    "Similarity Score": "N/A",
                    "Classification Status": "Excluded (Identical Duplicate)",
                    "Dataset Integrity Check": rel_msg
                })
                continue

            if rel_type == "transformed":
                transformed_copies += 1

            t_mask = segment_leaf(t_img)
            t_pts, t_cnt, _, _ = extract_leaf_boundary(t_mask)
            if t_pts is not None and len(t_pts) > 5:
                t_c8, _ = generate_8_directional_chain_code(t_pts)
                t_feat = extract_shape_features(t_cnt, t_c8)

                cand_sims = {
                    train_id: compute_shape_similarity(t_feat, train_ref["features"])
                    for train_id, train_ref in REF_DATASET.items()
                }
                pred_id = max(cand_sims, key=cand_sims.get)
                pred_sim = cand_sims[pred_id]

                is_correct = (pred_id == cat_id)
                y_true.append(cat_id)
                y_pred.append(pred_id)

                eval_details.append({
                    "Test Sample Image": os.path.basename(rel_file),
                    "Ground-Truth Category": f"{meta['icon']} {meta['name']}",
                    "Predicted Category": f"{REF_DATASET[pred_id]['icon']} {REF_DATASET[pred_id]['name']}",
                    "Similarity Score": f"{pred_sim:.2f}%",
                    "Classification Status": "✅ Correct" if is_correct else "❌ Incorrect",
                    "Dataset Integrity Check": f"⚠️ {rel_msg}" if rel_type == "transformed" else f"✅ {rel_msg}"
                })

    total_evaluated = len(y_true)
    correct_count = sum(1 for yt, yp in zip(y_true, y_pred) if yt == yp)
    incorrect_count = total_evaluated - correct_count

    if total_evaluated > 0:
        accuracy = (correct_count / total_evaluated) * 100.0
        class_error = 100.0 - accuracy
        eval_categories = [c for c in LEAF_CATEGORIES.keys() if c in y_true]
        precisions, recalls = [], []
        for c in eval_categories:
            tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == c and yp == c)
            fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt != c and yp == c)
            fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == c and yp != c)
            prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            precisions.append(prec)
            recalls.append(rec)
        macro_precision = float(np.mean(precisions)) * 100.0 if precisions else 0.0
        macro_recall = float(np.mean(recalls)) * 100.0 if recalls else 0.0
    else:
        accuracy = 0.0
        class_error = 0.0
        macro_precision = 0.0
        macro_recall = 0.0

    summary = {
        "total_evaluated": total_evaluated,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "excluded_identical": excluded_identical,
        "transformed_copies": transformed_copies
    }
    return accuracy, class_error, macro_precision, macro_recall, summary, eval_details


eval_acc, eval_err, eval_prec, eval_rec, eval_summary, eval_rows = evaluate_dataset_performance()

# Display the 4 required classification metrics
met_col1, met_col2, met_col3, met_col4 = st.columns(4)
met_col1.metric("Classification Accuracy", f"{eval_acc:.1f}%" if eval_summary["total_evaluated"] > 0 else "N/A")
met_col2.metric("Classification Error", f"{eval_err:.1f}%" if eval_summary["total_evaluated"] > 0 else "N/A")
met_col3.metric("Macro Precision", f"{eval_prec:.1f}%" if eval_summary["total_evaluated"] > 0 else "N/A")
met_col4.metric("Macro Recall", f"{eval_rec:.1f}%" if eval_summary["total_evaluated"] > 0 else "N/A")

# Display sample count, correct/incorrect counts, and dataset audit metrics
aud_col1, aud_col2, aud_col3, aud_col4 = st.columns(4)
aud_col1.metric("Test Samples Used", f"{eval_summary['total_evaluated']}")
aud_col2.metric("Correct Predictions", f"{eval_summary['correct_count']}")
aud_col3.metric("Incorrect Predictions", f"{eval_summary['incorrect_count']}")
aud_col4.metric(
    "Duplicate Check",
    f"{eval_summary['excluded_identical']} exact / {eval_summary['transformed_copies']} flipped"
)

if eval_summary["total_evaluated"] == 0:
    st.info("No valid non-identical test samples were found for evaluation.")

st.table(pd.DataFrame(eval_rows))
