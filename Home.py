"""
Digital Image Processing - Mini Projects
Main Homepage
"""

import os
import streamlit as st

st.set_page_config(
    page_title="DIP Mini Projects",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Header Section
st.title("Digital Image Processing – Mini Projects")
st.markdown("""
Welcome to the **Digital Image Processing (DIP) Mini Projects** demonstration application.
This suite contains **4 independent mini-projects** exploring classical image enhancement, restoration, morphological operations, segmentation, and boundary representation.

Select any project below or use the sidebar navigation to open the corresponding project GUI.
""")

st.markdown("---")

# 4 Project Cards in a 2x2 Clean Layout
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    with st.container(border=True):
        st.subheader("1. Salt-and-Pepper Noise Removal")
        st.markdown("**Description:** Remove impulse noise from images and evaluate image quality using MSE, PSNR, and SSIM metrics.")
        st.caption("🛠️ **Techniques:** Median Filter vs. Mean Filter, Kernel Sizing (3x3, 5x5), Histogram Analysis, Gamma & Sharpening")
        st.page_link("pages/1_Noise_Removal.py", label="🚀 Open Project 1", icon="🔬")

with row1_col2:
    with st.container(border=True):
        st.subheader("2. Restoration of Broken Characters")
        st.markdown("**Description:** Restore small breaks and discontinuities in character strokes of scanned documents using morphological closing.")
        st.caption("🛠️ **Techniques:** Morphological Closing, Structuring Elements (Square, Cross 3x3/5x5), Connected Component Analysis")
        st.page_link("pages/2_Broken_Character_Restoration.py", label="🚀 Open Project 2", icon="📝")

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    with st.container(border=True):
        st.subheader("3. Document Segmentation Under Uneven Lighting")
        st.markdown("**Description:** Segment text from document images captured under non-uniform illumination and dark shadows.")
        st.caption("🛠️ **Techniques:** Global Thresholding vs. Adaptive Mean vs. Adaptive Gaussian Thresholding, PNG Export")
        st.page_link("pages/3_Document_Segmentation.py", label="🚀 Open Project 3", icon="💡")

with row2_col2:
    with st.container(border=True):
        st.subheader("4. Leaf Shape Representation Using Chain Codes")
        st.markdown("**Description:** Represent leaf boundaries using 4-directional and 8-directional Freeman Chain Codes and perform shape classification.")
        st.caption("🛠️ **Techniques:** Freeman Chain Codes, Boundary Length, Direction Distribution, 10-Category Real Leaf Matching")
        st.page_link("pages/4_Leaf_Chain_Code.py", label="🚀 Open Project 4", icon="🍃")

st.markdown("---")

# Quick Reference Sidebar using official Streamlit page links
st.sidebar.title("📌 Navigation")
st.sidebar.page_link("Home.py", label="Home", icon="🏠")
st.sidebar.page_link("pages/1_Noise_Removal.py", label="1. Noise Removal", icon="🔬")
st.sidebar.page_link("pages/2_Broken_Character_Restoration.py", label="2. Broken Characters", icon="📝")
st.sidebar.page_link("pages/3_Document_Segmentation.py", label="3. Document Segmentation", icon="💡")
st.sidebar.page_link("pages/4_Leaf_Chain_Code.py", label="4. Leaf Chain Codes", icon="🍃")

st.sidebar.markdown("---")
st.sidebar.info("""
**🎓 Academic Demonstration Guide:**
Each project page includes built-in sample images, interactive controls, and viva evaluation notes.
""")
