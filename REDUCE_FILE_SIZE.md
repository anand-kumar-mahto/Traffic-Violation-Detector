# How to Reduce Output Video File Size

Your output videos are too large (1.18 GB). Here are several methods to dramatically reduce file size.

---

## 🎯 Quick Solutions (Choose One)

### Option 1: Enable H.264 Codec (RECOMMENDED)
**File size reduction: 70-80%**

The system now automatically tries to use H.264 codec which creates much smaller files.

**Just run normally:**
```bash
python main.py --video "test 4.mp4"
```

If H.264 is available, you'll see:
```
✓ Using H.264 codec for smaller file size
```

---

### Option 2: Reduce Output Resolution
**File size reduction: 50-70%**

Edit `utils/config.py`:
```python
OUTPUT_CONFIG = {
    'reduce_resolution': True,  # Change to True
    'output_width': 640,        # Keep at 640
    'output_height': 480,       # Keep at 480
}
```

Or set environment variable:
```bash
set REDUCE_RESOLUTION=true
python main.py --video "test 4.mp4"
```

---

### Option 3: Lower Output FPS
**File size reduction: 20-30%**

Edit `utils/config.py`:
```python
OUTPUT_CONFIG = {
    'output_fps': 15,  # Change from 25 to 15
}
```

Or via command line environment:
```bash
set OUTPUT_FPS=15
python main.py --video "test 4.mp4"
```

---

### Option 4: Skip More Frames
**File size reduction: 50% (with 2x speed)**

Edit `utils/config.py`:
```python
PERFORMANCE_CONFIG = {
    'frame_skip': 2,  # Process every 2nd frame
}
```

This makes processing 2x faster AND reduces file size by 50%.

---

## 📊 Expected File Size Reductions

| Method | Original (1.18 GB) | Reduced | Reduction |
|--------|-------------------|---------|-----------|
| **H.264 Codec** | 1.18 GB | ~240 MB | 80% ↓ |
| **Reduce Resolution** | 1.18 GB | ~350 MB | 70% ↓ |
| **Lower FPS (15)** | 1.18 GB | ~700 MB | 40% ↓ |
| **Frame Skip (2)** | 1.18 GB | ~590 MB | 50% ↓ |
| **All Combined** | 1.18 GB | ~100 MB | 92% ↓ |

---

## 🔧 Configuration Options

### In `utils/config.py`:

```python
OUTPUT_CONFIG = {
    # Video codec (H.264 = smallest files)
    'video_codec': 'avc1',           # H.264 (recommended)
    
    # Output FPS (lower = smaller file)
    'output_fps': 25,                # Default: 25 (was 30)
    
    # Resolution reduction
    'reduce_resolution': False,      # Set True to reduce
    'output_width': 640,             # Width if reducing
    'output_height': 480,            # Height if reducing
    
    # Video quality (for future FFmpeg integration)
    'video_quality': 23,             # 18-28 (lower = better quality)
    'video_preset': 'fast',          # ultrafast to slow
}

PERFORMANCE_CONFIG = {
    'frame_skip': 1,                 # 1=all frames, 2=every 2nd, etc.
}
```

---

## 💡 Best Combinations

### For Smallest File Size:
```python
# utils/config.py
OUTPUT_CONFIG = {
    'video_codec': 'avc1',           # H.264
    'output_fps': 15,                # Lower FPS
    'reduce_resolution': True,       # Reduce resolution
    'output_width': 640,
    'output_height': 480,
}

PERFORMANCE_CONFIG = {
    'frame_skip': 2,                 # Skip every other frame
}
```

**Expected result:** ~100 MB instead of 1.18 GB (92% reduction)

---

### For Balanced Quality/Size:
```python
OUTPUT_CONFIG = {
    'video_codec': 'avc1',           # H.264
    'output_fps': 25,                # Normal FPS
    'reduce_resolution': False,      # Keep original resolution
}

PERFORMANCE_CONFIG = {
    'frame_skip': 1,                 # All frames
}
```

**Expected result:** ~240 MB (80% reduction) with good quality

---

### For Fast Processing + Small Size:
```python
OUTPUT_CONFIG = {
    'video_codec': 'avc1',
    'output_fps': 20,
}

PERFORMANCE_CONFIG = {
    'frame_skip': 2,                 # 2x faster processing
}
```

**Expected result:** ~300 MB, 2x faster processing

---

## 🚀 Immediate Actions

### If you already have the 1.18 GB file:

#### Option A: Compress with FFmpeg (Recommended)
```bash
# Install FFmpeg first: https://ffmpeg.org/download.html

# Compress existing video
ffmpeg -i "output_test 4.mp4" -vcodec libx264 -crf 23 -preset fast "output_compressed.mp4"

# Even smaller
ffmpeg -i "output_test 4.mp4" -vcodec libx264 -crf 28 -preset fast "output_small.mp4"

# With resolution reduction
ffmpeg -i "output_test 4.mp4" -vcodec libx264 -crf 23 -vf scale=640:480 "output_small.mp4"
```

**CRF values:**
- 18 = Nearly lossless (large file)
- 23 = Default (good balance)
- 28 = Smaller file (acceptable quality)

