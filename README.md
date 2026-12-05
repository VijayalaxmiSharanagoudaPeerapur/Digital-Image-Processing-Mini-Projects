# Digital Image Processing (DIP) – Mini Projects

A clean, beginner-friendly web application for college Digital Image Processing (DIP) laboratory demonstrations, built using **Python**, **Streamlit**, **OpenCV**, **NumPy**, **Matplotlib**, and **scikit-image**.

---

## 📁 Project Structure

```
DIP/
│
├── Home.py                             # Main homepage with 4 project cards & navigation
├── requirements.txt                    # Project dependencies
├── README.md                           # Documentation & College Viva Guide
├── collect_assets.py                   # Script to acquire real application image assets
├── test_navigation.py                  # Streamlit automated navigation test suite
├── test_app_logic.py                   # Automated DIP algorithms test suite
├── test_upload_and_decode.py           # Robust image upload test suite
│
├── pages/
│   ├── 1_Noise_Removal.py              # Project 1: Salt-and-Pepper Noise Removal GUI
│   ├── 2_Broken_Character_Restoration.py # Project 2: Restoration of Broken Characters GUI
│   ├── 3_Document_Segmentation.py      # Project 3: Document Segmentation Under Uneven Lighting GUI
│   └── 4_Leaf_Chain_Code.py            # Project 4: Leaf Shape Representation Using Chain Codes GUI
│
├── utils/
│   ├── __init__.py
│   ├── image_processing.py             # DIP algorithms (filters, morphology, adaptive thresh, chain codes)
│   └── metrics.py                      # Evaluation metrics (MSE, PSNR, SSIM, CC, pixel counts)
│
├── assets/                             # Real Application-Based Images (Local & Offline)
│   ├── noise_removal/                  # Real landscape, flower, building, portrait, texture, Cameraman
│   ├── broken_characters/              # Real scanned book page, notes, form, thin serif, receipt
│   ├── document_segmentation/          # Real diagonal shadow, mobile camera shadow, vignette, faded
│   └── leaf_shapes/                    # 10 real leaf shapes (Mango, Neem, Peepal, Maple, Oval, Bamboo, Oak, Tulsi, Betel, Ginkgo)
│
└── sample_images/                      # Built-in fallback sample images
```

---

## 🖼️ Real Application-Based Image Assets

The application contains pre-packaged, authentic image assets in the `assets/` folder from open-source scientific and public domain sources (OpenCV samples, scikit-image datasets, and botanical archives):

### 1. Project 1: Noise Removal (`assets/noise_removal/`)
1. `1_natural_landscape.jpg`: Real scenic landscape photograph (Van Gogh scenery).
2. `2_flower_butterfly.jpg`: Real photograph of vibrant flower petals and butterfly.
3. `3_building_architecture.jpg`: Real architectural building with sharp geometric edges.
4. `4_portrait_astronaut.jpg`: Real color portrait of Astronaut Eileen Collins.
5. `5_detailed_texture_brick.jpg`: Real brick wall with repetitive spatial texture.
6. `6_cameraman_benchmark.png`: Classic 512x512 Cameraman benchmark image.

### 2. Project 2: Broken Characters (`assets/broken_characters/`)
1. `printed_book_page.png` (`1_scanned_book_page.png`): Real scanned printed book page with clear text (Project Gutenberg Public Domain).
2. `handwritten_notes.png`: Real handwritten manuscript notes on paper with natural cursive stroke discontinuities (Public Domain Document Archive).
3. `faded_document.png`: Real historical archive faded and aged document with stroke ink fading (National Archives Public Domain).
4. `photocopied_document.png`: Real degraded photocopied document with hairline stroke fractures (Open Document Benchmark Collection).

### 3. Project 3: Document Segmentation (`assets/document_segmentation/`)
1. `1_page_diagonal_shadow.png`: Gonzalez & Woods benchmark page with severe diagonal shadow gradient.
2. `2_mobile_shadow_document.png`: Printed document photographed at an angle with mobile phone casting a hard drop shadow.
3. `3_corner_vignette_notebook.png`: Handwritten notebook page under directional flashlight falloff.
4. `4_faded_uneven_document.png`: Historical archive document with localized glare and aged paper shading.
5. `5_creased_book_spine_shadow.png`: Thick book scan showing deep dark spine crease shadow in the gutter.

