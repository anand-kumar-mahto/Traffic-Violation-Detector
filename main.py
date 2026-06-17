"""
Unified Traffic Violation Detection System - Main Entry Point
"""
import argparse
import sys
from pathlib import Path

from utils.config import print_config, OUTPUT_VIDEOS_DIR, REPORTS_DIR
from core.detector import TrafficViolationDetector
from database.db_manager import DatabaseManager


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Unified Traffic Violation Detection System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process video file
  python main.py --video input.mp4 --output output.mp4
  
  # Process with specific violations
  python main.py --video input.mp4 --detect helmet,lane,triple
  
  # Real-time display
  python main.py --video input.mp4 --display
  
  # View configuration
  python main.py --config
        """
    )
    
    # Input options
    parser.add_argument('--video', type=str, help='Input video file path')
    parser.add_argument('--webcam', type=int, nargs='?', const=0, 
                        help='Use webcam (optional camera index)')
    
    # Output options
    parser.add_argument('--output', type=str, help='Output video file path')
    parser.add_argument('--save-images', action='store_true', 
                       help='Save violation images')
    
    # Detection options
    parser.add_argument('--detect', type=str, 
                       help='Comma-separated list of violations to detect '
                            '(helmet,lane,triple,redlight,speeding)')
    parser.add_argument('--model', type=str, default='yolov8',
                       choices=['yolov3', 'yolov5', 'yolov8'],
                       help='YOLO model version to use')
    parser.add_argument('--ocr', type=str, default='ocr_space',
                       choices=['ocr_space', 'platerecognizer', 'openalpr'],
                       help='OCR provider for license plate recognition')
    
    # Configuration
    parser.add_argument('--config', action='store_true', 
                       help='Print current configuration')
    parser.add_argument('--conf-thresh', type=float, default=0.4,
                       help='Detection confidence threshold')
    parser.add_argument('--iou-thresh', type=float, default=0.45,
                       help='IoU threshold for NMS')
    
    # Display options
    parser.add_argument('--display', action='store_true',
                       help='Display results in real-time')
    parser.add_argument('--no-display', action='store_true',
                       help='Disable display (headless mode)')
    
    # Database operations
    db_group = parser.add_argument_group('Database Operations')
    db_group.add_argument('--add-vehicle', type=str, nargs=3,
                         metavar=('PLATE', 'NAME', 'ADDRESS'),
                         help='Add vehicle to database')
    db_group.add_argument('--list-vehicles', action='store_true',
                         help='List all vehicles in database')
    db_group.add_argument('--violations', type=str,
                         help='Show violations for a license plate')
    
    args = parser.parse_args()
    
    # Print configuration if requested
    if args.config:
        print_config()
        return 0
    
    # Database operations
    if args.add_vehicle:
        plate, name, address = args.add_vehicle
        db = DatabaseManager()
        db.add_vehicle(plate, name, address)
        db.close()
        return 0
    
    if args.list_vehicles:
        db = DatabaseManager()
        vehicles = db.get_all_vehicles()
        print(f"\n{'Plate':<15} {'Name':<30} {'Address':<40}")
        print("-" * 85)
        for v in vehicles:
            print(f"{v[0]:<15} {v[1]:<30} {v[2]:<40}")
        db.close()
        return 0
    
    if args.violations:
        db = DatabaseManager()
        violations = db.get_violations(args.violations)
        if violations:
            print(f"\nViolations for {args.violations}:")
            print(f"{'ID':<6} {'Type':<15} {'Timestamp':<25} {'Fine':<10} {'Status':<10}")
            print("-" * 70)
            for v in violations:
                print(f"{v[0]:<6} {v[3]:<15} {str(v[4]):<25} ${v[6]:<9.2f} {v[7]:<10}")
        else:
            print(f"No violations found for {args.violations}")
        db.close()
        return 0
    

    
    # Process video or webcam
    if args.video or args.webcam is not None:
        # Determine enabled violations
        enabled_violations = None
        if args.detect:
            enabled_violations = [v.strip() for v in args.detect.split(',')]
        
        # Create detector
        detector = TrafficViolationDetector(
            model_type=args.model,
            violations=enabled_violations,
            ocr_provider=args.ocr
        )
        
        # Determine input source
        if args.video:
            input_path = Path(args.video)
            if not input_path.exists():
                print(f"Error: Video file not found: {input_path}")
                return 1
            
            # Generate output path if not provided
            if not args.output:
                output_path = OUTPUT_VIDEOS_DIR / f"output_{input_path.name}"
            else:
                output_path = Path(args.output)
            
            print(f"\nProcessing video: {input_path}")
            print(f"Output will be saved to: {output_path}\n")
            
            # Process video
            stats = detector.process_video(
                str(input_path),
                str(output_path),
                display=args.display and not args.no_display
            )
            
            # Automatically save violations report as JSON
            report_filename = input_path.stem + '_violations.json'
            report_path = REPORTS_DIR / report_filename
            detector.save_violations_report(str(report_path))
            print(f"\n✓ Violations report saved to: {report_path}")
            
        elif args.webcam is not None:
            print(f"\nStarting webcam capture (camera {args.webcam})...")
            print("Press 'q' to quit\n")
            
            # For webcam, we'd need a different processing loop
            # This is a placeholder
            print("Webcam processing not yet implemented in this version.")
            print("Please use --video option for now.")
        
        # Save violations report
        if args.save_images:
            report_path = REPORTS_DIR / 'violations_report.json'
            detector.save_violations_report(str(report_path))
            print(f"\nViolations report saved to: {report_path}")
        
        return 0
    
    # No arguments provided - show help
    if len(sys.argv) == 1:
        parser.print_help()
        return 0
    
    return 0





if __name__ == "__main__":
    sys.exit(main())
