@echo off
REM Windows Setup Script for Unified Traffic Violation Detection System

echo ============================================================
echo    Unified Traffic Violation Detection System - Setup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python found
python --version
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip --quiet
echo [OK] Pip upgraded
echo.

REM Install dependencies
echo Installing dependencies (this may take a few minutes)...
pip install -r requirements.txt --quiet
echo [OK] Dependencies installed
echo.

REM Create data directories
echo Creating data directories...
if not exist "data\input_videos" mkdir "data\input_videos"
if not exist "data\output_videos" mkdir "data\output_videos"
if not exist "data\violations" mkdir "data\violations"
if not exist "data\challans" mkdir "data\challans"
if not exist "data\frames" mkdir "data\frames"
if not exist "weights" mkdir "weights"
if not exist "models" mkdir "models"
echo [OK] Directories created
echo.

REM Copy .env.example to .env if it doesn't exist
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo [OK] .env file created
    echo.
    echo ============================================================
    echo IMPORTANT: Configure your API keys in .env file
    echo Open .env and add your API keys for:
    echo   - OCR_SPACE_API
    echo   - ROBOFLOW_API_KEY  
    echo   - PLATE_RECOGNIZER_API (optional)
    echo   - OPENALPR_SECRET_KEY (optional)
    echo ============================================================
    echo.
) else (
    echo [OK] .env file already exists
    echo.
)

REM Download YOLOv8 model (will be automatic on first run, but we can pre-download)
echo Pre-downloading YOLOv8 model...
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')" 2>nul
if %errorlevel% equ 0 (
    echo [OK] YOLOv8 model downloaded
) else (
    echo [INFO] YOLOv8 model will be downloaded on first run
)
echo.

REM Test installation
echo Testing installation...
python main.py --config
if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo [SUCCESS] Setup completed successfully!
    echo ============================================================
    echo.
    echo Next steps:
    echo 1. Configure API keys in .env file (if not done already)
    echo 2. Place your video in data\input_videos\ folder
    echo 3. Run: python main.py --video data\input_videos\your_video.mp4 --display
    echo.
    echo For quick test, run: python main.py --help
    echo ============================================================
) else (
    echo.
    echo ============================================================
    echo [WARNING] Setup completed with issues
    echo ============================================================
    echo Please check the errors above and fix them before proceeding.
    echo Common issues:
    echo   - Missing dependencies
    echo   - API keys not configured
    echo   - CUDA not available (will use CPU)
    echo ============================================================
)

echo.
pause
