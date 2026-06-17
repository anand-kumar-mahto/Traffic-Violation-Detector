# Unified Traffic Violation Detection System

A comprehensive AI-powered traffic violation detection system using YOLO models for real-time video analysis.

## 🚀 Features

### Supported Violations
- ✅ **Helmet Detection** - Detects riders not wearing helmets on motorcycles/bikes
- ✅ **Triple Riding** - Detects more than 2 passengers on two-wheelers
- ⚠️ **Lane Discipline** - Basic wrong-way driving detection (heuristic-based)
- ⚠️ **Red Light Violation** - Virtual stop line crossing detection
- ⚠️ **Speeding** - Speed calculation (requires camera calibration for accuracy)
- ✅ **Lane Detection** - Road lane marking detection and visualization

### Key Capabilities
- ✅ Multi-model support (YOLOv8 primary, YOLOv5 fallback)
- ✅ Real-time video processing with frame skip optimization
- ✅ License plate recognition (OCR.Space, PlateRecognizer, OpenALPR)
- ✅ Automatic PDF challan/fine generation
- ✅ Vehicle tracking across frames (Kalman Filter + Hungarian algorithm)
- ✅ SQLite database for vehicle and violation management
- ✅ Frame-by-frame analysis with configurable parameters
- ✅ Annotated video output with bounding boxes and violations
- ✅ JSON violation reports

## 📁 Project Structure

```
Unified-Traffic-Violation-Detection/
│
├── core/                          # Core detection modules
│   ├── detector.py                # Main detector orchestrator
│   ├── violation_analyzer.py      # Violation detection logic
│   ├── vehicle_tracker.py         # Kalman filter-based tracking
│   └── lane_detector.py           # Lane marking detection
│
├── models/                        # AI model wrappers
│   └── yolo_models.py             # YOLOv5/v8 integration
│
├── ocr/                           # License plate recognition
│   └── license_plate_reader.py    # Multi-provider OCR
│
├── database/                      # Data persistence
│   └── db_manager.py              # SQLite database manager
│
├── utils/                         # Utilities
│   ├── config.py                  # Configuration management
│   ├── video_processor.py         # Video I/O operations
│   └── pdf_generator.py           # Challan PDF generation
│
├── data/                          # Runtime data
│   ├── input_videos/              # Input video files
│   ├── output_videos/             # Processed output videos
│   ├── violations/                # Violation snapshots
│   ├── challans/                  # Generated PDF challans
│   └── frames/                    # Extracted frames
│
├── weights/                       # Model weights
│   └── yolov8n.pt                 # YOLOv8 nano model
│
├── main.py                        # CLI entry point
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variables template
└── README.md                      # This file
```

## 🔧 Installation

### Prerequisites
- Python 3.8+
- CUDA-compatible GPU (optional, for faster processing)

### Step 1: Setup Virtual Environment
```bash
cd Unified-Traffic-Violation-Detection
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Download Model Weights
Place YOLO model weights in the `weights/` directory:
- **Required**: `yolov8n.pt` (auto-downloaded by ultralytics)
- **Optional**: `yolov5s.pt`, `yolov5m.pt`

### Step 4: Configure API Keys (Optional)
For license plate recognition, create `.env` file:
```env
OCR_SPACE_API=your_ocr_space_api_key
PLATE_RECOGNIZER_API=your_plate_recognizer_api_key
OPENALPR_SECRET_KEY=your_openalpr_secret_key
```

*Note: The system works without OCR keys but won't read license plates.*

## 💻 Quick Start

**See [HOW_TO_RUN.md](HOW_TO_RUN.md) for complete running guide with all features!**

### Basic Command
```bash
python main.py --video data/input_videos/test_video.mp4
```

### With Specific Violations
```bash
python main.py --video input.mp4 --detect helmet,triple
```

### With Real-Time Display
```bash
python main.py --video input.mp4 --display
```

---

## 📋 All Available Features

### Custom Configuration
```bash
# Adjust detection thresholds
python main.py --video input.mp4 --conf-thresh 0.5 --iou-thresh 0.5

# Use YOLOv5 instead of YOLOv8
python main.py --video input.mp4 --model yolov5

