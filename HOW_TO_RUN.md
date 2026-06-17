# How to Run - Complete Guide

Quick start guide to running the Traffic Violation Detection System with all available features.

---

## 🚀 Quick Start (3 Steps)

### Step 1: Setup (First Time Only)
```bash
# Navigate to project
cd "c:\Users\kinga\Downloads\try 2\Unified-Traffic-Violation-Detection"

# Activate virtual environment
venv\Scripts\activate

# Verify installation
python test_installation.py
```

### Step 2: Prepare Input Video
Place your video file in the input directory:
```bash
# Copy your video to input folder
copy "C:\path\to\your\video.mp4" data\input_videos\
```

Or use existing sample videos:
- `test 4.mp4`
- `try 2.mp4`
- `try 3.mp4`

### Step 3: Run Detection
```bash
# Basic usage
python main.py --video "test 4.mp4"

# With output path
python main.py --video "test 4.mp4" --output output.mp4

# With real-time display
python main.py --video "test 4.mp4" --display
```

**Done!** Check the output video and violation report.

---

## 📋 All Available Features

### ✅ **Core Detection Features**

#### 1. Helmet Detection
Detects motorcycle/bike riders not wearing helmets.

```bash
python main.py --video input.mp4 --detect helmet
```

**What it does:**
- Identifies riders on motorized two-wheelers
- Checks for helmet presence using bounding box overlap
- Flags violations when no helmet detected
- Ignores bicycles and pedestrians

**Best for:** Enforcement checkpoints, safety monitoring

---

#### 2. Triple Riding Detection
Detects more than 2 passengers on a single motorcycle.

```bash
python main.py --video input.mp4 --detect triple
```

**What it does:**
- Counts people near each motorcycle
- Compares against configured maximum (default: 2)
- Reports actual rider count in violation details

**Best for:** Urban traffic monitoring, safety compliance

---

#### 3. Lane Detection & Visualization
Detects and visualizes road lane markings.

```bash
python main.py --video input.mp4 --detect lane
```

**What it does:**
- Uses Canny edge detection + Hough transforms
- Draws filled polygon between detected lanes
- Overlays green lane markings on output video
- Can calculate lane angles

**Best for:** Road analysis, lane discipline monitoring

---

#### 4. Lane Discipline (Wrong-Way Detection)
Basic detection of wrong-way driving.

```bash
python main.py --video input.mp4 --detect lane
```

**⚠️ Limitations:**
- Uses simple aspect ratio heuristic
- Not highly accurate
- Requires specialized model for robust detection

**Best for:** Basic monitoring (not enforcement)

---

#### 5. Red Light Violation Detection
Detects vehicles crossing a virtual stop line.

```bash
python main.py --video input.mp4 --detect redlight
```

**What it does:**
- Defines virtual stop line at 30% from top of frame
- Tracks vehicle trajectory
- Flags when vehicle crosses the line

**⚠️ Limitations:**
- No actual traffic light detection
- Line position is fixed (may need adjustment per camera)
- Simulates red light scenario

**Best for:** Intersection monitoring with known camera angles

---

#### 6. Speeding Detection
Calculates vehicle speed and checks against limit.

```bash
python main.py --video input.mp4 --detect speeding
```

**What it does:**
- Tracks vehicle movement across frames
- Calculates speed from pixel distance and timing
- Compares against configured speed limit (default: 60 km/h)

**⚠️ Limitations:**
- Uses hardcoded pixels-per-meter (needs calibration)
- Not accurate without proper camera calibration
- Estimates only, not legal-grade

**Best for:** Relative speed comparison, research purposes

---

### ✅ **Multi-Violation Detection**

Detect multiple violations simultaneously:

```bash
# All violations
python main.py --video input.mp4 --detect helmet,triple,lane,redlight,speeding

# Specific combination
python main.py --video input.mp4 --detect helmet,triple

# Two-wheeler focus
python main.py --video input.mp4 --detect helmet,triple,lane
```

---

### ✅ **License Plate Recognition (OCR)**

Read license plates from detected vehicles.

