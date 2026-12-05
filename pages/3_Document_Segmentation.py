"""
PROJECT 3: DOCUMENT SEGMENTATION UNDER UNEVEN LIGHTING
Demonstrates Global Thresholding vs. Adaptive Mean & Adaptive Gaussian Thresholding,
and Limitations Analysis.
"""

import os
import cv2
import numpy as np
import streamlit as st

from utils.image_processing import (
    apply_global_threshold,
    apply_adaptive_mean_threshold,
    apply_adaptive_gaussian_threshold
)

st.set_page_config(page_title="Project 3: Document Segmentation", page_icon="💡", layout="wide")

# Safe path resolution
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(BASE_DIR, "assets", "document_segmentation")
FALLBACK_DIR = os.path.join(BASE_DIR, "sample_images", "uneven_lighting")

# Navigation header
col_nav, col_title = st.columns([1, 5])
with col_nav:
    st.page_link("Home.py", label="Back to Home", icon="🏠")
with col_title:
    st.title("Project 3: Document Segmentation Under Uneven Lighting")
    st.caption("Segment text from document images under non-uniform illumination and heavy shadows.")

st.markdown("---")

# Sidebar Navigation & Controls
st.sidebar.title("📌 Navigation")
st.sidebar.page_link("Home.py", label="Home", icon="🏠")
st.sidebar.page_link("pages/1_Noise_Removal.py", label="1. Noise Removal", icon="🔬")
st.sidebar.page_link("pages/2_Broken_Character_Restoration.py", label="2. Broken Characters", icon="📝")
st.sidebar.page_link("pages/3_Document_Segmentation.py", label="3. Document Segmentation", icon="💡")
st.sidebar.page_link("pages/4_Leaf_Chain_Code.py", label="4. Leaf Chain Codes", icon="🍃")
st.sidebar.markdown("---")
st.sidebar.header("⚙️ Segmentation Controls")

# Input Image Selection
input_mode = st.sidebar.radio("Select Image Source:", ["Use Sample Document", "Upload My Own Document"])
sample_files = {
    "1. Scanned Page under Heavy Diagonal Shadow (Gonzalez & Woods Benchmark)": "1_page_diagonal_shadow.png",
    "2. Printed Document Photographed with Mobile Phone (Hard Drop Shadow)": "2_mobile_shadow_document.png",
    "3. Notebook Page with Corner Vignette & Flash Falloff": "3_corner_vignette_notebook.png",
    "4. Faded Document Page with Localized Glare": "4_faded_uneven_document.png",
    "5. Bound Book Spine Crease Shadow (Dark Center Gutter)": "5_creased_book_spine_shadow.png"
}

image_bgr = None
doc_label = ""

if input_mode == "Use Sample Document":
    selected_sample_label = st.sidebar.selectbox("Choose a Sample Document:", list(sample_files.keys()))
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
    uploaded_file = st.sidebar.file_uploader("Upload Document (PNG, JPG, BMP):", type=["png", "jpg", "jpeg", "bmp"])
    if uploaded_file is not None:
        try:
            raw_bytes = uploaded_file.getvalue()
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

                # Robust fallback to PIL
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
    st.info("👈 Please select a sample document or upload a document from the sidebar to begin.")
    st.markdown("""
    ### 📌 What This Project Demonstrates:
    1. **Non-Uniform Illumination Problem:** Demonstrates how shadows and illumination gradients cause global thresholding to fail.
    2. **Thresholding Techniques:** Evaluates **Global**, **Adaptive Mean**, and **Adaptive Gaussian** thresholding.
    3. **Final Segmented Output:** Interactive comparison and prominent display of optimal thresholded document.
    4. **Limitations Analysis:** Outlines real-world constraints regarding hard shadows, image noise, and overlapping text.
    """)
    st.stop()

# Convert to grayscale
gray_image = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr.copy()

# Sidebar Parameter Sliders
st.sidebar.subheader("🎚️ Global Thresholding")
global_thresh = st.sidebar.slider("Global Threshold Value (T):", min_value=0, max_value=255, value=127)

st.sidebar.subheader("🎛️ Adaptive Thresholding")
block_size = st.sidebar.slider("Adaptive Neighborhood Block Size (Odd integer):", min_value=3, max_value=51, value=21, step=2)
if block_size % 2 == 0:
    block_size += 1

constant_c = st.sidebar.slider("Constant C (Fine-tuning offset):", min_value=-20, max_value=30, value=7, step=1)

# Polarity selection
invert_output = st.sidebar.checkbox("Invert Output (White text on black background)", value=False)

# Compute the 3 Thresholding Outputs directly from grayscale document
global_out = apply_global_threshold(gray_image, thresh_val=global_thresh, invert=invert_output)
adapt_mean_out = apply_adaptive_mean_threshold(gray_image, block_size=block_size, C=constant_c, invert=invert_output)
adapt_gauss_out = apply_adaptive_gaussian_threshold(gray_image, block_size=block_size, C=constant_c, invert=invert_output)

