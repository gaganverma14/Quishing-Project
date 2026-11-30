"""
qr_generator.py

Turns a payload string into a QR code in two forms:

1. payload_to_pixel_matrix(): a 97x97 array of 0/1 module values (1 module = 1 pixel,
   no border, padded with white). This is what the classifiers read.
2. payload_to_scannable_image(): a normal black-and-white PNG image (8 pixels per module,
   4-module white border) that a phone camera or pyzbar can scan.

Both forms use the same QR settings (error correction L, smallest version that fits),
so the picture and the matrix contain exactly the same modules.
"""
import numpy as np
import qrcode
from qrcode.constants import ERROR_CORRECT_L

MAX_CANVAS = 97  # QR version 20 is 97x97 modules, large enough for every payload in this project


def _make(payload, box_size, border):
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_L, box_size=box_size, border=border)
    qr.add_data(payload)
    qr.make(fit=True)
    return qr


def payload_to_pixel_matrix(payload: str, canvas_size: int = MAX_CANVAS) -> np.ndarray:
    """Return a (canvas_size, canvas_size) float32 array: 1.0 = dark module, 0.0 = light, top-left aligned."""
    matrix = np.array(_make(payload, 1, 0).get_matrix(), dtype=np.float32)
    h, w = matrix.shape
    if h > canvas_size or w > canvas_size:
        raise ValueError(f"payload needs a {h}x{w} grid, larger than the {canvas_size}x{canvas_size} canvas")
    canvas = np.zeros((canvas_size, canvas_size), dtype=np.float32)
    canvas[:h, :w] = matrix
    return canvas


def payload_to_scannable_image(payload: str, box_size: int = 8, border: int = 4):
    """Return a PIL RGB image of a normal, scannable QR code for this payload."""
    return _make(payload, box_size, border).make_image(fill_color="black", back_color="white").convert("RGB")


def matrix_to_pil_image(matrix: np.ndarray, scale: int = 4):
    """Show the 97x97 classifier input as a picture (dark module = black)."""
    from PIL import Image
    img = Image.fromarray(((1 - matrix) * 255).astype(np.uint8), mode="L")
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST) if scale > 1 else img


if __name__ == "__main__":
    from pyzbar.pyzbar import decode
    text = "WIFI:T:nopass;S:Free_Airport_WiFi;P:;H:false;;"
    img = payload_to_scannable_image(text)
    assert decode(img)[0].data.decode() == text, "round trip failed"
    print("self-test passed: image decodes back to the same payload; matrix shape", payload_to_pixel_matrix(text).shape)
