import cv2
import numpy as np
from PIL import Image
import io
import base64

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def validate_image(file_data: bytes, filename: str) -> tuple[bool, str]:
    """Validate image file"""
    # Check file size
    if len(file_data) > MAX_FILE_SIZE:
        return False, "File size exceeds 10MB limit"
    
    # Check file extension
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
    
    # Try to open image
    try:
        img = Image.open(io.BytesIO(file_data))
        img.verify()
        return True, "Valid image"
    except Exception as e:
        return False, f"Invalid image file: {str(e)}"

def detect_skin_tone(image_data: bytes) -> dict:
    """
    Detect skin tone from image using face detection and color analysis
    Returns: dict with tone category, RGB values, and confidence
    """
    try:
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return {'error': 'Unable to read image'}
        
        # Convert to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Load face cascade classifier
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1, 
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        if len(faces) == 0:
            # If no face detected, use center region
            h, w = img_rgb.shape[:2]
            face_region = img_rgb[h//4:3*h//4, w//4:3*w//4]
            confidence = 0.6
        else:
            # Use the largest detected face
            largest_face = max(faces, key=lambda f: f[2] * f[3])
            x, y, w, h = largest_face
            
            # Extract face region with some padding
            padding = int(min(w, h) * 0.1)
            x1 = max(0, x - padding)
            y1 = max(0, y - padding)
            x2 = min(img_rgb.shape[1], x + w + padding)
            y2 = min(img_rgb.shape[0], y + h + padding)
            
            face_region = img_rgb[y1:y2, x1:x2]
            confidence = 0.95
        
        # Calculate average color (excluding very dark and very bright pixels)
        face_flat = face_region.reshape(-1, 3)
        
        # Filter out extreme values
        brightness = np.mean(face_flat, axis=1)
        mask = (brightness > 30) & (brightness < 240)
        filtered_pixels = face_flat[mask]
        
        if len(filtered_pixels) == 0:
            filtered_pixels = face_flat
        
        # Calculate median color (more robust than mean)
        avg_color = np.median(filtered_pixels, axis=0)
        r, g, b = int(avg_color[0]), int(avg_color[1]), int(avg_color[2])
        
        # Calculate brightness
        brightness = (r + g + b) / 3
        
        # Classify skin tone with more nuanced categories
        if brightness > 200:
            tone = "Fair"
            hex_color = "#FFE4C4"
        elif brightness > 160:
            tone = "Light Medium"
            hex_color = "#F5D5B8"
        elif brightness > 120:
            tone = "Medium"
            hex_color = "#D4A574"
        elif brightness > 80:
            tone = "Olive"
            hex_color = "#B8865F"
        else:
            tone = "Deep"
            hex_color = "#8B5A3C"
        
        return {
            'tone': tone,
            'rgb': f'rgb({r}, {g}, {b})',
            'hex': hex_color,
            'r': r,
            'g': g,
            'b': b,
            'brightness': int(brightness),
            'confidence': confidence,
            'faces_detected': len(faces)
        }
        
    except Exception as e:
        return {'error': f'Skin tone detection failed: {str(e)}'}
