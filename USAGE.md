# Usage Guide

Complete guide to using the Traffic Violation Detection System.

## Quick Start

### Process Your First Video
```bash
python main.py --video data/input_videos/test_video.mp4
```

Output will be saved as `output_test_video.mp4` in the project root.

## Command-Line Interface

### Basic Commands

#### Process Video File
```bash
python main.py --video <input_path> [--output <output_path>]
```

**Examples:**
```bash
# Auto-generate output filename
python main.py --video my_video.mp4

# Specify custom output path
python main.py --video input.mp4 --output results/output.mp4
```

#### Select Specific Violations
```bash
python main.py --video input.mp4 --detect helmet,triple
```

Available violation types:
- `helmet` - Helmet detection
- `lane` - Lane discipline
- `triple` - Triple riding
- `redlight` - Red light violation
- `speeding` - Speeding detection

Use comma-separated values for multiple violations.

#### Real-Time Display
```bash
python main.py --video input.mp4 --display
```

Shows annotated video in a window during processing. Press 'q' to quit.

#### View Configuration
```bash
python main.py --config
```

Displays current settings including:
- Model type and device
- Confidence/IoU thresholds
- Enabled violations
- Speed limits
- OCR provider

### Advanced Options

#### Adjust Detection Sensitivity
```bash
# Higher confidence = fewer false positives
python main.py --video input.mp4 --conf-thresh 0.6

# Lower IoU = allow more overlapping detections
python main.py --video input.mp4 --iou-thresh 0.3
```

#### Choose YOLO Model
```bash
# Use YOLOv5 instead of default YOLOv8
python main.py --video input.mp4 --model yolov5

# Available: yolov5, yolov8
```

#### Select OCR Provider
```bash
python main.py --video input.mp4 --ocr platerecognizer
```

Available providers:
- `ocr_space` (default)
- `platerecognizer`
- `openalpr`

### Database Management

#### Add Vehicle
```bash
python main.py --add-vehicle <plate> <name> <address>
```

**Example:**
```bash
python main.py --add-vehicle ABC123 "John Doe" "123 Main Street"
```

Optional fields (phone, email) can be added by modifying the database directly.

#### List All Vehicles
```bash
python main.py --list-vehicles
```

Output format:
```
Plate           Name                           Address
---------------------------------------------------------------
ABC123          John Doe                       123 Main Street
XYZ789          Jane Smith                     456 Oak Avenue
```

#### View Violations
```bash
python main.py --violations <plate_number>
```

**Example:**
```bash
python main.py --violations ABC123
```

Output shows:
- Violation ID
- Type (no_helmet, triple_riding, etc.)
- Timestamp
- Fine amount
- Status (pending/paid)

## Output Files

### Generated Files

After processing, you'll find:

1. **Annotated Video**: `output_<input_name>.mp4`
   - Original video with bounding boxes
   - Violation markers in red
   - Tracking indicators

2. **Violations Report**: `<input_name>_violations.json`
   - JSON file with all detected violations
   - Includes timestamps, confidence scores, descriptions

3. **PDF Challans**: `data/challans/challan_<plate>_<id>.pdf`
   - Professional fine notices
   - Only generated if license plate detected and vehicle in database

### Example Output Structure
```
Unified-Traffic-Violation-Detection/
├── output_my_video.mp4              # Annotated video
├── my_video_violations.json         # Violation report
└── data/
    └── challans/
        ├── challan_ABC123_1.pdf     # Generated challan
        └── challan_XYZ789_2.pdf     # Another challan
```

## Understanding Results

### Violation Types

#### No Helmet (`no_helmet`)
- Detected when rider on motorcycle/bike has no helmet
- Confidence score indicates detection certainty
- Bounding box around rider (not motorcycle)

#### Triple Riding (`triple_riding`)
- Triggered when >2 people detected on single motorcycle
- Shows actual rider count in description
- Example: "3 riders detected (max: 2)"

#### Wrong Lane (`wrong_lane`)
- Based on vehicle aspect ratio heuristic
- **Note**: Not highly accurate, needs improvement
- May produce false positives

#### Red Light (`red_light`)
- Vehicle crossed virtual stop line
- Line position fixed at 30% from top of frame
- May need adjustment per camera angle

#### Speeding (`speeding`)
- Calculated speed vs configured limit
- **Requires calibration** for accuracy
- Current implementation uses estimates

### JSON Report Format

```json
{
  "summary": {
    "no_helmet": 5,
    "triple_riding": 2,
    "speeding": 1
  },
  "violations": [
    {
      "type": "no_helmet",
      "timestamp": "2024-01-15 14:30:22.123456",
      "description": "Rider not wearing helmet",
      "confidence": 0.87
    }
  ]
}
```

## Configuration Tips

### For Better Accuracy

1. **Increase Confidence Threshold**
   ```bash
   --conf-thresh 0.6  # Default: 0.4
   ```
   Reduces false positives but may miss some violations.

