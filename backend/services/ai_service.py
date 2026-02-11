from groq import Groq
import os
from dotenv import load_dotenv
import json
import re

load_dotenv()

groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))

STYLE_DESCRIPTIONS = {
    'Minimalist': 'clean lines, neutral colors, simple silhouettes',
    'Bold': 'vibrant colors, statement pieces, eye-catching patterns',
    'Streetwear': 'urban, casual, trendy, comfortable',
    'Luxury': 'high-end, sophisticated, premium fabrics',
    'Vintage': 'retro, classic, timeless pieces',
    'Ethnic': 'traditional, cultural, heritage-inspired',
    'Casual Chic': 'effortlessly stylish, comfortable yet polished',
    'Sporty': 'athletic, functional, performance-oriented'
}

MOOD_DESCRIPTIONS = {
    'Confident': 'bold colors, structured pieces, power dressing',
    'Romantic': 'soft fabrics, pastel tones, flowing silhouettes',
    'Professional': 'tailored, polished, business-appropriate',
    'Relaxed': 'comfortable, easy-going, soft textures',
    'Party Mood': 'glamorous, festive, attention-grabbing',
    'Creative': 'artistic, unique, expressive',
    'Powerful': 'strong silhouettes, commanding presence, bold choices'
}

def generate_styling_recommendations(
    skin_tone_data: dict,
    gender: str,
    style_preference: str,
    mood: str
) -> dict:
    """
    Generate comprehensive styling recommendations using Groq AI
    """
    try:
        tone = skin_tone_data.get('tone', 'Medium')
        rgb = skin_tone_data.get('rgb', 'rgb(180, 150, 120)')
        r = skin_tone_data.get('r', 180)
        g = skin_tone_data.get('g', 150)
        b = skin_tone_data.get('b', 120)
        
        style_desc = STYLE_DESCRIPTIONS.get(style_preference, style_preference)
        mood_desc = MOOD_DESCRIPTIONS.get(mood, mood)
        
        prompt = f"""You are an expert fashion stylist and color consultant. Provide detailed, personalized styling recommendations.

CLIENT PROFILE:
- Skin Tone: {tone} (RGB: {r}, {g}, {b})
- Gender: {gender}
- Style Preference: {style_preference} ({style_desc})
- Current Mood: {mood} ({mood_desc})

Provide comprehensive recommendations in the following format:

**STYLE MATCH SCORE: [0-100]%**
Rate how well this combination works.

**COLOR PALETTE:**
Primary Colors: [list 3-4 specific colors with hex codes]
Secondary Colors: [list 3-4 specific colors with hex codes]
Accent Colors: [list 2-3 specific colors with hex codes]
Colors to Avoid: [list 2-3 colors with reasoning]

**FORMAL OUTFIT:**
Top: [specific item, color, fabric]
Bottom: [specific item, color, fabric]
Shoes: [specific type, color]
Accessories: [2-3 specific items]
Why it works: [brief explanation]

**CASUAL OUTFIT:**
Top: [specific item, color, fabric]
Bottom: [specific item, color, fabric]
Shoes: [specific type, color]
Accessories: [2-3 specific items]
Why it works: [brief explanation]

**PARTY/EVENT OUTFIT:**
Top: [specific item, color, fabric]
Bottom: [specific item, color, fabric]
Shoes: [specific type, color]
Accessories: [2-3 specific items]
Why it works: [brief explanation]

**HAIRSTYLE RECOMMENDATIONS:**
Style 1: [name and description]
Style 2: [name and description]
Hair Color Suggestions: [if applicable]
Maintenance Tips: [brief tips]

**ACCESSORIES GUIDE:**
Jewelry: [metal colors, stone colors, styles]
Bags: [colors, styles, materials]
Watches: [styles and colors]
Sunglasses: [frame shapes and colors]

**TREND INSIGHTS:**
Current Trends: [2-3 relevant trends for 2026]
How to Incorporate: [specific suggestions]

**FABRIC RECOMMENDATIONS:**
Best Fabrics: [list with reasoning]
Textures to Try: [specific suggestions]

**STYLING TIPS:**
- [3-5 specific, actionable tips based on their profile]

**WHY THIS WORKS:**
[Detailed explanation of why these recommendations complement their skin tone, style preference, and mood]

Keep recommendations specific, practical, and trend-aware for 2026."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.7,
            timeout=90
        )
        
        recommendations_text = response.choices[0].message.content
        
        # Extract style match score
        score_match = re.search(r'STYLE MATCH SCORE:\s*(\d+)', recommendations_text)
        style_match_score = int(score_match.group(1)) if score_match else 85
        
        # Extract color palette
        color_palette = extract_color_palette(recommendations_text)
        
        return {
            'success': True,
            'recommendations': recommendations_text,
            'style_match_score': style_match_score,
            'color_palette': color_palette,
            'model_used': 'llama-3.3-70b-versatile'
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': f'AI recommendation failed: {str(e)}'
        }

def extract_color_palette(text: str) -> dict:
    """Extract color palette from recommendations text"""
    try:
        palette = {
            'primary': [],
            'secondary': [],
            'accent': [],
            'avoid': []
        }
        
        # Simple extraction - look for hex codes
        hex_pattern = r'#[0-9A-Fa-f]{6}'
        hex_colors = re.findall(hex_pattern, text)
        
        if hex_colors:
            # Distribute colors
            palette['primary'] = hex_colors[:3] if len(hex_colors) >= 3 else hex_colors
            palette['secondary'] = hex_colors[3:6] if len(hex_colors) >= 6 else []
            palette['accent'] = hex_colors[6:8] if len(hex_colors) >= 8 else []
        
        return palette
        
    except Exception:
        return {
            'primary': ['#667eea', '#764ba2', '#f093fb'],
            'secondary': ['#4facfe', '#00f2fe', '#43e97b'],
            'accent': ['#fa709a', '#fee140']
        }

def get_shopping_recommendations(
    skin_tone: str,
    gender: str,
    style_preference: str,
    mood: str
) -> dict:
    """Generate curated shopping links based on user profile"""
    
    base_links = {
        'amazon': 'https://www.amazon.in/s?k=',
        'myntra': 'https://www.myntra.com/search?q=',
        'zara': 'https://www.zara.com/in/en/search?searchTerm='
    }
    
    # Generate search terms based on profile
    if gender.lower() == 'male':
        categories = {
            'shirts': f'{gender}+{style_preference}+shirts',
            'pants': f'{gender}+{style_preference}+trousers',
            'shoes': f'{gender}+{style_preference}+shoes',
            'accessories': f'{gender}+watches+{style_preference}'
        }
    else:
        categories = {
            'dresses': f'{gender}+{style_preference}+dresses',
            'tops': f'{gender}+{style_preference}+tops',
            'shoes': f'{gender}+{style_preference}+heels',
            'accessories': f'{gender}+jewelry+{style_preference}'
        }
    
    shopping_links = {}
    for category, search_term in categories.items():
        shopping_links[category] = {
            'amazon': base_links['amazon'] + search_term.replace(' ', '+'),
            'myntra': base_links['myntra'] + search_term.replace(' ', '+'),
            'zara': base_links['zara'] + search_term.replace('+', '%20')
        }
    
    return shopping_links
