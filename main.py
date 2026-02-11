from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
import os
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import base64
from dotenv import load_dotenv

# Import backend modules
from backend.models import User, StylingHistory, init_db, SessionLocal
from backend.utils import (
    create_access_token, verify_token, hash_password, verify_password,
    detect_skin_tone, validate_image
)
from backend.services.ai_service_simple import generate_styling_recommendations, get_shopping_recommendations

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_DAILY_USAGE'] = int(os.getenv('MAX_DAILY_USAGE', 10))

# Create necessary folders
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/avatars', exist_ok=True)

# Initialize database
init_db()

# ==================== HELPER FUNCTIONS ====================

def get_current_user():
    """Get current logged-in user from session"""
    if 'user_id' not in session:
        return None
    
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == session['user_id']).first()
        return user
    finally:
        db.close()

def check_daily_limit(user):
    """Check if user has exceeded daily usage limit"""
    if not user:
        return False
    
    today = datetime.utcnow().date()
    last_usage = user.last_usage_date
    
    if last_usage and last_usage.date() == today:
        return user.daily_usage_count >= app.config['MAX_DAILY_USAGE']
    
    return False

def increment_usage(user):
    """Increment user's daily usage count"""
    db = SessionLocal()
    try:
        today = datetime.utcnow().date()
        
        if user.last_usage_date and user.last_usage_date.date() == today:
            user.daily_usage_count += 1
        else:
            user.daily_usage_count = 1
        
        user.last_usage_date = datetime.utcnow()
        db.commit()
    finally:
        db.close()

# ==================== ROUTES ====================

@app.route('/')
def index():
    user = get_current_user()
    return render_template('home.html', user=user)

@app.route('/home')
def home():
    user = get_current_user()
    return render_template('home.html', user=user)

# ==================== AUTHENTICATION ====================

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        try:
            data = request.get_json()
            name = data.get('name')
            email = data.get('email')
            password = data.get('password')
            gender = data.get('gender', '')
            
            # Validate inputs
            if not name or not email or not password:
                return jsonify({'success': False, 'message': 'All fields are required'}), 400
            
            # Truncate password to 72 characters
            if len(password) > 72:
                password = password[:72]
            
            db = SessionLocal()
            try:
                # Check if user exists
                existing_user = db.query(User).filter(User.email == email).first()
                if existing_user:
                    return jsonify({'success': False, 'message': 'Email already registered'})
                
                # Create new user
                try:
                    password_hash = hash_password(password)
                except Exception as hash_error:
                    print(f"Password hashing error: {str(hash_error)}")
                    return jsonify({'success': False, 'message': 'Error processing password. Please try a different password.'}), 500
                
                new_user = User(
                    email=email,
                    username=name,
                    password_hash=password_hash,
                    gender=gender,
                    created_at=datetime.utcnow()
                )
                db.add(new_user)
                db.commit()
                db.refresh(new_user)
                
                # Set session
                session['user_id'] = new_user.id
                session['username'] = new_user.username
                session['email'] = new_user.email
                
                return jsonify({'success': True, 'message': 'Account created successfully!'})
                
            except Exception as db_error:
                db.rollback()
                print(f"Database error: {str(db_error)}")
                return jsonify({'success': False, 'message': f'Database error: {str(db_error)}'}), 500
            finally:
                db.close()
                
        except Exception as e:
            print(f"Signup error: {str(e)}")
            return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.email == email).first()
            
            if user and verify_password(password, user.password_hash):
                # Update last login
                user.last_login = datetime.utcnow()
                db.commit()
                
                # Set session
                session['user_id'] = user.id
                session['username'] = user.username
                session['email'] = user.email
                
                return jsonify({'success': True, 'message': 'Login successful!'})
            else:
                return jsonify({'success': False, 'message': 'Invalid email or password'})
                
        finally:
            db.close()
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# ==================== MAIN FEATURES ====================

@app.route('/tryit')
def tryit():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Check daily limit
    limit_exceeded = check_daily_limit(user)
    remaining = app.config['MAX_DAILY_USAGE'] - (user.daily_usage_count if user.last_usage_date and user.last_usage_date.date() == datetime.utcnow().date() else 0)
    
    return render_template('tryit.html', 
                         user=user, 
                         limit_exceeded=limit_exceeded,
                         remaining=remaining)

