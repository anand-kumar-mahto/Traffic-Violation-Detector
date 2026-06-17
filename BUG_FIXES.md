# Bug Fixes & Known Issues

## ✅ Fixed Issues

### 1. Vehicle Tracker Kalman Filter Error (FIXED)

**Issue:**
```
TypeError: only 0-dimensional arrays can be converted to Python scalars
```

**Location:** `core/vehicle_tracker.py`, line 67

**Cause:**
The Kalman filter's `predict()` method returns a 2D array with shape `(4, 1)`, but the code was trying to access it as a 1D array.

**Before:**
```python
def predictNext(self):
    predicted = self.kalman.predict()
    return (int(predicted[0]), int(predicted[1]))  # ❌ Wrong indexing
```

**After:**
```python
def predictNext(self):
    predicted = self.kalman.predict()
    return (int(predicted[0][0]), int(predicted[1][0]))  # ✅ Correct indexing
```

**Status:** ✅ **FIXED** - System now runs without errors

---

## ⚠️ Known Limitations (Not Bugs)

### 1. Lane Discipline Detection
**Status:** Basic implementation only

**Current Behavior:**
- Uses aspect ratio heuristic to detect wrong-way driving
- May produce false positives/negatives

**Why:**
- Requires specialized orientation classification model
- Current approach is simplified

**Improvement Needed:**
- Train custom model for vehicle orientation detection
- Use front/rear classification

---

### 2. Red Light Violation Detection
**Status:** Virtual line crossing only

**Current Behavior:**
- Defines virtual stop line at 30% from top of frame
- Detects when vehicles cross this line

**Limitations:**
- No actual traffic light detection
- Line position is fixed (may need adjustment per camera angle)
- Doesn't check if light is actually red

**Improvement Needed:**
- Add traffic light detection model
- Implement state machine for light phases (red/yellow/green)
- Make stop line configurable per video

---

### 3. Speeding Detection
**Status:** Uncalibrated estimates

**Current Behavior:**
- Calculates speed from pixel distance and frame timing
- Uses hardcoded `pixels_per_meter = 50`

**Limitations:**
- Not accurate without camera calibration
- Speed values are relative, not absolute
- Not suitable for legal enforcement

**Improvement Needed:**
- Implement camera calibration module
- Allow users to input real-world measurements
- Calculate accurate pixels-per-meter ratio

---

### 4. Performance on CPU
**Status:** Slow but functional

**Current Behavior:**
- Processes at ~3-4 FPS on CPU
- 32-second video takes ~3-4 minutes

**Why:**
- YOLO inference is computationally intensive
- Multiple detections per frame

**Solutions:**
- Enable GPU acceleration (CUDA)
- Increase frame skip: `PERFORMANCE_CONFIG['frame_skip'] = 2`
- Use smaller model variants

---

### 5. OCR Accuracy
**Status:** Depends on API provider and conditions

**Current Behavior:**
- Works well with clear, well-lit plates
- May fail with blurry or angled plates

**Factors affecting accuracy:**
- Video quality and resolution
- Lighting conditions
- Plate angle and visibility
- OCR provider chosen

**Improvements:**
- Use PlateRecognizer for better accuracy (paid)
- Ensure good lighting in videos
- Position camera for direct plate view
- Implement image enhancement pipeline

---

## 🔧 Troubleshooting Common Issues

### Issue: "No violations detected"

**Possible Causes:**
1. Confidence threshold too high
2. Video doesn't contain detectable violations
3. Wrong violation types enabled

**Solutions:**
```bash
# Lower confidence threshold
python main.py --video input.mp4 --conf-thresh 0.3

# Enable all violations
python main.py --video input.mp4 --detect helmet,triple,lane,redlight,speeding

# Check current config
python main.py --config
```

---

### Issue: "Very slow processing"

**Solutions:**
```python
# In utils/config.py

# Option 1: Skip frames (2x faster)
PERFORMANCE_CONFIG['frame_skip'] = 2

# Option 2: Enable GPU (if available)
DETECTION_CONFIG['device'] = 'cuda'

# Option 3: Use smaller model (already using yolov8n)
```

---

### Issue: "CUDA out of memory"

**Solutions:**
```python
# Switch to CPU
DETECTION_CONFIG['device'] = 'cpu'

# Or reduce batch size and skip more frames
PERFORMANCE_CONFIG['frame_skip'] = 3
```

---

### Issue: "OCR not reading plates"

**Checklist:**
1. ✅ API key configured in `.env`
2. ✅ Internet connection active
3. ✅ License plate visible in video
4. ✅ Good lighting conditions
5. ✅ Try different OCR provider

**Try:**
```bash
# Switch to PlateRecognizer (better accuracy)
python main.py --video input.mp4 --ocr platerecognizer
```

---

### Issue: "Module not found" errors

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Or reinstall specific package
pip install ultralytics opencv-python torch
```

---

### Issue: Database path showing `utils\data\vehicles.db`

**Note:** This is from old duplicate directory structure.

**Current Status:**
- Database works correctly
- Path will update on next run to correct location
- No action needed unless you want to move existing data

**To fix manually:**
```bash
# Copy database to correct location
copy utils\data\vehicles.db data\vehicles.db

# Edit utils/config.py
DATABASE_CONFIG = {
    'path': str(DATA_DIR / 'vehicles.db'),  # Should already be correct
}
```

---

## 📊 Performance Benchmarks

### Expected Performance

| Hardware | Model | FPS | 1-min Video Time |
|----------|-------|-----|------------------|
| CPU (i7) | YOLOv8n | 3-4 | 3-4 minutes |
| GTX 1060 | YOLOv8n | 25-30 | 1-1.5 minutes |
| RTX 3060 | YOLOv8n | 40-50 | 40-50 seconds |
| RTX 3060 | YOLOv8m | 20-25 | 2-2.5 minutes |

*Your system: CPU mode, expect ~3-4 FPS*

---

## 🎯 Recommendations

### For Better Results

1. **Video Quality**
   - Use 1080p or higher resolution
   - Ensure good lighting
   - Stable camera (no shaking)
   - Clear view of vehicles

2. **Camera Position**
   - Elevated position (overhead preferred)
   - Direct view of license plates
   - Minimal occlusion
   - Consistent angle

3. **Configuration**
   - Start with default settings
   - Adjust confidence based on results
   - Test with short clips first
   - Validate detections manually

4. **For Production Use**
   - Implement camera calibration
   - Add actual traffic light detection
   - Improve lane discipline algorithm
   - Consider GPU for real-time processing

---

## 📝 Reporting New Issues

If you encounter new bugs, please provide:

1. **Error message** (full traceback)
2. **Command used** (exact command line)
3. **System info**:
   - Python version
   - OS (Windows/Linux/Mac)
   - GPU (if any)
   - RAM available
4. **Video details**:
   - Resolution
   - Duration
   - Format
5. **Steps to reproduce**

---

## ✅ Verification

After the Kalman filter fix, the system should:
- ✅ Initialize without errors
- ✅ Process videos successfully
- ✅ Track vehicles across frames
- ✅ Generate output videos
- ✅ Create violation reports
- ✅ Display real-time results (with `--display`)

**Test Command:**
```bash
python main.py --video "test 4.mp4" --display
```

Expected: Processing completes without errors, display window shows annotated video.

---

**Last Updated:** After Kalman filter fix
**Status:** System operational with known limitations documented
