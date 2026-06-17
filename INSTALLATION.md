# Installation Guide

Complete setup instructions for the Traffic Violation Detection System.

## Quick Start (5 minutes)

### 1. Prerequisites
- Python 3.8 or higher
- Git (optional, for cloning)
- 4GB+ RAM (8GB+ recommended)
- GPU with CUDA support (optional but recommended)

### 2. Clone/Download Project
```bash
cd "c:\Users\kinga\Downloads\try 2"
# If using git:
# git clone <repository-url>
```

### 3. Setup Virtual Environment
```bash
cd Unified-Traffic-Violation-Detection
python -m venv venv
```

**Activate:**
- Windows: `venv\Scripts\activate`
- Linux/Mac: `source venv/bin/activate`

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

This installs:
- ultralytics (YOLOv8)
- opencv-python (image processing)
- torch (PyTorch)
- reportlab (PDF generation)
- And other required packages

### 5. Verify Installation
```bash
python test_installation.py
```

Expected output: All checks should pass ✓

## Model Weights

### Automatic Download
YOLOv8 nano model (`yolov8n.pt`) will auto-download on first run.

### Manual Download (Optional)
For better accuracy, download larger models:
- YOLOv8s: Better accuracy, slightly slower
- YOLOv8m: Best accuracy, slower

Place in `weights/` directory.

## API Keys Configuration (Optional)

For license plate recognition, create `.env` file:

```env
# Copy from .env.example
copy .env.example .env
```

Edit `.env` and add your API keys:
```env
OCR_SPACE_API=your_key_here
PLATE_RECOGNIZER_API=your_key_here
OPENALPR_SECRET_KEY=your_key_here
```

**Without API keys**: System works but won't read license plates.

### Getting API Keys

**OCR.Space** (Free tier available):
1. Visit https://ocr.space/
2. Sign up for free account
3. Get API key from dashboard

**PlateRecognizer** (Paid, high accuracy):
1. Visit https://platerecognizer.com/
2. Sign up for trial/paid plan
3. Get API token

**OpenALPR** (Self-hosted):
1. Install OpenALPR locally
2. Configure secret key
3. More complex setup

## System Requirements

### Minimum (CPU-only)
- CPU: Dual-core processor
- RAM: 4GB
- Storage: 2GB free space
- OS: Windows 10/11, Linux, macOS

### Recommended (GPU)
- GPU: NVIDIA GTX 1060 or better
- VRAM: 4GB+
- RAM: 8GB+
- CUDA: 11.0+
- cuDNN: 8.0+

## Troubleshooting Installation

### Issue: "Module not found"
```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### Issue: "CUDA not available"
- Install NVIDIA drivers
- Install CUDA Toolkit 11.0+
- Verify: `nvidia-smi`

### Issue: "Permission denied"
- Run terminal as Administrator (Windows)
- Use `sudo` (Linux/Mac)

### Issue: Slow installation
- Use Chinese mirror (if in China):
  ```bash
  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```

## Next Steps

After installation:
1. Read [README.md](README.md) for usage instructions
2. Place test video in `data/input_videos/`
3. Run: `python main.py --video data/input_videos/test.mp4`

## Uninstallation

```bash
# Deactivate environment
deactivate

# Delete virtual environment
rm -rf venv  # Linux/Mac
rmdir /s venv  # Windows

# Remove project folder if needed
```

---

For usage instructions, see [README.md](README.md).
