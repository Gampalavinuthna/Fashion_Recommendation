from PIL import Image, ImageDraw, ImageFont
import io
import base64
import requests
import hashlib
import urllib.parse

def generate_bitmoji_avatar(skin_tone_rgb: tuple, gender: str, mood: str) -> str:
    """
    Generate a full-body avatar with outfit using DiceBear API
    Returns: Data URL with the avatar SVG
    """
    try:
        r, g, b = skin_tone_rgb
        
        # Create a unique seed based on skin tone and preferences
        seed_string = f"{r}{g}{b}{gender}{mood}"
        seed = hashlib.md5(seed_string.encode()).hexdigest()[:16]
        
        # Map mood to outfit style for visual representation
        mood_to_emoji = {
            'Professional': '💼',
            'Powerful': '👔',
            'Confident': '😎',
            'Party Mood': '🎉',
            'Creative': '🎨',
            'Romantic': '💕',
            'Relaxed': '😌'
        }
        
        outfit_emoji = mood_to_emoji.get(mood, '👤')
        
        # Try full-body avatar styles in order of preference
        # These styles show complete avatars with clothing
        full_body_styles = [
            'personas',      # Full body with various outfits
            'big-smile',     # Full body cartoon style
            'avataaars',     # Popular full body style
            'lorelei',       # Detailed full body (works well for all genders)
            'micah'          # Simple full body
        ]
        
        for style in full_body_styles:
            try:
                base_url = f"https://api.dicebear.com/7.x/{style}/svg"
                
                params = {
                    'seed': seed,
                    'backgroundColor': 'f5f3ff',
                    'size': 400,
                    'radius': 20
                }
                
                # Build URL
                query_string = urllib.parse.urlencode(params)
                avatar_url = f"{base_url}?{query_string}"
                
                print(f"Trying avatar style '{style}': {avatar_url}")
                
                response = requests.get(avatar_url, timeout=8)
                
                if response.status_code == 200 and len(response.content) > 100:
                    svg_content = response.content
                    svg_base64 = base64.b64encode(svg_content).decode('utf-8')
                    print(f"✓ Successfully generated avatar with style: {style}")
                    return f"data:image/svg+xml;base64,{svg_base64}"
                else:
                    print(f"✗ Style '{style}' failed with status {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                print(f"✗ Style '{style}' request failed: {str(e)}")
                continue
        
        # If all API attempts fail, use fallback
        print("All DiceBear styles failed, using fallback avatar")
        return generate_fallback_avatar(seed, gender, mood, outfit_emoji)
        
    except Exception as e:
        print(f"Avatar generation error: {str(e)}")
        return generate_fallback_avatar("default", gender, mood, "👤")

def generate_fallback_avatar(seed: str, gender: str = "Male", mood: str = "Confident", emoji: str = "👤") -> str:
    """
    Generate fallback avatar with emoji representing mood and outfit
    """
    # Select emoji based on mood and gender
    if mood == "Professional" or mood == "Powerful":
        emoji = "👨‍💼" if gender == "Male" else "👩‍💼"
    elif mood == "Party Mood":
        emoji = "🕺" if gender == "Male" else "💃"
    elif mood == "Romantic":
        emoji = "🤵" if gender == "Male" else "👰"
    elif mood == "Creative":
        emoji = "👨‍🎨" if gender == "Male" else "👩‍🎨"
    elif mood == "Relaxed":
        emoji = "🧘‍♂️" if gender == "Male" else "🧘‍♀️"
    else:
        emoji = "👨" if gender == "Male" else "👩"
    
    # Create a nice gradient SVG with emoji
    placeholder_svg = f'''<svg width="400" height="400" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#a78bfa;stop-opacity:1" />
                <stop offset="50%" style="stop-color:#8b5cf6;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#7c3aed;stop-opacity:1" />
            </linearGradient>
            <filter id="shadow">
                <feDropShadow dx="0" dy="4" stdDeviation="8" flood-opacity="0.3"/>
            </filter>
        </defs>
        <rect width="400" height="400" fill="url(#grad)" rx="20"/>
        <circle cx="200" cy="180" r="80" fill="rgba(255,255,255,0.2)" filter="url(#shadow)"/>
        <text x="50%" y="45%" font-size="120" text-anchor="middle" dy=".3em">{emoji}</text>
        <text x="50%" y="75%" font-size="24" text-anchor="middle" fill="white" font-weight="600" font-family="Arial, sans-serif">{mood}</text>
    </svg>'''
    
    svg_base64 = base64.b64encode(placeholder_svg.encode()).decode('utf-8')
    return f"data:image/svg+xml;base64,{svg_base64}"