@app.route('/analyze', methods=['POST'])
def analyze():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'error': 'Please login first'}), 401
    
    # Check daily limit
    if check_daily_limit(user):
        return jsonify({'success': False, 'error': 'Daily usage limit exceeded. Try again tomorrow!'}), 429
    
    try:
        # Get form data
        image_file = request.files.get('image')
        gender = request.form.get('gender', user.gender or 'Male')
        style_preference = request.form.get('style_preference', 'Casual Chic')
        mood = request.form.get('mood', 'Confident')
        
        if not image_file:
            return jsonify({'success': False, 'error': 'No image provided'}), 400
        
        # Read and validate image
        image_data = image_file.read()
        is_valid, message = validate_image(image_data, image_file.filename)
        
        if not is_valid:
            return jsonify({'success': False, 'error': message}), 400
        
        # Detect skin tone
        skin_tone_data = detect_skin_tone(image_data)
        
        if 'error' in skin_tone_data:
            return jsonify({'success': False, 'error': skin_tone_data['error']}), 500
        
        # Generate AI recommendations
        ai_result = generate_styling_recommendations(
            skin_tone_data,
            gender,
            style_preference,
            mood
        )
        
        if not ai_result['success']:
            return jsonify({'success': False, 'error': ai_result['error']}), 500
        
        # Get shopping links with color-specific searches
        shopping_links = get_shopping_recommendations(
            skin_tone_data['tone'],
            gender,
            style_preference,
            mood,
            ai_result['recommendations'],
            ai_result['color_palette']  # Pass the color palette
        )
        
        # Save to history
        db = SessionLocal()
        try:
            history_entry = StylingHistory(
                user_id=user.id,
                skin_tone_category=skin_tone_data['tone'],
                skin_tone_rgb=skin_tone_data['rgb'],
                gender=gender,
                style_preference=style_preference,
                mood=mood,
                recommendations=ai_result['recommendations'],
                color_palette=ai_result['color_palette'],
                style_match_score=ai_result['style_match_score']
            )
            db.add(history_entry)
            db.commit()
            
            # Increment usage
            increment_usage(user)
            
        finally:
            db.close()
        
        return jsonify({
            'success': True,
            'skin_tone': skin_tone_data,
            'gender': gender,
            'recommendations': ai_result['recommendations'],
            'style_match_score': ai_result['style_match_score'],
            'color_palette': ai_result['color_palette'],
            'shopping_links': shopping_links
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== USER PROFILE & HISTORY ====================

@app.route('/profile')
def profile():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    db = SessionLocal()
    try:
        history = db.query(StylingHistory).filter(
            StylingHistory.user_id == user.id
        ).order_by(StylingHistory.created_at.desc()).limit(10).all()
        
        return render_template('profile.html', user=user, history=history)
    finally:
        db.close()

@app.route('/history')
def history():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    db = SessionLocal()
    try:
        history_items = db.query(StylingHistory).filter(
            StylingHistory.user_id == user.id
        ).order_by(StylingHistory.created_at.desc()).all()
        
        return render_template('history.html', user=user, history=history_items)
    finally:
        db.close()

@app.route('/update_profile', methods=['POST'])
def update_profile():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    
    db = SessionLocal()
    try:
        db_user = db.query(User).filter(User.id == user.id).first()
        
        if 'username' in data:
            db_user.username = data['username']
            session['username'] = data['username']
        
        if 'gender' in data:
            db_user.gender = data['gender']
        
        if 'style_preference' in data:
            db_user.style_preference = data['style_preference']
        
        if 'theme_preference' in data:
            db_user.theme_preference = data['theme_preference']
        
        db.commit()
        
        return jsonify({'success': True, 'message': 'Profile updated successfully'})
        
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@app.route('/rate_recommendation', methods=['POST'])
def rate_recommendation():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    history_id = data.get('history_id')
    rating = data.get('rating')
    feedback = data.get('feedback', '')
    
    db = SessionLocal()
    try:
        history_entry = db.query(StylingHistory).filter(
            StylingHistory.id == history_id,
            StylingHistory.user_id == user.id
        ).first()
        
        if history_entry:
            history_entry.rating = rating
            history_entry.feedback = feedback
            db.commit()
            return jsonify({'success': True, 'message': 'Thank you for your feedback!'})
        else:
            return jsonify({'success': False, 'error': 'History entry not found'}), 404
            
    finally:
        db.close()

# ==================== OTHER PAGES ====================

@app.route('/about')
def about():
    user = get_current_user()
    return render_template('about.html', user=user)

@app.route('/features')
def features():
    user = get_current_user()
    return render_template('features.html', user=user)

@app.route('/shopping')
def shopping():
    user = get_current_user()
    return render_template('shopping.html', user=user)

# ==================== API ENDPOINTS ====================

@app.route('/api/user/stats')
def user_stats():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = SessionLocal()
    try:
        total_analyses = db.query(StylingHistory).filter(
            StylingHistory.user_id == user.id
        ).count()
        
        avg_score = db.query(StylingHistory).filter(
            StylingHistory.user_id == user.id,
            StylingHistory.style_match_score.isnot(None)
        ).with_entities(StylingHistory.style_match_score).all()
        
        avg_score_value = sum([s[0] for s in avg_score]) / len(avg_score) if avg_score else 0
        
        return jsonify({
            'total_analyses': total_analyses,
            'average_score': round(avg_score_value, 1),
            'daily_remaining': app.config['MAX_DAILY_USAGE'] - user.daily_usage_count
        })
        
    finally:
        db.close()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