```bash
# Using default OCR.Space
python main.py --video input.mp4 --ocr ocr_space

# Using PlateRecognizer (higher accuracy)
python main.py --video input.mp4 --ocr platerecognizer

# Using OpenALPR
python main.py --video input.mp4 --ocr openalpr
```

**Requirements:**
- API key configured in `.env` file
- Internet connection
- Clear view of license plate in video

**What it enables:**
- Automatic challan generation with plate numbers
- Vehicle identification in database
- Owner lookup for fine notices

---

### ✅ **Vehicle Tracking**

Track vehicles across video frames with unique IDs.

**Always active** when processing videos.

**What it does:**
- Assigns unique ID to each vehicle
- Uses Kalman Filter for position prediction
- Maintains trajectory history (30 points)
- Handles temporary occlusions

**Visible in output:**
- Green center points on tracked vehicles
- Consistent tracking across frames

---

### ✅ **Database Management**

Store and manage vehicle information and violations.

#### Add Vehicle to Database
```bash
python main.py --add-vehicle ABC123 "John Doe" "123 Main Street"
```

#### List All Vehicles
```bash
python main.py --list-vehicles
```

**Output:**
```
Plate           Name                           Address
---------------------------------------------------------------
ABC123          John Doe                       123 Main Street
XYZ789          Jane Smith                     456 Oak Avenue
```

#### View Violations for Specific Plate
```bash
python main.py --violations ABC123
```

**Output:**
```
Violations for ABC123:
ID     Type            Timestamp                  Fine       Status
----------------------------------------------------------------------
1      no_helmet       2024-01-15 14:30:22        $500.00    pending
2      triple_riding   2024-01-15 14:32:10        $500.00    pending
```

---

### ✅ **Automatic Challan Generation**

Generate professional PDF fine notices automatically.

**Automatic when:**
- License plate detected via OCR
- Vehicle exists in database
- Violation detected

**Challan includes:**
- Violation type and description
- License plate number
- Date and time
- Fine amount
- Vehicle owner details
- Payment instructions
- Optional violation image

**Location:** `data/challans/challan_<plate>_<id>.pdf`

---

### ✅ **Output Formats**

#### 1. Annotated Video
```bash
python main.py --video input.mp4 --output output.mp4
```

**Contains:**
- Original video with overlays
- Bounding boxes around detections
- Red boxes for violations
- Green tracking points
- Class labels and confidence scores

#### 2. JSON Violation Report
Automatically generated as `<video_name>_violations.json`

**Contains:**
```json
{
  "summary": {
    "no_helmet": 5,
    "triple_riding": 2
  },
  "violations": [
    {
      "type": "no_helmet",
      "timestamp": "2024-01-15 14:30:22",
      "description": "Rider not wearing helmet",
      "confidence": 0.87
    }
  ]
}
```

#### 3. PDF Challans
Generated in `data/challans/` for each violation with readable plate.

---

### ✅ **Real-Time Display**

View detection results while processing.

```bash
python main.py --video input.mp4 --display
```

**Features:**
- Live annotated video window
- See detections as they happen
- Press 'q' to quit early
- Useful for debugging/testing

---

### ✅ **Configuration Control**

#### View Current Settings
```bash
python main.py --config
```

**Shows:**
- Model type (YOLOv5/YOLOv8)
- Device (CPU/GPU)
- Confidence/IoU thresholds
- Enabled violations
- Speed limit
- OCR provider

#### Adjust Detection Sensitivity
```bash
# Higher confidence = fewer false positives
python main.py --video input.mp4 --conf-thresh 0.6

# Lower IoU = more overlapping detections
python main.py --video input.mp4 --iou-thresh 0.3
```

#### Choose YOLO Model
```bash
# Use YOLOv5 instead of YOLOv8
python main.py --video input.mp4 --model yolov5

# Default is YOLOv8
python main.py --video input.mp4 --model yolov8
```

---

## 🎯 Common Use Cases

### Use Case 1: Highway Speed Monitoring
```bash
python main.py --video highway.mp4 \
  --detect lane,speeding \
  --conf-thresh 0.5 \
  --output highway_results.mp4
```

