"""
PROJECT 1: SALT-AND-PEPPER NOISE REMOVAL & QUALITY ANALYSIS
Demonstrates Median Filter vs. Mean Filter for impulse noise removal.
Includes Histogram Analysis, MSE/PSNR/SSIM evaluation, and optional Gamma & Sharpening enhancement.
"""

import os
import cv2
import numpy as np
import streamlit as st

from utils.image_processing import (
    add_salt_and_pepper_noise,
    apply_median_filter,
    apply_mean_filter,
    apply_gamma_correction,
    apply_sharpening,
    generate_histogram_comparison_image
)
from utils.metrics import calculate_mse, calculate_psnr, calculate_ssim

st.set_page_config(page_title="Project 1: Noise Removal", page_icon="🔬", layout="wide")

# Safe path resolution
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(BASE_DIR, "assets", "noise_removal")
FALLBACK_DIR = os.path.join(BASE_DIR, "sample_images", "noise_removal")

# Navigation header
col_nav, col_title = st.columns([1, 5])
with col_nav:
    st.page_link("Home.py", label="Back to Home", icon="🏠")
with col_title:
    st.title("Project 1: Salt-and-Pepper Noise Removal")
    st.caption("Compare non-linear Median Filtering vs. linear Mean (Box) Filtering for impulse noise suppression.")

st.markdown("---")

# Sidebar Navigation & Controls
st.sidebar.title("📌 Navigation")
st.sidebar.page_link("Home.py", label="Home", icon="🏠")
st.sidebar.page_link("pages/1_Noise_Removal.py", label="1. Noise Removal", icon="🔬")
st.sidebar.page_link("pages/2_Broken_Character_Restoration.py", label="2. Broken Characters", icon="📝")
st.sidebar.page_link("pages/3_Document_Segmentation.py", label="3. Document Segmentation", icon="💡")
st.sidebar.page_link("pages/4_Leaf_Chain_Code.py", label="4. Leaf Chain Codes", icon="🍃")
st.sidebar.markdown("---")
st.sidebar.header("⚙️ Configuration Controls")

# Input Image Selection
input_mode = st.sidebar.radio("Select Image Source:", ["Use Sample Image", "Upload My Own Image"])
sample_files = {
    "1. Natural Landscape (Scenic Landscape)": "1_natural_landscape.jpg",
    "2. Flower & Butterfly (Natural Petals)": "2_flower_butterfly.jpg",
    "3. Building Architecture (Geometric Edges)": "3_building_architecture.jpg",
    "4. Human Face / Portrait (Astronaut Collins)": "4_portrait_astronaut.jpg",
    "5. Detailed Texture (Brick Wall Pattern)": "5_detailed_texture_brick.jpg",
    "6. Cameraman Benchmark (512x512 DIP Benchmark)": "6_cameraman_benchmark.png"
}

image_bgr = None
image_name = ""

if input_mode == "Use Sample Image":
    selected_sample_label = st.sidebar.selectbox("Choose a Sample Image:", list(sample_files.keys()))
    fname = sample_files[selected_sample_label]
    sample_path = os.path.join(ASSET_DIR, fname)
    if not os.path.exists(sample_path):
        sample_path = os.path.join(FALLBACK_DIR, fname)
    if os.path.exists(sample_path):
        image_bgr = cv2.imread(sample_path)
        image_name = selected_sample_label
    else:
        st.sidebar.error(f"Sample file not found at: {sample_path}")
else:
    uploaded_file = st.sidebar.file_uploader("Upload an Image (JPG, PNG, BMP):", type=["png", "jpg", "jpeg", "bmp"])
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

                # Fallback to PIL in case of unusual encoding (CMYK JPEG, EXIF, etc.)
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
                    image_name = uploaded_file.name
                else:
                    st.sidebar.error("Could not decode the uploaded image. Please ensure it is a valid JPG, PNG, or BMP file.")
            else:
                st.sidebar.warning("Uploaded file is empty. Please upload a valid image file.")
        except Exception as e:
            st.sidebar.error(f"Error reading image: {e}")

# If no image is available yet, display instructional container rather than blank screen
if image_bgr is None:
    st.info("👈 Please select a sample image or upload your own image from the sidebar to begin processing.")
    st.markdown("""
    ### 📌 What This Project Demonstrates:
    1. **Impulse Noise Injection:** Corrupts clean images with Salt (255) and Pepper (0) pixels.
    2. **Spatial Filtering:** Compares statistical **Median Filter** vs. linear **Mean (Box) Filter**.
    3. **Quantitative Metrics:** Measures restoration accuracy via **MSE**, **PSNR**, and **SSIM**.
    4. **Histogram Inspection:** Visualizes how noise spikes at 0 and 255 are neutralized.
    5. **Post-Enhancement:** Optional **Gamma Correction** and **Edge Sharpening**.
    """)
    st.stop()