# Select OCR provider
python main.py --video input.mp4 --ocr platerecognizer
```

### Database Operations
```bash
# Add vehicle to database
python main.py --add-vehicle ABC123 "John Doe" "123 Main St"

# List all vehicles
python main.py --list-vehicles

# View violations for specific plate
python main.py --violations ABC123
```

### View Configuration
```bash
python main.py --config
```

## 📋 All Available Features

### ✅ Detection Features

1. **Helmet Detection** - Detects riders without helmets on motorcycles/bikes
2. **Triple Riding** - Detects >2 passengers on two-wheelers
3. **Lane Detection** - Visualizes road lane markings
4. **Lane Discipline** - Basic wrong-way driving detection (heuristic)
5. **Red Light Violation** - Virtual stop line crossing detection
6. **Speeding** - Speed calculation (needs calibration for accuracy)

### ✅ Core Capabilities

- **Multi-model support** - YOLOv8 (primary), YOLOv5 (fallback)
- **Real-time processing** - Frame-by-frame analysis with skip option
- **Vehicle tracking** - Kalman Filter + Hungarian algorithm
- **License plate OCR** - OCR.Space, PlateRecognizer, OpenALPR
- **PDF challans** - Automatic fine notice generation
- **Database management** - SQLite for vehicles & violations
- **JSON reports** - Structured violation data export
- **Annotated videos** - Output with bounding boxes and labels

### ✅ Command-Line Features

```bash
# Process video
python main.py --video input.mp4

# Select violations
python main.py --video input.mp4 --detect helmet,triple,lane

# Adjust sensitivity
python main.py --video input.mp4 --conf-thresh 0.6

# Choose model
python main.py --video input.mp4 --model yolov5

# Real-time display
python main.py --video input.mp4 --display

# Database operations
python main.py --add-vehicle ABC123 "Name" "Address"
python main.py --list-vehicles
python main.py --violations ABC123