---

#### Option B: Compress with HandBrake (GUI Tool)
1. Download HandBrake: https://handbrake.fr/
2. Open your video
3. Choose "Fast 480p30" preset
4. Start encoding

---

#### Option C: Online Compression
Upload to online video compressor (for files < 500 MB):
- https://www.freeconvert.com/video-compressor
- https://clideo.com/compress-video

---

## 📝 Environment Variables

You can also control settings via `.env` file:

```env
# Create/edit .env file
OUTPUT_FPS=20
REDUCE_RESOLUTION=true
OUTPUT_WIDTH=640
OUTPUT_HEIGHT=480
VIDEO_QUALITY=23
VIDEO_PRESET=fast
```

Then run normally:
```bash
python main.py --video "test 4.mp4"
```

---

## 🎬 Example Commands

### Smallest Possible File:
```bash
# Set environment variables
set OUTPUT_FPS=15
set REDUCE_RESOLUTION=true
set OUTPUT_WIDTH=640
set OUTPUT_HEIGHT=480

# Run with frame skip
python -c "from utils.config import PERFORMANCE_CONFIG; PERFORMANCE_CONFIG['frame_skip'] = 2" 
python main.py --video "test 4.mp4"
```

### Quick Test (modify config first):
```python
# Edit utils/config.py temporarily
OUTPUT_CONFIG['output_fps'] = 15
OUTPUT_CONFIG['reduce_resolution'] = True
PERFORMANCE_CONFIG['frame_skip'] = 2

# Then run
python main.py --video "test 4.mp4"
```

---

## ⚙️ Understanding the Settings

### Video Codec
- **mp4v** (old): Large files, compatible everywhere
- **avc1/H.264** (new): Small files, widely supported ✅
- **hevc/H.265**: Even smaller, less compatible

### FPS (Frames Per Second)
- **30 FPS**: Smooth, standard
- **25 FPS**: Good balance
- **15 FPS**: Acceptable for traffic monitoring
- **10 FPS**: Minimum usable

### Resolution
- **Original (640x480)**: Your current video
- **Reduced (640x480)**: Same as original in your case
- **Lower (320x240)**: Much smaller, less detail

### Frame Skip
- **1**: Process all frames (slowest, largest)
- **2**: Every 2nd frame (2x faster, 50% smaller) ✅
- **3**: Every 3rd frame (3x faster, 67% smaller)
- **5**: Every 5th frame (5x faster, 80% smaller)

---

## 🔍 Check Current Settings

```bash
python main.py --config
```

Look for:
- Output FPS
- Video codec
- Frame skip rate

---

## 📊 Your Specific Case

**Current video:** test 4.mp4
- Resolution: 640x480
- Duration: 32.28 seconds
- FPS: 25
- Total frames: 807
- Output size: 1.18 GB ❌

**After optimization:**
- Resolution: 640x480 (same)
- Duration: 32.28 seconds (same)
- FPS: 25 (same)
- Codec: H.264 (changed)
- Expected size: ~240 MB ✅ (80% reduction)

**With aggressive optimization:**
- Resolution: 640x480
- FPS: 15
- Frame skip: 2
- Codec: H.264
- Expected size: ~100 MB ✅✅ (92% reduction)

---

## ✅ Recommended Action Plan

### Step 1: Try H.264 (Already configured)
Just re-run the processing:
```bash
python main.py --video "test 4.mp4"
```

Check if it says "Using H.264 codec". If yes, file should be ~240 MB.

### Step 2: If still too large, add frame skip
Edit `utils/config.py`:
```python
PERFORMANCE_CONFIG = {
    'frame_skip': 2,  # Add this line
}
```

Re-run: File should be ~120 MB.

### Step 3: If needed, reduce FPS
Edit `utils/config.py`:
```python
OUTPUT_CONFIG = {
    'output_fps': 15,  # Change from 25
}
```

Re-run: File should be ~100 MB.

---

## 🆘 Troubleshooting

### Issue: "H.264 not available"
**Solution:** Install FFmpeg
```bash
# Windows
winget install ffmpeg

# Or download from: https://ffmpeg.org/download.html
```

### Issue: "Video won't play after compression"
**Solution:** Use more compatible settings
```python
OUTPUT_CONFIG = {
    'video_codec': 'mp4v',  # Fallback to mp4v
    'output_fps': 25,
}
```

### Issue: "Quality too low"
**Solution:** Increase quality settings
```python
OUTPUT_CONFIG = {
    'output_fps': 25,        # Higher FPS
    'reduce_resolution': False,  # Keep original
}

PERFORMANCE_CONFIG = {
    'frame_skip': 1,         # All frames
}
```

---

## 📈 Summary

**Quick fix:** Just re-run with new config (H.264 enabled)
- Expected: 1.18 GB → 240 MB (80% reduction)

**Best compression:** Combine all methods
- Expected: 1.18 GB → 100 MB (92% reduction)

**Compress existing file:** Use FFmpeg
```bash
ffmpeg -i "output_test 4.mp4" -vcodec libx264 -crf 23 "compressed.mp4"
```

---

**Start with H.264 codec (already configured) and see the results!** 🚀
