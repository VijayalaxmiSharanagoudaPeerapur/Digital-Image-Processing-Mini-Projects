"""
Unit test to verify that image decoding from Streamlit's file uploader
is robust, idempotent, handles reruns, and never throws cv2 Assertion failed: !buf.empty().
"""
import io
import os
import sys
import cv2
import numpy as np

def simulate_upload_decode(raw_bytes):
    """Replicates the fixed upload decode logic used across all pages."""
    if raw_bytes and len(raw_bytes) > 0:
        file_bytes = np.frombuffer(raw_bytes, dtype=np.uint8)
        decoded = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        return decoded
    return None

class MockUploadedFile:
    def __init__(self, name: str, data: bytes):
        self.name = name
        self._data = data

    def getvalue(self) -> bytes:
        return self._data

def run_tests():
    print("=" * 60)
    print("TESTING IMAGE UPLOADER DECODE LOGIC")
    print("=" * 60)

    # 1. Test with real sample images from the repository
    sample_img_path = os.path.join("sample_images", "noise_removal", "sample1_cameraman.png")
    assert os.path.exists(sample_img_path), f"File {sample_img_path} not found"
    
    with open(sample_img_path, "rb") as f:
        real_bytes = f.read()
    
    mock_upload = MockUploadedFile("p1_cameraman.png", real_bytes)

    # Test initial decode
    img1 = simulate_upload_decode(mock_upload.getvalue())
    assert img1 is not None, "Failed to decode valid image on first call"
    assert img1.shape[0] > 0 and img1.shape[1] > 0, "Invalid image dimensions"
    print(f"✅ Initial decode succeeded: shape {img1.shape}, dtype {img1.dtype}")

    # Test consecutive decodes (simulating Streamlit reruns on slider adjustments)
    for rerun in range(1, 6):
        img_rerun = simulate_upload_decode(mock_upload.getvalue())
        assert img_rerun is not None, f"Failed decode on rerun #{rerun}"
        assert np.array_equal(img1, img_rerun), f"Rerun #{rerun} image mismatch"
    print("✅ 5 consecutive reruns with getvalue() succeeded without !buf.empty() error")

    # 2. Test empty byte input (should cleanly return None without calling cv2.imdecode with empty buffer)
    empty_result = simulate_upload_decode(b"")
    assert empty_result is None, "Empty bytes should return None safely"
    print("✅ Empty buffer handled safely without OpenCV assertion error")

    # 3. Test corrupted / invalid byte input
    corrupted_result = simulate_upload_decode(b"This is not a real image file")
    assert corrupted_result is None, "Corrupted bytes should return None safely"
    print("✅ Corrupted bytes handled safely without exception")

    # 4. Test all sample images and assets across categories
    tested_count = 0
    for folder in ["sample_images", "assets"]:
        for root, _, files in os.walk(folder):
            for file in files:
                if file.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
                    full_path = os.path.join(root, file)
                    with open(full_path, "rb") as f:
                        data = f.read()
                    decoded = simulate_upload_decode(data)
                    assert decoded is not None, f"Failed to decode {full_path}"
                    tested_count += 1
    print(f"✅ Successfully verified {tested_count} repository images through the new decoder pipeline")

    print("\nALL DECODER TESTS PASSED SUCCESSFULLY! 🎉")

if __name__ == "__main__":
    run_tests()