# Optimize resolution for instant interactive processing if user uploads a huge image
max_dim = max(image_bgr.shape[0], image_bgr.shape[1])
if max_dim > 768:
    scale = 768.0 / max_dim
    image_bgr = cv2.resize(image_bgr, (int(image_bgr.shape[1] * scale), int(image_bgr.shape[0] * scale)), interpolation=cv2.INTER_AREA)

# Convert BGR to RGB for Streamlit display
image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

# Noise & Filter Parameters
st.sidebar.subheader("🎛️ Filter & Noise Parameters")
noise_percent = st.sidebar.slider("Noise Intensity (Salt & Pepper):", min_value=1, max_value=50, value=10, step=1, format="%d%%")
noise_ratio = noise_percent / 100.0

kernel_choice = st.sidebar.radio("Kernel / Window Size:", [3, 5], format_func=lambda x: f"{x} x {x}")

# Optional Color/Grayscale mode
process_grayscale = st.sidebar.checkbox("Convert to Grayscale for Processing", value=False)
if process_grayscale:
    ref_image = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
else:
    ref_image = image_rgb.copy()

# Step 1: Add Noise
noisy_image = add_salt_and_pepper_noise(ref_image, noise_ratio=noise_ratio)

# Step 2: Apply Median Filter
median_filtered = apply_median_filter(noisy_image, kernel_size=kernel_choice)

# Step 3: Apply Mean Filter
mean_filtered = apply_mean_filter(noisy_image, kernel_size=kernel_choice)

# Optional Post-Enhancements (Gamma & Sharpening)
st.sidebar.subheader("✨ Optional Enhancements")
apply_gamma = st.sidebar.checkbox("Enable Gamma Correction", value=False)
gamma_val = 1.0
if apply_gamma:
    gamma_val = st.sidebar.slider("Gamma (γ):", min_value=0.2, max_value=3.0, value=1.0, step=0.1)

apply_sharp = st.sidebar.checkbox("Enable Edge Sharpening", value=False)
sharp_strength = 0.0
if apply_sharp:
    sharp_strength = st.sidebar.slider("Sharpening Strength:", min_value=0.1, max_value=2.0, value=0.8, step=0.1)

# Apply optional enhancements to the median-filtered result
enhanced_result = median_filtered.copy()
if apply_gamma:
    enhanced_result = apply_gamma_correction(enhanced_result, gamma=gamma_val)
if apply_sharp:
    enhanced_result = apply_sharpening(enhanced_result, strength=sharp_strength)

# Step 4: Compute Metrics
mse_noisy = calculate_mse(ref_image, noisy_image)
psnr_noisy = calculate_psnr(ref_image, noisy_image)
ssim_noisy = calculate_ssim(ref_image, noisy_image)

mse_med = calculate_mse(ref_image, median_filtered)
psnr_med = calculate_psnr(ref_image, median_filtered)
ssim_med = calculate_ssim(ref_image, median_filtered)

mse_mean = calculate_mse(ref_image, mean_filtered)
psnr_mean = calculate_psnr(ref_image, mean_filtered)
ssim_mean = calculate_ssim(ref_image, mean_filtered)

# -------------------------------------------------------------------------
# Visual Display Section
# -------------------------------------------------------------------------
st.subheader("🖼️ Visual Comparison")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("**1. Original Reference**")
    st.image(ref_image, channels="GRAY" if process_grayscale else "RGB", caption="Clean Original")

with col2:
    st.markdown(f"**2. Noisy Image ({noise_percent}%)**")
    st.image(noisy_image, channels="GRAY" if process_grayscale else "RGB", caption="Corrupted with Salt & Pepper")

with col3:
    st.markdown(f"**3. Median Filter ({kernel_choice}x{kernel_choice})**")
    st.image(median_filtered, channels="GRAY" if process_grayscale else "RGB", caption="Non-linear Median Filter")

with col4:
    st.markdown(f"**4. Mean Filter ({kernel_choice}x{kernel_choice})**")
    st.image(mean_filtered, channels="GRAY" if process_grayscale else "RGB", caption="Linear Mean / Average Filter")

# Display optional enhancement row if active
if apply_gamma or apply_sharp:
    st.markdown("---")
    st.subheader("✨ Post-Enhanced Median Result")
    e_col1, e_col2 = st.columns([1, 2])
    with e_col1:
        st.image(enhanced_result, channels="GRAY" if process_grayscale else "RGB", caption=f"Enhanced (Gamma: {gamma_val}, Sharp: {sharp_strength})")
    with e_col2:
        mse_enh = calculate_mse(ref_image, enhanced_result)
        psnr_enh = calculate_psnr(ref_image, enhanced_result)
        ssim_enh = calculate_ssim(ref_image, enhanced_result)
        st.markdown(f"""
        **Post-Processing Adjustments:**
        - **Gamma Correction ($s = c \\cdot r^\\gamma$):** `{gamma_val:.1f}` {'(Shadows expanded)' if gamma_val < 1.0 else '(Highlights compressed)' if gamma_val > 1.0 else '(Standard)'}
        - **Unsharp Masking Sharpening:** Strength `{sharp_strength:.1f}`
        - **Enhanced PSNR:** `{psnr_enh:.2f} dB` | **Enhanced SSIM:** `{ssim_enh:.4f}`
        """)