2. **Adjust IoU Threshold**
   ```bash
   --iou-thresh 0.3  # Default: 0.45
   ```
   Lower value allows more overlapping detections.

3. **Skip Frames for Speed**
   Edit `utils/config.py`:
   ```python
   PERFORMANCE_CONFIG = {
       'frame_skip': 2,  # Process every 2nd frame (2x faster)
   }
   ```

### For Faster Processing

1. **Use Smaller Model**
   ```bash
   --model yolov8  # Uses yolov8n (nano)
   ```

2. **Enable GPU**
   Ensure CUDA is installed and set:
   ```python
   DETECTION_CONFIG['device'] = 'cuda'
   ```

3. **Reduce Output Resolution**
   Modify video processor to resize frames before processing.

### For Specific Use Cases

#### Highway Monitoring
```bash
# Focus on speeding and lane discipline
python main.py --video highway.mp4 --detect lane,speeding --conf-thresh 0.5
```

#### Urban Intersection
```bash
# Detect helmet, triple riding, red light
python main.py --video intersection.mp4 --detect helmet,triple,redlight
```

#### Two-Wheeler Checkpoint
```bash
# Comprehensive two-wheeler detection
python main.py --video checkpoint.mp4 --detect helmet,triple --ocr platerecognizer
```

## Common Workflows

### Workflow 1: Batch Processing Multiple Videos
```bash
# Create a batch script (Windows)
for %%f in (data\input_videos\*.mp4) do (
    python main.py --video "%%f"
)
```

```bash
# Bash script (Linux/Mac)
for video in data/input_videos/*.mp4; do
    python main.py --video "$video"
done
```

### Workflow 2: Test Different Configurations
```bash
# Test 1: High confidence
python main.py --video test.mp4 --conf-thresh 0.7 --output out_high_conf.mp4

# Test 2: Low confidence
python main.py --video test.mp4 --conf-thresh 0.3 --output out_low_conf.mp4

# Compare results
```

### Workflow 3: Generate Challans for Specific Plate
```bash
# Step 1: Add vehicle to database
python main.py --add-vehicle ABC123 "John Doe" "123 Main St"

# Step 2: Process video (challans auto-generated)
python main.py --video violation_video.mp4 --ocr ocr_space

# Step 3: Check generated challans
ls data/challans/
```

## Performance Optimization

### Expected Processing Times

| Video Length | GPU (GTX 3060) | CPU (i7) |
|--------------|----------------|----------|
| 1 minute     | 40-50 seconds  | 3-4 minutes |
| 5 minutes    | 3-4 minutes    | 15-20 minutes |
| 10 minutes   | 7-8 minutes    | 30-40 minutes |

*Times vary based on violations enabled and frame complexity.*

### Optimization Checklist

- [ ] Use GPU if available
- [ ] Set appropriate `frame_skip` value
- [ ] Use YOLOv8n for speed, YOLOv8m for accuracy
- [ ] Disable unneeded violations
- [ ] Reduce video resolution if quality allows
- [ ] Close other applications during processing

## Troubleshooting

### Issue: No Violations Detected
**Possible Causes:**
- Confidence threshold too high
- Violation type not enabled
- Video doesn't contain violations
- Poor video quality

**Solutions:**
```bash
# Lower confidence threshold
python main.py --video input.mp4 --conf-thresh 0.3

# Enable all violations
python main.py --video input.mp4 --detect helmet,lane,triple,redlight,speeding

# Check config
python main.py --config
```

### Issue: Slow Processing
**Solutions:**
- Enable GPU acceleration
- Increase frame skip
- Use smaller model
- Reduce video resolution

### Issue: Incorrect License Plates
**Solutions:**
- Try different OCR provider
- Improve video quality/lighting
- Adjust camera angle
- Use image enhancement (built-in)

### Issue: Out of Memory
**Solutions:**
```python
# In utils/config.py
DETECTION_CONFIG['device'] = 'cpu'  # Switch to CPU
PERFORMANCE_CONFIG['frame_skip'] = 2  # Skip frames
```

## Best Practices

1. **Test with Short Clips First**
   - Use 10-30 second clips for testing
   - Verify detections before processing full videos

2. **Keep Original Videos**
   - Don't overwrite source files
   - Store outputs in separate directory

3. **Regular Database Backups**
   ```bash
   # Copy database file periodically
   copy data\vehicles.db data\vehicles_backup.db
   ```

4. **Document Camera Settings**
   - Note camera angle and height
   - Record lighting conditions
   - Helps with troubleshooting

5. **Validate Results**
   - Manually review some detections
   - Adjust thresholds based on findings
   - Keep track of false positive rate

## Next Steps

- Review generated PDFs in `data/challans/`
- Analyze violation patterns in JSON reports
- Fine-tune configuration for your specific use case
- Consider implementing missing features (see README)

---

For installation help, see [INSTALLATION.md](INSTALLATION.md).
For technical details, see [README.md](README.md).