### Use Case 2: Urban Intersection Safety
```bash
python main.py --video intersection.mp4 \
  --detect helmet,triple,redlight \
  --ocr platerecognizer \
  --display
```

### Use Case 3: Two-Wheeler Checkpoint
```bash
# First, add known vehicles
python main.py --add-vehicle ABC123 "Rider Name" "Address"

# Then process checkpoint video
python main.py --video checkpoint.mp4 \
  --detect helmet,triple \
  --ocr ocr_space \
  --conf-thresh 0.6
```

### Use Case 4: Batch Processing Multiple Videos
```bash
# Windows PowerShell
Get-ChildItem data\input_videos\*.mp4 | ForEach-Object {
    python main.py --video $_.FullName
}

# Linux/Mac Bash
for video in data/input_videos/*.mp4; do
    python main.py --video "$video"
done
```

### Use Case 5: Testing Different Configurations
```bash
# Test 1: High sensitivity
python main.py --video test.mp4 --conf-thresh 0.3 --output out_low.mp4

# Test 2: Low sensitivity
python main.py --video test.mp4 --conf-thresh 0.7 --output out_high.mp4

# Compare results
```

---

## ⚙️ Configuration Options

### Environment Variables (.env file)

Create `.env` file for API keys:
```env
OCR_SPACE_API=your_ocr_space_key
PLATE_RECOGNIZER_API=your_plate_recognizer_key
OPENALPR_SECRET_KEY=your_openalpr_key

# Optional overrides
CONFIDENCE_THRESHOLD=0.4
IOU_THRESHOLD=0.45
MODEL_TYPE=yolov8
DEVICE=cuda
SPEED_LIMIT_KMPH=60
MAX_PASSENGERS=2
```

### Direct Configuration (utils/config.py)

Edit these sections:

**Detection Settings:**
```python
DETECTION_CONFIG = {
    'confidence_threshold': 0.4,    # Min confidence for detections
    'iou_threshold': 0.45,          # IoU for NMS
    'model_type': 'yolov8',         # yolov5 or yolov8
    'device': 'cuda',               # cuda or cpu
}
```

**Violation Settings:**
```python
VIOLATION_CONFIG = {
    'helmet_detection': True,       # Enable/disable
    'lane_discipline': True,
    'triple_riding': True,
    'red_light': True,
    'speeding': True,
    'speed_limit_kmph': 60,         # Speed limit
    'max_passengers': 2,            # Max per bike
}
```

**Performance Settings:**
```python
PERFORMANCE_CONFIG = {
    'frame_skip': 1,                # Process every Nth frame
                                    # 2 = 2x faster, less accurate
}
```

---

## 📊 Understanding Results

### Output Files Generated

After running, you'll find:

1. **Annotated Video**: `output_<name>.mp4`
   - In project root or specified path
   - Visual representation of all detections

2. **Violation Report**: `<name>_violations.json`
   - Structured data of all violations
   - Easy to parse programmatically

3. **PDF Challans**: `data/challans/challan_*.pdf`
   - Only if plate detected AND vehicle in database
   - Professional fine notices

### Reading the Output Video

**Visual Indicators:**
- 🟩 **Green boxes**: Normal detections (vehicles, persons, helmets)
- 🟥 **Red boxes**: Violations detected
- 🟢 **Green dots**: Tracked vehicle centers
- 📝 **Text labels**: Class name and confidence

**Example:**
```
[motorcycle: 0.85]     ← Green box, normal detection
[person: 0.92]         ← Green box, rider detected
VIOLATION: no_helmet   ← Red box, violation flagged
```

### Interpreting JSON Report

```json
{
  "summary": {
    "no_helmet": 5,           // 5 helmet violations
    "triple_riding": 2        // 2 triple riding violations
  },
  "violations": [
    {
      "type": "no_helmet",                    // Violation type
      "timestamp": "2024-01-15 14:30:22",     // When detected
      "description": "Rider not wearing helmet",
      "confidence": 0.87                      // Detection confidence
    }
  ]
}
```

---

## 🔧 Troubleshooting

### Issue: "No violations detected"

**Possible causes:**
- Confidence threshold too high
- Video doesn't contain violations
- Wrong violation types enabled

