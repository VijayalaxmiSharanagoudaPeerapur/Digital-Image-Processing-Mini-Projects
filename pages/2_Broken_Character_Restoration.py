"""
PROJECT 2: RESTORATION OF BROKEN CHARACTERS
Demonstrates morphological closing to bridge gaps and discontinuities in scanned documents.
"""

import importlib
import os
import cv2
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd

import utils.image_processing as _ip_mod
if not hasattr(_ip_mod, "apply_morphological_dilation") or not hasattr(_ip_mod, "apply_morphological_erosion"):
    _ip_mod = importlib.reload(_ip_mod)

from utils.image_processing import (
    apply_morphological_dilation,
    apply_morphological_erosion,
    apply_morphological_closing
)
from utils.metrics import count_foreground_pixels, count_connected_components

st.set_page_config(page_title="Project 2: Broken Characters", page_icon="📝", layout="wide")

# Safe path resolution
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(BASE_DIR, "assets", "broken_characters")
FALLBACK_DIR = os.path.join(BASE_DIR, "sample_images", "documents")

# Navigation header
col_nav, col_title = st.columns([1, 5])
with col_nav:
    st.page_link("Home.py", label="Back to Home", icon="🏠")
with col_title:
    st.title("Project 2: Restoration of Broken Characters")
    st.caption("Restore micro-fractures and stroke breaks in scanned text using morphological closing.")

st.markdown("---")

# Sidebar Navigation & Controls
st.sidebar.title("📌 Navigation")
st.sidebar.page_link("Home.py", label="Home", icon="🏠")
st.sidebar.page_link("pages/1_Noise_Removal.py", label="1. Noise Removal", icon="🔬")
st.sidebar.page_link("pages/2_Broken_Character_Restoration.py", label="2. Broken Characters", icon="📝")
st.sidebar.page_link("pages/3_Document_Segmentation.py", label="3. Document Segmentation", icon="💡")
st.sidebar.page_link("pages/4_Leaf_Chain_Code.py", label="4. Leaf Chain Codes", icon="🍃")
st.sidebar.markdown("---")
st.sidebar.header("⚙️ Document & Morphology Controls")

# Input Image Selection
input_mode = st.sidebar.radio("Select Image Source:", ["Use Sample Document", "Upload Your Own Image"])
sample_files = {
    "1. Scanned printed book page with clear text": "printed_book_page.png",
    "2. Handwritten notes on paper": "handwritten_notes.png",
    "3. Faded or old printed document": "faded_document.png",
    "4. Photocopied document with poor text quality": "photocopied_document.png"
}

image_bgr = None
doc_label = ""

if input_mode == "Use Sample Document":
    selected_sample_label = st.sidebar.selectbox("Select Document Image:", list(sample_files.keys()))
    fname = sample_files[selected_sample_label]
    sample_path = os.path.join(ASSET_DIR, fname)
    if not os.path.exists(sample_path):
        sample_path = os.path.join(FALLBACK_DIR, fname)
    if os.path.exists(sample_path):
        image_bgr = cv2.imread(sample_path)
        doc_label = selected_sample_label
    else:
        st.sidebar.error(f"Sample file not found at: {sample_path}")
else:
    uploaded_file = st.sidebar.file_uploader("Upload Scanned Document (PNG, JPG, BMP):", type=["png", "jpg", "jpeg", "bmp"])
    if uploaded_file is not None:
        try:
            raw_bytes = uploaded_file.getvalue()
            # Fallback if getvalue is empty or stream was previously read
            if not raw_bytes or len(raw_bytes) == 0:
                if hasattr(uploaded_file, "seek"):
                    uploaded_file.seek(0)
                raw_bytes = uploaded_file.read()

            if raw_bytes and len(raw_bytes) > 0:
                file_bytes = np.frombuffer(raw_bytes, dtype=np.uint8)
                decoded = None
                if file_bytes is not None and file_bytes.size > 0:
                    try:
                        decoded = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                    except Exception:
                        decoded = None

                # Fallback to PIL in case of unusual encoding (e.g. CMYK, EXIF)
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
                    image_bgr = decoded
                    doc_label = uploaded_file.name
                else:
                    st.sidebar.error("Could not decode the uploaded document. Please check the file format.")
            else:
                st.sidebar.warning("Uploaded document file is empty.")
        except Exception as e:
            st.sidebar.error(f"Error loading uploaded document: {e}")