# -------------------------------------------------------------------------
# Section 1: Document Input
# -------------------------------------------------------------------------
st.subheader("🖼️ Document Input")
top_col1, top_col2 = st.columns(2)
with top_col1:
    st.markdown("**1. Original Document Image**")
    st.image(image_bgr, channels="BGR", caption=f"Input: {doc_label}")

with top_col2:
    st.markdown("**2. Grayscale Intensity Image**")
    st.image(gray_image, channels="GRAY", caption="Luminance varies across illumination gradients")

st.markdown("---")

# -------------------------------------------------------------------------
# Section 2: Comparative Segmentation Outputs
# -------------------------------------------------------------------------
st.subheader("⚖️ Comparative Segmentation Outputs")

out_col1, out_col2, out_col3 = st.columns(3)

with out_col1:
    st.markdown(f"**Global Thresholding (T = {global_thresh})**")
    st.image(global_out, channels="GRAY", caption="Fails across shadow and gradient regions")

with out_col2:
    st.markdown(f"**Adaptive Mean (k = {block_size}, C = {constant_c})**")
    st.image(adapt_mean_out, channels="GRAY", caption="Calculates local window arithmetic mean")

with out_col3:
    st.markdown(f"**Adaptive Gaussian (k = {block_size}, C = {constant_c})**")
    st.image(adapt_gauss_out, channels="GRAY", caption="Gaussian weighted: cleanest character boundaries")

st.markdown("---")

# -------------------------------------------------------------------------
# Section 3: Final Segmented Output
# -------------------------------------------------------------------------
st.subheader("🏆 Final Segmented Output")
st.caption("A clearer binary text image with reduced effects of uneven illumination.")

fin_col_ctrl, fin_col_stats = st.columns([2, 3])
with fin_col_ctrl:
    final_method_choice = st.radio(
        "Select Method for Final Output:",
        [
            "Adaptive Gaussian Thresholding (Recommended)",
            "Adaptive Mean Thresholding",
            "Global Thresholding"
        ],
        index=0,
        horizontal=False
    )

# Select best binary text image based on user selection
if "Gaussian" in final_method_choice:
    final_binary_img = adapt_gauss_out
    method_badge = "Adaptive Gaussian"
    quality_note = "Gaussian weighted local window – preserves character strokes while suppressing background noise"
elif "Mean" in final_method_choice:
    final_binary_img = adapt_mean_out
    method_badge = "Adaptive Mean"
    quality_note = "Arithmetic local window mean – effective but slightly more sensitive to stroke boundary erosion"
else:
    final_binary_img = global_out
    method_badge = "Global Threshold"
    quality_note = f"Fixed cutoff (T = {global_thresh}) – suffers from shadow washouts and background loss"

total_pixels = final_binary_img.size
text_pixel_count = int(np.sum(final_binary_img == 0)) if not invert_output else int(np.sum(final_binary_img == 255))
text_occupancy_pct = (text_pixel_count / total_pixels) * 100.0

with fin_col_stats:
    st.markdown(f"""
    **Current Configuration:**
    - **Active Method:** `{method_badge}`
    - **Quality Note:** {quality_note}
    - **Polarity:** `{'White text on black background' if invert_output else 'Black text on white background (Standard)'}`
    - **Detected Text Pixels:** `{text_pixel_count:,}` (`{text_occupancy_pct:.2f}%` of document area)
    """)

# Prominently display the final segmented binary text image
st.image(
    final_binary_img,
    channels="GRAY",
    width="stretch",
    caption=f"Final Segmented Document ({method_badge}) – Clearer binary text image with reduced effects of uneven illumination"
)

st.markdown("---")

# -------------------------------------------------------------------------
# Section 4: Limitations of Document Thresholding Techniques
# -------------------------------------------------------------------------
st.subheader("⚠️ Limitations of Document Thresholding Techniques")
st.markdown("""
- **Uneven Lighting & Sharp Drop Shadows:** While adaptive thresholding compensates effectively for smooth illumination gradients, abrupt drop-shadow boundaries (such as hard shadows cast by smartphones or hands) can introduce artificial contour artifacts where the shadow boundary crosses character strokes.
- **Image Noise & Background Grain:** In blank document margins and low-contrast regions, setting an overly small adaptive block size or an insufficient constant $C$ can amplify paper texture, scanner noise, and fiber grain into spurious text speckles.
- **Object & Text Overlap:** Thresholding relies solely on localized intensity differentials without semantic understanding. Overlapping stamps, ink show-through from the reverse page, or dark watermark patterns sharing similar grayscale intensities with text strokes cannot be separated by thresholding alone.
""")