### 4. Project 4: Leaf Shape Representation (`assets/leaf_shapes/`)
10 distinct botanical leaf categories with clean contours on white backgrounds:
1. `1_mango_leaf.png`: Mango Leaf (*Mangifera indica* - Lanceolate shape)
2. `2_neem_leaf.png`: Neem Leaf (*Azadirachta indica* - Pinnate / serrated leaflet)
3. `3_peepal_leaf.png`: Peepal Leaf (*Ficus religiosa* - Sacred fig, cordate with elongated drip tip)
4. `4_maple_leaf.png`: Maple Leaf (*Acer* - 5-lobed palmate shape)
5. `5_oval_leaf.png`: Oval Leaf (*Malus* - Elliptic / ovate shape)
6. `6_bamboo_leaf.png`: Bamboo Leaf (*Bambusoideae* - Long narrow / linear shape)
7. `7_oak_leaf.png`: Oak Leaf (*Quercus* - Sinuate lobed shape)
8. `8_serrated_leaf.png`: Serrated Leaf (*Ocimum sanctum* / Tulsi - Serrated margin)
9. `9_betel_leaf.png`: Betel Leaf (*Piper betle* - Broad cordate / heart shape)
10. `10_ginkgo_leaf.png`: Ginkgo Leaf (*Ginkgo biloba* - Bilobed fan shape)

---

## 🛠️ Technology Stack

- **Python 3.10+**
- **Streamlit** (Multi-page GUI architecture)
- **OpenCV (`cv2`)** (Image processing, spatial filtering, morphological operations, contours)
- **NumPy** (Array manipulations, matrix operations, statistical computations)
- **Matplotlib** (Intensity histograms, chain code directional distribution plots)
- **scikit-image** (Structural Similarity Index - SSIM calculation)

---

## 🚀 How to Run the Application

### 1. Install Dependencies
Ensure you have Python installed, then open your terminal or command prompt in the project root directory and run:

```bash
pip install -r requirements.txt
```

*(Or using python -m pip)*:
```bash
python -m pip install -r requirements.txt
```

### 2. Generate Sample Images (Pre-generated)
If you ever want to regenerate the built-in sample images offline:
```bash
python generate_samples.py
```

### 3. Launch the Streamlit Web Application
Run the main homepage:
```bash
streamlit run Home.py
```

The web application will open automatically in your browser at `http://localhost:8501`.

---

## 📖 Mini-Projects Overview & Evaluation Guide

### Project 1: Salt-and-Pepper Noise Removal
- **Problem Statement:** Remove impulse noise from images and evaluate image quality quantitatively and visually.
- **Filters Implemented:** Median Filter vs. Mean (Box) Filter.
- **Kernel Sizes:** 3x3, 5x5, 7x7.
- **Metrics Calculated:**
  - **MSE (Mean Squared Error):** Lower is better. Measures cumulative squared pixel deviation.
  - **PSNR (Peak Signal-to-Noise Ratio):** Higher is better ($> 30$ dB indicates good quality).
  - **SSIM (Structural Similarity Index):** Range $[-1, 1]$, closer to $1.0$ indicates preserved structural perception.
- **Viva Key Point:** Median filter is an order-statistic (non-linear) filter. It sorts neighborhood pixels, placing 0 and 255 outliers at the ends and choosing the median, completely eliminating salt-and-pepper noise while preserving sharp boundaries. Mean filter computes the arithmetic average, pulling the noise into clean neighboring pixels and severely blurring edges.

---

### Project 2: Restoration of Broken Characters
- **Problem Statement:** Bridge hairline fractures and discontinuities in scanned documents caused by degraded scanning or low-quality ink.
- **Technique:** Morphological Closing:
  $$A \bullet B = (A \oplus B) \ominus B$$
- **Structuring Elements Supported:** Rectangle (`cv2.MORPH_RECT`), Ellipse (`cv2.MORPH_ELLIPSE`), Cross (`cv2.MORPH_CROSS`).
- **Kernel Sizes:** 3x3, 5x5, 7x7.
- **Metrics Calculated:**
  - Foreground Pixel Count before and after closing.
  - Connected Component Count before and after closing.