**Solutions:**
```bash
# Lower confidence threshold
python main.py --video input.mp4 --conf-thresh 0.3

# Enable all violations
python main.py --video input.mp4 --detect helmet,triple,lane,redlight,speeding

# Check what's enabled
python main.py --config
```

### Issue: "Very slow processing"

**Solutions:**
```bash
# Use GPU (if available)
# Edit utils/config.py: DETECTION_CONFIG['device'] = 'cuda'

# Skip frames for speed
# Edit utils/config.py: PERFORMANCE_CONFIG['frame_skip'] = 2

# Use smaller model
python main.py --video input.mp4 --model yolov8
```

### Issue: "OCR not reading plates"

**Solutions:**
1. Verify API key in `.env`
2. Check internet connection
3. Try different OCR provider
4. Ensure good lighting in video
5. Verify plate is visible and not blurry

### Issue: "CUDA out of memory"

**Solutions:**
```python
# Switch to CPU
# In utils/config.py
DETECTION_CONFIG['device'] = 'cpu'

# Or skip more frames
PERFORMANCE_CONFIG['frame_skip'] = 3
```

---

## 💡 Pro Tips

### For Best Accuracy
1. Use high-quality video (1080p or higher)
2. Good lighting conditions
3. Camera positioned to capture clear views
4. Increase confidence threshold to 0.6-0.7
5. Use YOLOv8m instead of YOLOv8n (slower but more accurate)

### For Best Speed
1. Enable GPU acceleration
2. Set `frame_skip = 2` or higher
3. Use YOLOv8n (nano model)
4. Reduce video resolution
5. Disable unneeded violations

### For Production Use
1. Calibrate camera for accurate speed detection
2. Test with various lighting conditions
3. Validate OCR accuracy with your region's plates
4. Regular database backups
5. Monitor false positive rate

---

## 📚 Additional Resources

- **Installation Guide**: See [INSTALLATION.md](INSTALLATION.md)
- **Detailed Usage**: See [USAGE.md](USAGE.md)
- **Full Documentation**: See [README.md](README.md)
- **Cleanup Summary**: See [CLEANUP_SUMMARY.md](CLEANUP_SUMMARY.md)

---

## ❓ FAQ

**Q: Can I process webcam feed?**  
A: Not yet implemented. Currently supports video files only.

**Q: How accurate is speed detection?**  
A: Without camera calibration, it's an estimate. For legal use, proper calibration is required.

**Q: Can I detect cars too?**  
A: Yes, the system detects all vehicles. Violations like helmet/triple riding apply to two-wheelers.

**Q: Does it work offline?**  
A: Yes, except for OCR which requires API calls. Detection works fully offline.

**Q: Can I customize violation types?**  
A: Yes, edit `core/violation_analyzer.py` to add custom logic.

**Q: How do I change the fine amount?**  
A: Edit `CHALLAN_CONFIG['fine_amount']` in `utils/config.py`.

---

## 🎬 Example Commands Reference

```bash
# ========== BASIC ==========
python main.py --video input.mp4
python main.py --video input.mp4 --output result.mp4
python main.py --video input.mp4 --display

# ========== VIOLATIONS ==========
python main.py --video input.mp4 --detect helmet
python main.py --video input.mp4 --detect helmet,triple
python main.py --video input.mp4 --detect helmet,triple,lane,redlight,speeding

# ========== CONFIGURATION ==========
python main.py --video input.mp4 --conf-thresh 0.6
python main.py --video input.mp4 --iou-thresh 0.3
python main.py --video input.mp4 --model yolov5
python main.py --video input.mp4 --ocr platerecognizer
python main.py --config

# ========== DATABASE ==========
python main.py --add-vehicle ABC123 "Name" "Address"
python main.py --list-vehicles
python main.py --violations ABC123

# ========== COMBINED ==========
python main.py --video input.mp4 \
  --detect helmet,triple \
  --ocr ocr_space \
  --conf-thresh 0.5 \
  --display \
  --output output.mp4
```

---

**Ready to start?** Pick a command above and run it! 🚀

For detailed feature explanations, see [README.md](README.md).