# If no image is available yet, display helpful container
if image_bgr is None:
    st.info("👈 Please select a sample document or upload a scanned document from the sidebar to begin.")
    st.markdown("""
    ### 📌 What This Project Demonstrates:
    1. **Automatic Binarization:** Converts document into a foreground binary mask using Otsu's thresholding.
    2. **Morphological Closing ($A \\bullet B = (A \\oplus B) \\ominus B$):** Bridges micro-fractures and gaps in characters.
    3. **Structuring Elements:** Tests **Square** and **Cross** shapes across $3\\times3$ and $5\\times5$ kernels.
    4. **Connected Component Analysis:** Measures character restoration by tracking reduction in fragmented components.
    5. **Difference Mask:** Highlights newly bridged pixels in red.
    """)
    st.stop()

# Step 1: Grayscale Conversion
gray_image = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr.copy()

# Step 2: Automatic Binary Thresholding (Otsu's Method)
# Documents have dark text on bright paper; inverted so text is foreground (255) for morphology
# Binarization runs automatically without exposing threshold controls or values in the GUI
otsu_val, binary_foreground = cv2.threshold(gray_image, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

# Display polarity option
view_polarity = st.sidebar.radio("Display View Style:", ["Standard Document (Black text on White)", "Binary Mask (White text on Black)"])

# Step 3: Morphological Closing Configuration
st.sidebar.subheader("📐 Structuring Element (SE)")
se_shape = st.sidebar.radio("Structuring Element Shape:", ["Square", "Cross"])
kernel_size = st.sidebar.radio("Kernel Size:", [3, 5], format_func=lambda x: f"{x} x {x}")

# Pre-compute morphological closing for the 3 core required configurations
res_sq3 = apply_morphological_closing(binary_foreground, shape_name="Square", kernel_size=3)
res_sq5 = apply_morphological_closing(binary_foreground, shape_name="Square", kernel_size=5)
res_cr3 = apply_morphological_closing(binary_foreground, shape_name="Cross", kernel_size=3)

# Apply Dilation -> Erosion -> Closing for the user's interactive selection
# Closing = Erosion(Dilation(Binary Image, SE), SE) using the identical structuring element
dilated_binary = apply_morphological_dilation(binary_foreground, shape_name=se_shape, kernel_size=kernel_size)
eroded_binary = apply_morphological_erosion(dilated_binary, shape_name=se_shape, kernel_size=kernel_size)
restored_binary = eroded_binary.copy()

# Compute Quantitative Metrics for active selection and intermediate stages
fg_pixels_before = count_foreground_pixels(binary_foreground)
fg_pixels_dilated = count_foreground_pixels(dilated_binary)
fg_pixels_eroded = count_foreground_pixels(eroded_binary)
fg_pixels_after = count_foreground_pixels(restored_binary)

cc_before = count_connected_components(binary_foreground)
cc_dilated = count_connected_components(dilated_binary)
cc_eroded = count_connected_components(eroded_binary)
cc_after = count_connected_components(restored_binary)
cc_diff = cc_before - cc_after

# Adjust visualization according to user preference
if view_polarity == "Standard Document (Black text on White)":
    disp_bin_before = cv2.bitwise_not(binary_foreground)
    disp_dilated = cv2.bitwise_not(dilated_binary)
    disp_eroded = cv2.bitwise_not(eroded_binary)
    disp_bin_after = cv2.bitwise_not(restored_binary)
    disp_sq3 = cv2.bitwise_not(res_sq3)
    disp_sq5 = cv2.bitwise_not(res_sq5)
    disp_cr3 = cv2.bitwise_not(res_cr3)
else:
    disp_bin_before = binary_foreground
    disp_dilated = dilated_binary
    disp_eroded = eroded_binary
    disp_bin_after = restored_binary
    disp_sq3 = res_sq3
    disp_sq5 = res_sq5
    disp_cr3 = res_cr3

# -------------------------------------------------------------------------
# 1. Document Input & Binary Representation
# -------------------------------------------------------------------------
st.subheader("🖼️ Document Input & Binary Representation")
in_col1, in_col2, in_col3 = st.columns(3)
with in_col1:
    st.markdown("**1. Original Document**")
    st.image(image_bgr, channels="BGR", caption=doc_label)

with in_col2:
    st.markdown("**2. Grayscale Converted**")
    st.image(gray_image, channels="GRAY", caption="Single-Channel Luminance")

with in_col3:
    st.markdown("**3. Automatic Binary Form**")
    st.image(disp_bin_before, channels="GRAY", caption=f"Before Closing ({cc_before} objects, 8-conn)")

st.markdown("---")

# -------------------------------------------------------------------------
# 1B. Morphological Closing Processing Stages (Binary -> Dilation -> Erosion -> Closing)
# -------------------------------------------------------------------------
st.subheader(f"🔬 Morphological Processing Stages — {se_shape} ({kernel_size}×{kernel_size})")
st.caption(
    f"Selected Structuring Element: **{se_shape} ({kernel_size}×{kernel_size})** | "
    f"Closing = Erosion(Dilation(Original Binary Image, {se_shape} {kernel_size}×{kernel_size}), {se_shape} {kernel_size}×{kernel_size})"
)

st_col1, st_col2, st_col3, st_col4 = st.columns(4)

with st_col1:
    with st.container(border=True):
        st.markdown("**1. Original Binary Image**")
        st.image(disp_bin_before, channels="GRAY", caption=f"Input Binary Mask ({fg_pixels_before:,} FG px | {cc_before} objects)")
        st.caption("Input binary document containing broken character strokes prior to morphology.")

with st_col2:
    with st.container(border=True):
        st.markdown(f"**2. Dilation Step ({se_shape} {kernel_size}×{kernel_size})**")
        st.image(disp_dilated, channels="GRAY", caption=f"Dilated Image ({fg_pixels_dilated:,} FG px | {cc_dilated} objects)")
        st.caption("Dilation expands foreground pixels and helps connect broken character strokes.")

with st_col3:
    with st.container(border=True):
        st.markdown(f"**3. Erosion Step ({se_shape} {kernel_size}×{kernel_size})**")
        st.image(disp_eroded, channels="GRAY", caption=f"Eroded(Dilated) ({fg_pixels_eroded:,} FG px | {cc_eroded} objects)")
        st.caption("Erosion reduces the expanded foreground and helps restore character thickness.")

with st_col4:
    with st.container(border=True):
        st.markdown(f"**4. Closing Operation ({se_shape} {kernel_size}×{kernel_size})**")
        st.image(disp_bin_after, channels="GRAY", caption=f"Closing Result ({fg_pixels_after:,} FG px | {cc_after} objects)")
        st.caption(f"Final Closing = Erosion(Dilation) using {se_shape} ({kernel_size}×{kernel_size}) structuring element.")

st.markdown("---")

# -------------------------------------------------------------------------
# 2. Side-by-Side Restored Results (3 Configurations)
# -------------------------------------------------------------------------
st.subheader("✨ Restored Results Side-by-Side (3 Configurations)")
cc_sq3 = count_connected_components(res_sq3)
fg_sq3 = count_foreground_pixels(res_sq3)

cc_sq5 = count_connected_components(res_sq5)
fg_sq5 = count_foreground_pixels(res_sq5)

cc_cr3 = count_connected_components(res_cr3)
fg_cr3 = count_foreground_pixels(res_cr3)

rcol1, rcol2, rcol3 = st.columns(3)
with rcol1:
    st.markdown("**1. Square 3×3**")
    st.image(disp_sq3, channels="GRAY", caption=f"Objects: {cc_before} → {cc_sq3} (-{cc_before - cc_sq3}) | FG: +{fg_sq3 - fg_pixels_before:,} px")

with rcol2:
    st.markdown("**2. Square 5×5**")
    st.image(disp_sq5, channels="GRAY", caption=f"Objects: {cc_before} → {cc_sq5} (-{cc_before - cc_sq5}) | FG: +{fg_sq5 - fg_pixels_before:,} px")

with rcol3:
    st.markdown("**3. Cross 3×3**")
    st.image(disp_cr3, channels="GRAY", caption=f"Objects: {cc_before} → {cc_cr3} (-{cc_before - cc_cr3}) | FG: +{fg_cr3 - fg_pixels_before:,} px")

st.markdown("---")

# -------------------------------------------------------------------------
# 3. Interactive Detail & Difference Map
# -------------------------------------------------------------------------
st.subheader(f"🔍 Interactive Inspection: {se_shape} ({kernel_size}×{kernel_size})")

comp_col1, comp_col2, comp_col3 = st.columns(3)
with comp_col1:
    st.markdown("**Binary (Before Closing)**")
    st.image(disp_bin_before, channels="GRAY")

with comp_col2:
    st.markdown(f"**Restored ({se_shape} {kernel_size}×{kernel_size})**")
    st.image(disp_bin_after, channels="GRAY")

with comp_col3:
    st.markdown("**Bridged Pixels Added (Difference Mask)**")
    diff_mask = cv2.subtract(restored_binary, binary_foreground)
    diff_rgb = np.full((*gray_image.shape, 3), 245, dtype=np.uint8)
    diff_rgb[diff_mask > 0] = [230, 20, 20] # Red bridge pixels
    st.image(diff_rgb, caption="Red pixels show newly bridged fractures")

mcol1, mcol2, mcol3, mcol4 = st.columns(4)
mcol1.metric("Foreground Pixels (Before)", f"{fg_pixels_before:,}")
mcol2.metric("Foreground Pixels (After)", f"{fg_pixels_after:,}", delta=f"+{fg_pixels_after - fg_pixels_before} bridged")
mcol3.metric("Connected Components (Before)", f"{cc_before:,}")
mcol4.metric("Connected Components (After)", f"{cc_after:,}", delta=f"-{cc_diff} merged", delta_color="normal")

st.markdown(f"""
> **Observation:** Morphological closing with the selected **{se_shape} ({kernel_size}×{kernel_size})** structuring element bridged character fractures, reducing connected components from **{cc_before}** down to **{cc_after}** (a reduction of **{cc_diff}** fragmented pieces) using 8-connectivity.
""")

# -------------------------------------------------------------------------
# Comparison of Morphological Closing Results
# -------------------------------------------------------------------------
st.markdown("---")
st.subheader("📊 Comparison of Morphological Closing Results")

# Benchmark configurations: Square 3x3, Square 5x5, Cross 3x3
benchmark_configs = [
    ("Square", 3, "Square 3×3"),
    ("Square", 5, "Square 5×5"),
    ("Cross", 3, "Cross 3×3"),
    ("Cross", 5, "Cross 5×5")
]

comparison_rows = []
for shape_name, k_size, label in benchmark_configs:
    # Apply closing using the exact same binary foreground reference
    closed_img = apply_morphological_closing(binary_foreground, shape_name=shape_name, kernel_size=k_size)
    
    # Calculate connected components (8-connectivity, excluding background)
    cc_after_cfg = count_connected_components(closed_img)
    cc_change = cc_before - cc_after_cfg
    connectivity_gain_pct = (cc_change / cc_before * 100.0) if cc_before > 0 else 0.0
    
    # Calculate foreground pixels
    fg_after_cfg = count_foreground_pixels(closed_img)
    fg_change = fg_after_cfg - fg_pixels_before
    
    comparison_rows.append({
        "Structuring Element Configuration": label,
        "Objects (Before)": cc_before,
        "Objects (After)": cc_after_cfg,
        "FG Pixels (Before)": fg_pixels_before,
        "FG Pixels (After)": fg_after_cfg,
        "Connectivity Comparison (8-Connected)": f"8-Connected: -{cc_change} merged ({connectivity_gain_pct:.1f}% gain)"
    })

df_comparison = pd.DataFrame(comparison_rows)

# Compact Comparison Table
st.dataframe(df_comparison, use_container_width=True, hide_index=True)

# Image Source Attribution Section
st.caption("📷 **Image Source Attribution:** Real document samples sourced from Wikimedia Commons and public-domain document collections (Project Gutenberg & National Archives).")