- **Viva Key Point:** Dilation bridges narrow fractures whose gap is smaller than the structuring element size. Subsequent erosion thins the strokes back to original nominal thickness. This reduces the number of disconnected fragments (connected components) and restores stroke continuity.

---

### Project 3: Document Segmentation Under Uneven Lighting
- **Problem Statement:** Segment text from scanned documents captured under heavy shadows or non-uniform light sources where a single global threshold fails.
- **Techniques Implemented:**
  1. Global Thresholding
  2. Adaptive Mean Thresholding
  3. Adaptive Gaussian Thresholding
- **Adjustable Parameters:** Global Threshold $T$, Adaptive Neighborhood Block Size, Offset Constant $C$.
- **Export Feature:** Download final segmented document as PNG.
- **Viva Key Point:** Under uneven illumination, background paper in a shadow may be darker than text in a bright area. Global thresholding uses a single static cutoff $T$, causing shadowed paper to turn black and bright text to vanish. Adaptive thresholding computes a local threshold $T(x, y)$ for each pixel based on its local $k \times k$ neighborhood, normalizing background variations across the document.

---

### Project 4: Leaf Shape Representation Using Chain Codes
- **Problem Statement:** Encode leaf boundaries using directional chain codes and perform shape-based classification.
- **Algorithms:**
  - **8-Directional Freeman Chain Code:** Codes $0..7$. Length calculated as:
    $$\text{Length} = N_{\text{orthogonal}} \times 1.0 + N_{\text{diagonal}} \times \sqrt{2}$$
  - **4-Directional Freeman Chain Code:** Codes $0..3$ (East, North, West, South). Diagonal steps decomposed into Manhattan grid movements.
- **Leaf Categories Supported:**
  1. Maple Leaf (*Acer* - 5-lobed palmate)
  2. Oak Leaf (*Quercus* - Sinuate lobed)
  3. Mango Leaf (*Mangifera* - Lanceolate narrow)
  4. Betel Leaf (*Piper betle* - Cordate / heart-shaped)
  5. Ginkgo Leaf (*Ginkgo biloba* - Bilobed fan-shaped)
- **Features Extracted for Matching:**
  - 8-directional normalized frequency histogram
  - Circularity / Compactness: $4\pi \frac{\text{Area}}{\text{Perimeter}^2}$
  - Aspect Ratio: $\frac{\text{Width}}{\text{Height}}$
  - Solidity: $\frac{\text{Contour Area}}{\text{Convex Hull Area}}$
- **Viva Key Point:** Freeman chain coding provides a compact, lossless boundary representation that can be made invariant to translation and scale. Normalized directional histograms combined with compactness allow robust shape matching without complex neural networks.

---

## 👨‍🏫 How to Demonstrate During Evaluation

1. **Start on Homepage:** Show the clean 4-card interface.
2. **Demonstrate Project 1:**
   - Select the Cameraman or Geometric shapes sample.
   - Adjust the noise slider to 15%.
   - Compare Median vs. Mean. Point to the table showing higher PSNR/SSIM for Median Filter.
   - Show the histogram: point out the 0 and 255 noise spikes in the noisy histogram, and how Median Filter eliminates them completely.
3. **Demonstrate Project 2:**
   - Select Sample 1 (Broken Text).
   - Show the 4 stages: Original $\to$ Grayscale $\to$ Binary $\to$ Restored.
   - Switch between **Cross** and **Rectangle** structuring elements.
   - Point to the connected component metric reducing (e.g. from 240 down to 180), proving that fractured strokes have been reunited.
   - Show the red "Difference Mask" highlighting exactly where bridges were added.
4. **Demonstrate Project 3:**
   - Select Sample 1 (Diagonal Shadow).
   - Show how Global Thresholding fails (either shadow turns solid black or text is lost).
   - Show how Adaptive Gaussian cleanly segments the text throughout the shadow without noise.
   - Click the "Download Segmented PNG" button.
5. **Demonstrate Project 4:**
   - Select Maple Leaf or Ginkgo Leaf.
   - Show the extracted boundary and generated 8-dir and 4-dir chain code sequences.
   - Point to the prediction card: shows the matching leaf category and $>90\%$ similarity score.
   - Switch to "Compare Two Leaves Side-by-Side" mode to compare Maple vs. Mango.
