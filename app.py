from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import cv2
import numpy as np
from PIL import Image
from groq import Groq
from dotenv import load_dotenv
import base64
import io
import json
from datetime import datetime

load_dotenv()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Initialize Groq client
groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))

# Create uploads folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Simple user storage (in production, use a database)
USERS_FILE = 'users.json'

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def detect_skin_tone(image_path):
    """Detect skin tone from uploaded image using face detection and color analysis"""
    try:
        # Load the image
        img = cv2.imread(image_path)
        if img is None:
            return None, "Unable to read image"
        
        # Convert to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Load face cascade classifier
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) == 0:
            # If no face detected, use center region
            h, w = img_rgb.shape[:2]
            face_region = img_rgb[h//4:3*h//4, w//4:3*w//4]
        else:
            # Use the first detected face
            x, y, w, h = faces[0]
            face_region = img_rgb[y:y+h, x:x+w]
        
        # Calculate average color
        avg_color = np.mean(face_region, axis=(0, 1))
        r, g, b = int(avg_color[0]), int(avg_color[1]), int(avg_color[2])
        
        # Classify skin tone
        brightness = (r + g + b) / 3
        
        if brightness > 200:
            tone = "Fair"
        elif brightness > 150:
            tone = "Medium"
        elif brightness > 100:
            tone = "Olive"
        else:
            tone = "Deep"
        
        return {
            'tone': tone,
            'rgb': f'rgb({r}, {g}, {b})',
            'r': r, 'g': g, 'b': b
        }, None
        
    except Exception as e:
        return None, str(e)

def get_styling_recommendations(skin_tone_data, gender):
    """Get AI-powered styling recommendations from Groq"""
    try:
        prompt = f"""You are a professional fashion stylist. Provide detailed styling recommendations for a {gender} with {skin_tone_data['tone']} skin tone (RGB: {skin_tone_data['r']}, {skin_tone_data['g']}, {skin_tone_data['b']}).

Provide recommendations in the following format:

**COLOR PALETTE:**
- Primary Colors: [list 3-4 colors]
- Secondary Colors: [list 3-4 colors]
- Accent Colors: [list 2-3 colors]
- Colors to Avoid: [list 2-3 colors]

**OUTFIT RECOMMENDATIONS:**

1. Formal Look:
   - Top: [specific item with color]
   - Bottom: [specific item with color]
   - Shoes: [specific type with color]
   - Accessories: [list 2-3 items]

2. Casual Look:
   - Top: [specific item with color]
   - Bottom: [specific item with color]
   - Shoes: [specific type with color]
   - Accessories: [list 2-3 items]

3. Party Look:
   - Top: [specific item with color]
   - Bottom: [specific item with color]
   - Shoes: [specific type with color]
   - Accessories: [list 2-3 items]

**HAIRSTYLE SUGGESTIONS:**
- Style 1: [name and description]
- Style 2: [name and description]
- Maintenance Tips: [brief tips]

**ACCESSORIES:**
- Jewelry: [specific recommendations]
- Bags: [style and color recommendations]
- Watches: [style recommendations]

**WHY THESE WORK:**
[Explain why these recommendations complement the skin tone]

Keep recommendations practical and specific."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1200,
            temperature=0.7,
            timeout=90
        )
        
        return response.choices[0].message.content, None
        
    except Exception as e:
        return None, str(e)

def get_shopping_links(skin_tone, gender):
    """Generate curated shopping links based on skin tone and gender"""
    base_links = {
        'amazon': 'https://www.amazon.in/s?k=',
        'myntra': 'https://www.myntra.com/search?q=',
        'zara': 'https://www.zara.com/in/en/search?searchTerm='
    }
    
    # Generate search terms based on skin tone and gender
    if gender.lower() == 'male':
        categories = {
            'shirts': f'{gender}+formal+shirts',
            'pants': f'{gender}+trousers',
            'shoes': f'{gender}+formal+shoes',
            'accessories': f'{gender}+watches'
        }
    else:
        categories = {
            'dresses': f'{gender}+dresses',
            'tops': f'{gender}+tops',
            'shoes': f'{gender}+heels',
            'accessories': f'{gender}+jewelry'
        }
    
    shopping_links = {}
    for category, search_term in categories.items():
        shopping_links[category] = {
            'amazon': base_links['amazon'] + search_term,
            'myntra': base_links['myntra'] + search_term,
            'zara': base_links['zara'] + search_term.replace('+', '%20')
        }
    
    return shopping_links

@app.route('/')
def index():
    return render_template('home.html')

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        users = load_users()
        
        if email in users and check_password_hash(users[email]['password'], password):
            session['user'] = email
            session['username'] = users[email]['name']
            return jsonify({'success': True, 'message': 'Login successful!'})
        else:
            return jsonify({'success': False, 'message': 'Invalid email or password'})
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        
        users = load_users()
        
        if email in users:
            return jsonify({'success': False, 'message': 'Email already registered'})
        
        users[email] = {
            'name': name,
            'password': generate_password_hash(password),
            'created_at': datetime.now().isoformat()
        }
        save_users(users)
        
        session['user'] = email
        session['username'] = name
        return jsonify({'success': True, 'message': 'Account created successfully!'})
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('username', None)
    return redirect(url_for('home'))

@app.route('/tryit')
def tryit():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('tryit.html', username=session.get('username'))

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/features')
def features():
    return render_template('features.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        # Check if file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        gender = request.form.get('gender', 'Male')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg, gif, webp'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Detect skin tone
        skin_tone_data, error = detect_skin_tone(filepath)
        if error:
            os.remove(filepath)
            return jsonify({'error': f'Skin tone detection failed: {error}'}), 500
        
        # Get AI recommendations
        recommendations, error = get_styling_recommendations(skin_tone_data, gender)
        if error:
            os.remove(filepath)
            return jsonify({'error': f'AI recommendation failed: {error}'}), 500
        
        # Get shopping links
        shopping_links = get_shopping_links(skin_tone_data['tone'], gender)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'skin_tone': skin_tone_data,
            'recommendations': recommendations,
            'shopping_links': shopping_links
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/shopping')
def shopping():
    return render_template('shopping.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
