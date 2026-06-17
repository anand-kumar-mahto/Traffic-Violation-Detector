# Quick Reference Card

Essential commands and features at a glance.

---

## 🚀 Most Common Commands

```bash
# Process video (basic)
python main.py --video input.mp4

# With specific violations
python main.py --video input.mp4 --detect helmet,triple

# See results while processing
python main.py --video input.mp4 --display

# Check configuration
python main.py --config
```

---

## 📋 Violation Types

| Flag | Feature | Description |
|------|---------|-------------|
| `helmet` | Helmet Detection | Riders without helmets |
| `triple` | Triple Riding | >2 passengers on bike |
| `lane` | Lane Detection | Road lane visualization |
| `redlight` | Red Light | Stop line crossing |
| `speeding` | Speeding | Speed limit violation |

**Use multiple:** `--detect helmet,triple,lane`

---

## ⚙️ Key Options

### Detection Sensitivity
```bash
--conf-thresh 0.5    # Higher = fewer false positives (default: 0.4)
--iou-thresh 0.3     # Lower = more overlapping detections (default: 0.45)
```

### Model Selection
```bash
--model yolov8       # Default, good balance
--model yolov5       # Alternative option
```

### OCR Provider
```bash
--ocr ocr_space          # Default (free tier)
--ocr platerecognizer    # Higher accuracy (paid)
--ocr openalpr          # Self-hosted
```

### Output Control
```bash
--output result.mp4      # Custom output path
--display                # Show real-time window
```

---

## 💾 Database Commands

```bash
# Add vehicle
python main.py --add-vehicle ABC123 "John Doe" "123 Main St"

# List all vehicles
python main.py --list-vehicles

# View violations for plate
python main.py --violations ABC123
```

---

## 📁 File Locations

| Type | Location |
|------|----------|
| Input videos | `data/input_videos/` |
| Output videos | Project root or `--output` path |
| Violation reports | `<video_name>_violations.json` |
| PDF challans | `data/challans/` |
| Configuration | `utils/config.py` |
| Environment vars | `.env` |

---

## 🔧 Quick Config Edits

Edit `utils/config.py`:

**Skip frames for speed:**
```python
PERFORMANCE_CONFIG['frame_skip'] = 2  # 2x faster
```

**Change speed limit:**
```python
VIOLATION_CONFIG['speed_limit_kmph'] = 80
```

**Switch to CPU:**
```python
DETECTION_CONFIG['device'] = 'cpu'
```

---

## ⚡ Performance Tips

**Faster Processing:**
- Enable GPU: `DEVICE=cuda` in config
- Skip frames: `frame_skip = 2` or higher
- Use YOLOv8n (default, smallest model)
- Reduce video resolution

**Better Accuracy:**
- Increase confidence: `--conf-thresh 0.6`
- Use larger model: Download YOLOv8m
- Good lighting in video
- Calibrate camera for speed

---

## 🐛 Quick Fixes

**No violations detected?**
```bash
python main.py --video input.mp4 --conf-thresh 0.3
```

**Too slow?**
```python
# In utils/config.py
PERFORMANCE_CONFIG['frame_skip'] = 2
```

**OCR not working?**
- Check `.env` has API key
- Verify internet connection
- Try different provider: `--ocr platerecognizer`

---

## 📊 Output Files

After running `python main.py --video test.mp4`:

✅ `output_test.mp4` - Annotated video  
✅ `test_violations.json` - Violation report  
✅ `data/challans/challan_*.pdf` - Fine notices (if plates detected)

---

## 🎯 Example Workflows

### Highway Monitoring
```bash
python main.py --video highway.mp4 --detect lane,speeding --conf-thresh 0.5
```

### Urban Intersection
```bash
python main.py --video intersection.mp4 --detect helmet,triple,redlight --display
```

### Two-Wheeler Checkpoint
```bash
python main.py --add-vehicle ABC123 "Name" "Address"
python main.py --video checkpoint.mp4 --detect helmet,triple --ocr ocr_space
```

### Batch Process
```bash
# Windows PowerShell
Get-ChildItem data\input_videos\*.mp4 | ForEach-Object { python main.py --video $_.FullName }

# Linux/Mac
for f in data/input_videos/*.mp4; do python main.py --video "$f"; done
```

---

## 📚 Documentation

- **Complete guide**: [HOW_TO_RUN.md](HOW_TO_RUN.md)
- **Installation**: [INSTALLATION.md](INSTALLATION.md)
- **Detailed usage**: [USAGE.md](USAGE.md)
- **Full docs**: [README.md](README.md)

---

## ❓ Need Help?

1. Check [HOW_TO_RUN.md](HOW_TO_RUN.md) for detailed examples
2. Run `python main.py --config` to see current settings
3. Review error messages in terminal
4. Check video quality and lighting

---

**Print this page for quick reference!** 📄