st.markdown("---")

# -------------------------------------------------------------------------
# Histogram Analysis Section
# -------------------------------------------------------------------------
st.subheader("📊 Histogram Analysis")
st.caption("Histograms reveal how pixel values are distributed. Notice the impulse noise spikes at **0** (black) and **255** (white), and how Median filtering eliminates them.")

hist_canvas = generate_histogram_comparison_image(
    ref_image,
    noisy_image,
    median_filtered,
    mean_filtered,
    k_size=kernel_choice,
    noise_pct=noise_percent
)
st.image(hist_canvas, channels="BGR", width="stretch")

st.markdown("---")

# -------------------------------------------------------------------------
# Quantitative Evaluation Metrics Section
# -------------------------------------------------------------------------
st.subheader("📈 Quantitative Image Quality Metrics")

metric_data = {
    "Image Stage": ["Noisy Input", f"Median Filtered ({kernel_choice}x{kernel_choice})", f"Mean Filtered ({kernel_choice}x{kernel_choice})"],
    "MSE (Lower is better)": [f"{mse_noisy:.2f}", f"{mse_med:.2f}", f"{mse_mean:.2f}"],
    "PSNR (dB) (Higher is better)": [f"{psnr_noisy:.2f} dB", f"{psnr_med:.2f} dB", f"{psnr_mean:.2f} dB"],
    "SSIM (-1 to 1) (Closer to 1 is better)": [f"{ssim_noisy:.4f}", f"{ssim_med:.4f}", f"{ssim_mean:.4f}"]
}

st.table(metric_data)

# Highlight Winner
better_filter = "Median Filter" if psnr_med > psnr_mean else "Mean Filter"
diff_psnr = abs(psnr_med - psnr_mean)
st.success(f"🏆 **Performance Winner:** **{better_filter}** outperformed the alternative with a **+{diff_psnr:.2f} dB** higher PSNR and higher SSIM score.")

st.markdown("---")

# -------------------------------------------------------------------------
# Educational Explanation Section
# -------------------------------------------------------------------------
st.subheader("💡 Why Median Filter Performs Better")

exp_col1, exp_col2 = st.columns(2)

with exp_col1:
    with st.container(border=True):
        st.markdown("""
        #### 🟢 Why Median Filter Performs Superiorly

        - **Non-Linear Order-Statistic Filter:** The Median filter sorts the pixels in the selected neighborhood and chooses the middle value.
        - **Impulse Noise Elimination:** Salt noise (255) and pepper noise (0) are extreme values. The median can reject these outliers when they do not dominate the neighborhood.
        - **Edge Preservation:** Median filtering often preserves sharp boundaries better than averaging because it selects an existing neighborhood value rather than calculating an average.

        **Median Filter Explanation:**
        $$\\text{Median} = \\text{Middle value after sorting neighborhood pixel values}$$
        """)

with exp_col2:
    with st.container(border=True):
        st.markdown("""
        #### 🔴 Why Mean Filter Fails on Impulse Noise

        - **Linear Averaging:** The Mean filter calculates the arithmetic average of pixels in the neighborhood.
        - **Noise Smearing:** Extreme salt-and-pepper values affect the average and can spread their influence to neighboring pixels.
        - **Edge Blurring:** Averaging may blur edges and fine details, especially when larger kernels are used.

        **Mean Filter Formula:**
        $$\\text{Mean} = \\frac{\\text{Sum of neighborhood pixel values}}{\\text{Number of pixels}} = \\frac{1}{k^2} \\sum_{i=1}^{k} \\sum_{j=1}^{k} I(i, j)$$
        """)

st.markdown("")

# -------------------------------------------------------------------------
# College Viva Tip Section
# -------------------------------------------------------------------------
with st.container(border=True):
    st.markdown("### 🎓 College Viva Tip")
    st.markdown("""
    - **MSE (Mean Squared Error):** Measures the average squared difference between the clean reference image and the processed image. Lower MSE indicates higher reconstruction accuracy.
      $$\\text{MSE} = \\frac{1}{M \\times N} \\sum_{i=0}^{M-1} \\sum_{j=0}^{N-1} [I_{\\text{clean}}(i, j) - I_{\\text{processed}}(i, j)]^2$$

    - **PSNR (Peak Signal-to-Noise Ratio):** Measures reconstructed image quality in decibels (dB). Higher PSNR generally indicates lower error and superior image fidelity (typically $>30\\text{ dB}$ is considered good quality).
      $$\\text{PSNR} = 10 \\cdot \\log_{10}\\left(\\frac{255^2}{\\text{MSE}}\\right)$$

    - **SSIM (Structural Similarity Index):** Compares structural similarity, luminance, and contrast between images, matching human visual perception (range $-1$ to $1$, where $1.0$ is identical structural fidelity).
    """)