# View config
python main.py --config
```

**For detailed feature descriptions and examples, see [HOW_TO_RUN.md](HOW_TO_RUN.md)**

---

## ⚙️ Configuration

Edit environment variables or modify `utils/config.py`:

### Detection Settings
```python
DETECTION_CONFIG = {
    'confidence_threshold': 0.4,     # Minimum confidence for detections
    'iou_threshold': 0.45,           # IoU threshold for NMS
    'model_type': 'yolov8',          # yolov5 or yolov8
    'device': 'cuda',                # cuda or cpu
}
```

### Violation Settings
```python
VIOLATION_CONFIG = {
    'helmet_detection': True,        # Enable helmet detection
    'lane_discipline': True,         # Enable lane discipline
    'triple_riding': True,           # Enable triple riding detection
    'red_light': True,               # Enable red light detection
    'speeding': True,                # Enable speeding detection
    'speed_limit_kmph': 60,          # Speed limit in km/h
    'max_passengers': 2,             # Max passengers per bike
}
```

### Performance Settings
```python
PERFORMANCE_CONFIG = {
    'frame_skip': 1,                 # Process every Nth frame (1=all)
    'target_fps': 30,                # Target output FPS
}
```

## 🎯 Violation Detection Details

### 1. Helmet Detection ✅
- Detects motorcycle/bike riders without helmets
- Uses bounding box overlap between person and helmet
- Only applies to motorized two-wheelers (not bicycles)
- Overlap threshold: 0.3

### 2. Triple Riding Detection ✅
- Counts people near each motorcycle
- Flags if count exceeds configured maximum (default: 2)
- Lower overlap threshold (0.15) for better rider detection

### 3. Lane Discipline ⚠️
- Uses aspect ratio heuristic for orientation detection
- **Limitation**: Simplified approach, not robust
- Requires specialized model for accurate wrong-way detection

### 4. Red Light Violation ⚠️
- Virtual stop line at fixed Y-coordinate
- Tracks vehicle trajectory crossing the line
- **Limitation**: No actual traffic light detection
- Requires manual line position adjustment per camera

### 5. Speeding Detection ⚠️
- Calculates speed from pixel distance and frame timing
- **Limitation**: Requires camera calibration for accuracy
- Current implementation uses hardcoded pixels-per-meter
- Not suitable for legal enforcement without calibration

### 6. Lane Detection ✅
- Canny edge detection + Hough Line Transform
- Draws filled polygon between detected lanes
- Visual overlay on output video
- Can calculate lane angles

## 🔍 License Plate Recognition

Three OCR providers supported:

| Provider | Accuracy | Cost | Setup |
|----------|----------|------|-------|
| OCR.Space | Good | Free tier | Easy |
| PlateRecognizer | Excellent | Paid | Easy |
| OpenALPR | Good | Self-hosted | Complex |

Configure in `.env` or select via `--ocr` flag.

## 📄 Challan Generation

Automatic PDF challans include:
- Violation type and timestamp
- License plate number
- Fine amount
- Vehicle owner details (from database)
- Payment instructions
- Optional violation image

Generated PDFs saved to `data/challans/`.

## 🗄️ Database Schema

### Vehicles Table
Stores registered vehicle information:
- `plate` (PRIMARY KEY) - License plate number
- `name` - Owner name
- `address` - Owner address
- `phone` - Contact phone
- `email` - Contact email

### Violations Table
Records detected violations:
- `id` (AUTOINCREMENT) - Unique violation ID
- `plate` - License plate (FK to vehicles)
- `violation_type` - Type of violation
- `timestamp` - Date and time
- `image_path` - Path to violation snapshot
- `fine_amount` - Fine in local currency
- `status` - pending/paid/disputed

## 🐛 Troubleshooting

### Common Issues

**1. Low FPS / Slow Processing**
- Enable GPU: Set `DEVICE=cuda` in config
- Skip frames: Increase `frame_skip` value
- Use smaller model: Switch to `yolov8n`
- Reduce resolution: Process at lower resolution

**2. Poor Detection Accuracy**
- Increase `confidence_threshold` (0.5-0.7)
- Adjust `iou_threshold` for overlapping objects
- Ensure good lighting in input video
- Verify model weights are downloaded

**3. OCR Not Working**
- Check API key is set in `.env`
- Verify internet connection
- Try different OCR provider
- Check license plate visibility in frames

**4. CUDA Out of Memory**
- Use CPU: Set `DEVICE=cpu`
- Reduce batch size
- Use smaller model variant
- Close other GPU applications

**5. No Violations Detected**
- Verify violation types are enabled in config
- Check confidence thresholds aren't too high
- Ensure video contains detectable violations
- Review detection classes match your use case

## 📊 Performance Tips

### For Best Results
1. **Use GPU acceleration** - 3-5x faster than CPU
2. **Optimize frame skip** - Skip every 2nd frame for 2x speed
3. **Choose appropriate model** - YOLOv8n for speed, YOLOv8m for accuracy
4. **Calibrate camera** - Essential for accurate speed detection
5. **Good lighting** - Improves detection and OCR accuracy

### Expected Performance (GTX 3060)
| Model | FPS | Processing Time (1 min @ 30fps) |
|-------|-----|----------------------------------|
| YOLOv8n | 40-50 | ~40 seconds |
| YOLOv8s | 25-35 | ~60 seconds |
| YOLOv5s | 30-40 | ~50 seconds |

## 🤝 Contributing

Areas for improvement:
1. Implement proper camera calibration module
2. Add actual traffic light detection (not just virtual line)
3. Improve lane discipline with orientation classifier
4. Add distance estimation module
5. Build GUI interface
6. Add webcam streaming support
7. Implement batch video processing
8. Add unit tests

## 📄 License

This project combines code from multiple repositories under MIT License.
See individual LICENSE files for details.

## 🙏 Acknowledgments

- [YOLOv8 by Ultralytics](https://github.com/ultralytics/ultralytics)
- [Traffic Rule Violation Detection System](https://github.com/ShreyAmbesh/Traffic-Rule-Violation-Detection-System)
- [Two-Wheeler Traffic Violation](https://github.com/pratham-jaiswal/two-wheeler-traffic-rule-violation)
- Various open-source computer vision libraries

## 📞 Support

For issues and questions:
- Check this README thoroughly
- Review configuration options with `python main.py --config`
- Examine output logs for error messages
- Create an issue on GitHub with details

---

**Note**: This system is designed for research and educational purposes. For production deployment, ensure compliance with local traffic laws and privacy regulations.
