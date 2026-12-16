
# QR Code Visual Cryptography 🔐

A Python-based implementation of visual cryptography for QR code images using secret sharing.

This project explores how a QR code can be divided into multiple noise-like shares, so no individual share reveals the original image. The original QR code can be reconstructed by combining the corresponding shares.

## 📌 Project Overview

Visual cryptography is a secret-sharing technique in which a secret image is divided into multiple shares. When the required shares are combined, the original image becomes visible.

This project implements two approaches:

### 1. Two-Share Visual Cryptography
- Splits an image into two randomized shares.
- Uses six predefined 2×2 pixel patterns.
- Each original pixel expands into a 2×2 block in each share.
- White pixels use identical patterns, while black pixels use complementary patterns.
- Both shares are required by the reconstruction program.

### 2. Four-Share Visual Cryptography
- Splits an image into four randomized shares.
- Uses separate encoding patterns for black and white pixels.
- Each original pixel expands into a 4×4 block in each share.
- Combines the four shares to reconstruct the original image.

## ✨ Features

- QR image encoding and reconstruction.
- Randomized share generation using Python's `secrets` module.
- Image processing using Pillow.
- PNG output for generated shares.
- Stacked image and reconstructed QR output.
- Basic validation of share formats, dimensions, and pixel patterns.
- Automatic output folder creation.

## 🛠️ Technologies Used

- Python
- Pillow (PIL)
- Secrets module
- Image Processing

## ⚙️ Installation

Install the required dependency:

```bash
pip install Pillow
```

## 🚀 How to Run

Clone the repository:

```bash
git clone https://github.com/SohamHirpara/Visual-Cryptography.git
cd Visual-Cryptography
```

### Two-Share Implementation

```bash
python QR_TWO_SHARES.py
```

Select an option:
1. Make two shares from a QR image.
2. Combine two existing shares.

### Four-Share Implementation

```bash
python QR_FOUR_SHARES.py
```

Select an option:
1. Make four shares from a QR image.
2. Combine four existing shares.

Provide the image or share file paths when prompted.

## 📂 Output

The program generates:

- Randomized share images (`share1.png`, `share2.png`, etc.).
- `stacked.png` — the visual overlay of the shares.
- `recovered_qr.png` — the digitally reconstructed QR image.

Output files are stored in automatically generated folders.

## 🎯 Objective

To understand the principles of visual cryptography, implement image-based secret sharing, and explore QR code protection through randomized share generation and reconstruction.


## Two-Share Demonstration

**Original QR Code**

![Original demo QR](assets/demo_visual_cryptography_qr.png)

**Generated Share 1**

![Share 1](assets/two_shares_1.png)

**Generated Share 2**

![Share 2](assets/two_shares_2.png)

**Overlaid Shares**

![Overlaid shares](assets/two_stacked.png)

**Recovered QR Code**

![Recovered QR](assets/two_recovered.png)

## 📚 References

- Naor, M. and Shamir, A. (1994). *Visual Cryptography*.
- Cao, X., Feng, L., Cao, P. and Hu, J. (2016). *Secure QR Code Scheme Based on Visual Cryptography*.

## ⚠️ Disclaimer

This is an academic project demonstrating visual cryptography concepts. It is not a production-ready QR payment security system.

## 👨‍💻 Author

**Soham Hirpara**

B.Tech – Electronics & Communication Engineering  
Indian Institute of Technology Roorkee
