"""
License Plate Reader Module
Support for multiple OCR providers: OCR.Space, PlateRecognizer, OpenALPR
"""
import requests
import cv2
import numpy as np
from pathlib import Path

from utils.config import OCR_CONFIG, OCR_SPACE_API, PLATE_RECOGNIZER_API, OPENALPR_SECRET_KEY


class LicensePlateReader:
    """
    Multi-provider license plate recognition
    """
    
    def __init__(self, provider='ocr_space'):
        """
        Initialize license plate reader
        
        Args:
            provider: OCR provider ('ocr_space', 'platerecognizer', 'openalpr')
        """
        self.provider = provider.lower()
        
    def read_plate(self, image):
        """
        Read license plate from image
        
        Args:
            image: Image (BGR format) or path to image
            
        Returns:
            plate_text: Recognized plate text, or None if failed
        """
        # Save image temporarily
        temp_path = Path('temp_lp.jpg')
        
        if isinstance(image, str):
            temp_path = Path(image)
        else:
            cv2.imwrite(str(temp_path), image)
        
        try:
            if self.provider == 'ocr_space':
                plate_text = self._ocr_space_api(str(temp_path))
            elif self.provider == 'platerecognizer':
                plate_text = self._platerecognizer_api(str(temp_path))
            elif self.provider == 'openalpr':
                plate_text = self._openalpr_api(str(temp_path))
            else:
                plate_text = None
                
        except Exception as e:
            print(f"OCR Error: {e}")
            plate_text = None
        finally:
            # Cleanup
            if temp_path.exists():
                temp_path.unlink()
        
        return plate_text
    
    def _ocr_space_api(self, image_path):
        """
        Use OCR.Space API
        
        Args:
            image_path: Path to image file
            
        Returns:
            plate_text: Recognized text
        """
        if not OCR_SPACE_API:
            print("OCR_SPACE_API key not configured")
            return None
        
        payload = {
            'isOverlayRequired': OCR_CONFIG['overlay'],
            'apikey': OCR_SPACE_API,
            'language': OCR_CONFIG['language'],
            'OCREngine': 2,
        }
        
        try:
            with open(image_path, 'rb') as f:
                response = requests.post(
                    'https://api.ocr.space/parse/image',
                    files={image_path: f},
                    data=payload,
                )
            
            data = response.json()
            
            if len(data.get("ParsedResults", [])) == 0:
                return ""
            
            plate_text = data["ParsedResults"][0]["ParsedText"]
            plate_text = plate_text.replace('\n', '').replace('\\n', '').replace(' ', '')
            
            return plate_text.strip()
            
        except Exception as e:
            print(f"OCR.Space error: {e}")
            return None
    
    def _platerecognizer_api(self, image_path):
        """
        Use PlateRecognizer API
        
        Args:
            image_path: Path to image file
            
        Returns:
            plate_text: Recognized plate
        """
        if not PLATE_RECOGNIZER_API:
            print("PLATE_RECOGNIZER_API key not configured")
            return None
        
        regions = OCR_CONFIG.get('regions', ['us'])
        
        try:
            with open(image_path, 'rb') as fp:
                response = requests.post(
                    'https://api.platerecognizer.com/v1/plate-reader/',
                    data=dict(regions=regions),
                    files=dict(upload=fp),
                    headers={'Authorization': f'Token {PLATE_RECOGNIZER_API}'}
                )
            
            result = response.json()
            
            if 'results' in result and len(result['results']) > 0:
                plate_text = result['results'][0]['plate']
                return plate_text.strip()
            else:
                return None
                
        except Exception as e:
            print(f"PlateRecognizer error: {e}")
            return None
    
    def _openalpr_api(self, image_path):
        """
        Use OpenALPR API
        
        Args:
            image_path: Path to image file
            
        Returns:
            plate_text: Recognized plate
        """
        if not OPENALPR_SECRET_KEY:
            print("OPENALPR_SECRET_KEY not configured")
            return None
        
        try:
            import openalpr_api
            
            api = openalpr_api.DefaultApi()
            
            result = api.recognize_file(
                image_path,
                OPENALPR_SECRET_KEY,
                OCR_CONFIG.get('country', 'us'),
                recognize_vehicle=0,
                state='',
                return_image=0,
                topn=1
            )
            
            if result.results and len(result.results) > 0:
                plate_text = result.results[0].plate
                return plate_text.strip()
            else:
                return None
                
        except ImportError:
            print("OpenALPR API not installed. Install with: pip install openalpr-api")
            return None
        except Exception as e:
            print(f"OpenALPR error: {e}")
            return None
    
    def enhance_plate_image(self, image):
        """
        Enhance license plate image for better OCR
        
        Args:
            image: Input plate image
            
        Returns:
            enhanced: Enhanced image
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Denoise
        enhanced = cv2.fastNlMeansDenoising(enhanced, None, 10, 7, 21)
        
        # Sharpen
        kernel = np.array([[-1, -1, -1],
                          [-1,  8, -1],
                          [-1, -1, -1]])
        enhanced = cv2.filter2D(enhanced, -1, kernel)
        
        # Threshold
        _, enhanced = cv2.threshold(enhanced, 0, 255, 
                                   cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return enhanced
