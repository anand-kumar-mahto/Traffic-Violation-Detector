"""
Test Script - Verify installation and basic functionality
"""
import sys
from pathlib import Path

def test_imports():
    """Test if all required packages can be imported"""
    print("Testing package imports...")
    
    tests = [
        ("OpenCV", "cv2"),
        ("NumPy", "numpy"),
        ("PIL", "PIL"),
        ("PyTorch", "torch"),
        ("Ultralytics YOLOv8", "ultralytics"),
        ("Requests", "requests"),
        ("TQDM", "tqdm"),
        ("Python-dotenv", "dotenv"),
    ]
    
    failed = []
    for name, module in tests:
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError as e:
            print(f"  ✗ {name} - {e}")
            failed.append(name)
    
    return len(failed) == 0, failed


def test_cuda():
    """Test CUDA availability"""
    print("\nTesting CUDA/GPU support...")
    try:
        import torch
        
        if torch.cuda.is_available():
            print(f"  ✓ CUDA available: {torch.cuda.get_device_name(0)}")
            print(f"  ✓ CUDA version: {torch.version.cuda}")
            return True
        else:
            print("  ⚠ CUDA not available (will use CPU)")
            return False
    except Exception as e:
        print(f"  ✗ Error checking CUDA: {e}")
        return False


def test_directories():
    """Test if required directories exist"""
    print("\nChecking directory structure...")
    
    dirs = [
        'data/input_videos',
        'data/output_videos',
        'data/violations',
        'data/challans',
        'data/frames',
        'weights',
        'models',
    ]
    
    missing = []
    for dir_path in dirs:
        if Path(dir_path).exists():
            print(f"  ✓ {dir_path}")
        else:
            print(f"  ✗ {dir_path} - Missing")
            missing.append(dir_path)
    
    return len(missing) == 0, missing


def test_config():
    """Test configuration loading"""
    print("\nTesting configuration...")
    try:
        from utils.config import DETECTION_CONFIG, VIOLATION_CONFIG, OCR_CONFIG
        
        print(f"  ✓ Detection config loaded")
        print(f"    - Model type: {DETECTION_CONFIG['model_type']}")
        print(f"    - Confidence threshold: {DETECTION_CONFIG['confidence_threshold']}")
        
        enabled_violations = [k for k, v in VIOLATION_CONFIG.items() if v]
        print(f"  ✓ Violation config loaded")
        print(f"    - Enabled violations: {', '.join(enabled_violations)}")
        
        print(f"  ✓ OCR config loaded")
        print(f"    - Provider: {OCR_CONFIG['provider']}")
        
        return True
    except Exception as e:
        print(f"  ✗ Configuration error: {e}")
        return False


def test_yolo_model():
    """Test YOLO model loading"""
    print("\nTesting YOLO model loading...")
    try:
        from ultralytics import YOLO
        
        print("  Loading YOLOv8 nano model...")
        model = YOLO('yolov8n.pt')
        print("  ✓ YOLOv8n model loaded successfully")
        
        # Test inference on dummy image
        import numpy as np
        import cv2
        
        dummy_image = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
        results = model(dummy_image, verbose=False)
        
        print("  ✓ Test inference successful")
        return True
        
    except Exception as e:
        print(f"  ✗ YOLO model error: {e}")
        return False


def test_database():
    """Test database initialization"""
    print("\nTesting database...")
    try:
        from database.db_manager import DatabaseManager
        
        db = DatabaseManager()
        print("  ✓ Database connected")
        
        # Test adding a vehicle
        test_plate = "TEST123"
        db.add_vehicle(test_plate, "Test User", "Test Address")
        
        # Test retrieving vehicle
        vehicle = db.get_vehicle(test_plate)
        if vehicle:
            print("  ✓ Vehicle add/retrieve successful")
        else:
            print("  ⚠ Vehicle retrieval failed")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"  ✗ Database error: {e}")
        return False


def run_tests():
    """Run all tests"""
    print("="*60)
    print("Unified Traffic Violation Detection System - Test Suite")
    print("="*60)
    print()
    
    results = {}
    
    # Run tests
    results['imports'], _ = test_imports()
    results['cuda'] = test_cuda()
    results['directories'], _ = test_directories()
    results['config'] = test_config()
    results['yolo'] = test_yolo_model()
    results['database'] = test_database()
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("\n✓ All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Configure API keys in .env file")
        print("2. Place video in data/input_videos/")
        print("3. Run: python main.py --video <input> --output <output>")
    else:
        print("\n⚠ Some tests failed. Please fix the issues above.")
    
    print("="*60)
    
    return passed == total


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
