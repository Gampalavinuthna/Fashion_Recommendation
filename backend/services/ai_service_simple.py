from groq import Groq
import os
from dotenv import load_dotenv
import re

load_dotenv()

groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))

def generate_styling_recommendations(skin_tone_data: dict, gender: str, style_preference: str, mood: str) -> dict:
    """Generate personalized fashion styling recommendations based on actual skin tone RGB analysis"""
    try:
        tone = skin_tone_data.get('tone', 'Medium')
        r = skin_tone_data.get('r', 180)
        g = skin_tone_data.get('g', 150)
        b = skin_tone_data.get('b', 120)
        
        # Analyze RGB values to determine undertones and best colors
        # Generate TRULY DYNAMIC colors based on EXACT RGB values and style/mood
        # Each person gets UNIQUE colors calculated from their specific face color
        base_colors = []
        
        # Calculate hue, saturation, and lightness from RGB
        r_norm = r / 255.0
        g_norm = g / 255.0
        b_norm = b / 255.0
        
        max_rgb = max(r_norm, g_norm, b_norm)
        min_rgb = min(r_norm, g_norm, b_norm)
        diff = max_rgb - min_rgb
        
        # Calculate hue (0-360)
        if diff == 0:
            hue = 0
        elif max_rgb == r_norm:
            hue = 60 * (((g_norm - b_norm) / diff) % 6)
        elif max_rgb == g_norm:
            hue = 60 * (((b_norm - r_norm) / diff) + 2)
        else:
            hue = 60 * (((r_norm - g_norm) / diff) + 4)
        
        # Determine undertone based on hue and RGB dominance
        red_dominance = r - avg_rgb
        blue_dominance = b - avg_rgb
        
        if red_dominance > 10 and red_dominance > blue_dominance:
            undertone = "warm"
            # Warm undertones: Use complementary warm colors based on their specific hue
            # Generate colors by rotating around the color wheel from their skin hue
            base_hues = [
                (hue + 30) % 360,   # Slightly warmer
                (hue + 60) % 360,   # Orange direction
                (hue + 120) % 360,  # Complementary green
                (hue + 180) % 360,  # Opposite (cool accent)
                (hue - 30) % 360    # Slightly cooler warm
            ]
            avoid_hues = [(hue + 240) % 360, (hue + 270) % 360]  # Cool blues/purples
            
        elif blue_dominance > 10 and blue_dominance > red_dominance:
            undertone = "cool"
            # Cool undertones: Use complementary cool colors
            base_hues = [
                (hue + 200) % 360,  # Blue direction
                (hue + 240) % 360,  # Purple direction
                (hue + 280) % 360,  # Pink direction
                (hue + 160) % 360,  # Teal direction
                (hue + 120) % 360   # Green accent
            ]
            avoid_hues = [(hue + 30) % 360, (hue + 60) % 360]  # Warm oranges
            
        else:
            undertone = "neutral"
            # Neutral: Can wear anything - use varied hues
            base_hues = [
                (hue + 0) % 360,    # Their natural hue
                (hue + 90) % 360,   # Quarter turn
                (hue + 180) % 360,  # Opposite
                (hue + 270) % 360,  # Three quarters
                (hue + 45) % 360    # Offset
            ]
            avoid_hues = []  # No restrictions
        
        # Adjust saturation and lightness based on skin brightness and style/mood
        if avg_rgb > 160:  # Fair skin
            base_saturation = 0.6  # Softer colors
            base_lightness = 0.65
        elif avg_rgb < 100:  # Deep skin
            base_saturation = 0.8  # Rich, vibrant colors
            base_lightness = 0.45
        else:  # Medium skin
            base_saturation = 0.7
            base_lightness = 0.55
        
        # Adjust based on MOOD
        if mood.lower() in ['party mood', 'powerful', 'confident']:
            base_saturation = min(1.0, base_saturation + 0.2)  # More vibrant
            base_lightness = max(0.4, base_lightness - 0.05)   # Slightly deeper
        elif mood.lower() in ['romantic', 'relaxed']:
            base_saturation = max(0.4, base_saturation - 0.1)  # Softer
            base_lightness = min(0.7, base_lightness + 0.1)    # Lighter
        
        # Adjust based on STYLE
        if style_preference.lower() in ['bold', 'luxury']:
            base_saturation = min(1.0, base_saturation + 0.15)
        elif style_preference.lower() in ['minimalist', 'casual chic']:
            base_saturation = max(0.3, base_saturation - 0.2)
        
        # Convert hues to RGB colors
        def hsl_to_rgb(h, s, l):
            c = (1 - abs(2 * l - 1)) * s
            x = c * (1 - abs((h / 60) % 2 - 1))
            m = l - c / 2
            
            if 0 <= h < 60:
                r_prime, g_prime, b_prime = c, x, 0
            elif 60 <= h < 120:
                r_prime, g_prime, b_prime = x, c, 0
            elif 120 <= h < 180:
                r_prime, g_prime, b_prime = 0, c, x
            elif 180 <= h < 240:
                r_prime, g_prime, b_prime = 0, x, c
            elif 240 <= h < 300:
                r_prime, g_prime, b_prime = x, 0, c
            else:
                r_prime, g_prime, b_prime = c, 0, x
            
            r_final = int((r_prime + m) * 255)
            g_final = int((g_prime + m) * 255)
            b_final = int((b_prime + m) * 255)
            
            return f'#{r_final:02X}{g_final:02X}{b_final:02X}'
        
        # Generate the color palette
        for hue_val in base_hues:
            color_hex = hsl_to_rgb(hue_val, base_saturation, base_lightness)
            base_colors.append(color_hex)
        
        # Add white as the 6th color
        base_colors.append('#FFFFFF')
        
        # Generate avoid colors
        avoid_colors = []
        for hue_val in avoid_hues:
            color_hex = hsl_to_rgb(hue_val, 0.9, 0.5)
            avoid_colors.append(color_hex)
        
        # Convert hex to color names with better mapping for vibrant colors
        def hex_to_color_name(hex_code):
            # Comprehensive color map including vibrant fashion colors
            color_map = {
                '#E74C3C': 'Vibrant Red', '#F39C12': 'Golden Orange', '#27AE60': 'Emerald Green',
                '#D4AF37': 'Gold', '#8B4513': 'Saddle Brown', '#FFFFFF': 'White',
                '#3498DB': 'Bright Blue', '#9B59B6': 'Purple', '#E91E63': 'Pink',
                '#1ABC9C': 'Turquoise', '#34495E': 'Dark Blue Gray', '#F5F5F5': 'Off White',
                '#FF1493': 'Hot Pink', '#00CED1': 'Cyan', '#FF8C00': 'Dark Orange',
                '#E8B4A0': 'Peach', '#D4A574': 'Caramel', '#C9A88A': 'Tan',
                '#CD853F': 'Peru', '#DAA520': 'Goldenrod', '#A0522D': 'Sienna',
                '#CD5C5C': 'Indian Red', '#BC8F8F': 'Rosy Brown',
                '#B0C4DE': 'Light Steel Blue', '#ADD8E6': 'Light Blue', '#E6E6FA': 'Lavender',
                '#4169E1': 'Royal Blue', '#6A5ACD': 'Slate Blue', '#8A2BE2': 'Blue Violet',
                '#4682B4': 'Steel Blue', '#5F9EA0': 'Cadet Blue', '#708090': 'Slate Gray',
                '#F5DEB3': 'Wheat', '#DEB887': 'Burlywood', '#D2B48C': 'Tan',
                '#8B0000': 'Dark Red', '#006400': 'Dark Green', '#191970': 'Midnight Blue',
                '#696969': 'Dim Gray', '#2F4F4F': 'Dark Slate Gray', '#556B2F': 'Dark Olive Green',
                '#FF6347': 'Tomato', '#FF00FF': 'Magenta', '#00FF00': 'Lime',
                '#F5F5DC': 'Beige', '#000000': 'Black'
            }
            
            # Check for exact match (case insensitive)
            hex_upper = hex_code.upper()
            for known_hex, name in color_map.items():
                if known_hex.upper() == hex_upper:
                    return name
            
            # For adjusted colors, analyze RGB to give descriptive name
            try:
                hex_clean = hex_code.replace('#', '')
                r_val = int(hex_clean[0:2], 16)
                g_val = int(hex_clean[2:4], 16)
                b_val = int(hex_clean[4:6], 16)
                
                brightness = (r_val + g_val + b_val) / 3
                
                # Determine dominant color with better names
                if r_val > g_val + 30 and r_val > b_val + 30:
                    if brightness > 180:
                        return "Coral"
                    elif brightness > 120:
                        return "Crimson"
                    else:
                        return "Burgundy"
                elif g_val > r_val + 30 and g_val > b_val + 30:
                    if brightness > 180:
                        return "Mint Green"
                    elif brightness > 120:
                        return "Forest Green"
                    else:
                        return "Dark Green"
                elif b_val > r_val + 30 and b_val > g_val + 30:
                    if brightness > 180:
                        return "Sky Blue"
                    elif brightness > 120:
                        return "Royal Blue"
                    else:
                        return "Navy"
                elif r_val > 150 and g_val > 100 and b_val < 100:
                    return "Orange"
                elif r_val > 150 and b_val > 150:
                    return "Magenta"
                elif g_val > 150 and b_val > 150:
                    return "Teal"
                else:
                    if brightness > 200:
                        return "Cream"
                    elif brightness > 150:
                        return "Beige"
                    elif brightness > 100:
                        return "Taupe"
                    else:
                        return "Charcoal"
            except:
                return "Custom Color"
        
        # Format color text - handle avoid_colors being empty
        wear_colors_text = f"{base_colors[0]} {hex_to_color_name(base_colors[0])}, {base_colors[1]} {hex_to_color_name(base_colors[1])}, {base_colors[2]} {hex_to_color_name(base_colors[2])}, {base_colors[3]} {hex_to_color_name(base_colors[3])}, {base_colors[4]} {hex_to_color_name(base_colors[4])}"
        
        if avoid_colors:
            avoid_colors_text = f"{avoid_colors[0]} {hex_to_color_name(avoid_colors[0])}, {avoid_colors[1]} {hex_to_color_name(avoid_colors[1])}"
        else:
            avoid_colors_text = "None - all colors suit you!"
        
        gender_term = "women's" if gender.lower() == "female" else "men's"
        
        prompt = f"""You are a friendly fashion stylist talking to a {gender} with {tone} skin tone.

Their skin analysis shows:
- RGB: R={r}, G={g}, B={b}
- Undertone: {undertone}

The best colors for them are: {wear_colors_text}
Colors to avoid: {avoid_colors_text}

Write a SHORT, friendly explanation (2-3 sentences) in a conversational tone explaining:
1. Why these colors look amazing on them
2. How these colors bring out their natural beauty
3. A simple outfit idea they can try

Write like you're talking to a friend, not a textbook. Be warm, encouraging, and easy to understand."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.9
        )
        
        text = response.choices[0].message.content
        
        # Format the final output
        if avoid_colors:
            avoid_section = f"""❌ Colors to Skip:
{avoid_colors_text}

These might not be as flattering, but hey, fashion is about experimenting too!"""
        else:
            avoid_section = """🎉 Great News:
All colors suit your versatile complexion! You have a neutral undertone that works with almost any color palette."""
        
        final_output = f"""✨ Colors That Look Amazing on You:
{wear_colors_text}

These colors complement your {undertone} undertone and bring out the natural warmth in your {tone.lower()} skin tone!

{avoid_section}

---

💡 Why These Colors Work:
{text}"""
        
        # Generate score
        score = 92 + (r % 5)  # Varies by RGB
        
        palette = {
            'primary': base_colors,
            'secondary': avoid_colors,
            'accent': [base_colors[0]]
        }
        
        return {
            'success': True,
            'recommendations': final_output,
            'style_match_score': score,
            'color_palette': palette,
            'model_used': 'llama-3.3-70b-versatile'
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}

def get_shopping_recommendations(skin_tone: str, gender: str, style_preference: str, mood: str, ai_recommendations: str = "", color_palette: dict = None) -> dict:
    """Generate gender-specific shopping links with actual recommended color searches"""
    base = {
        'amazon': 'https://www.amazon.in/s?k=',
        'myntra': 'https://www.myntra.com/',
        'zara': 'https://www.zara.com/in/en/'
    }
    
    # Extract color names from AI recommendations text
    colors = []
    
    # Try to extract from "Colors That Look Amazing" section
    wear_match = re.search(r'(?:Wear:|Colors That Look Amazing on You:)\s*([^\n❌🎉]+)', ai_recommendations, re.IGNORECASE)
    if wear_match:
        color_text = wear_match.group(1)
        # Extract color names that come after hex codes
        # Pattern: #HEXCODE ColorName
        color_matches = re.findall(r'#[0-9A-Fa-f]{6}\s+([A-Za-z\s]+?)(?:,|$|\n)', color_text)
        colors = [c.strip() for c in color_matches if c.strip() and len(c.strip()) > 2][:5]
    
    # Clean up color names - remove common words
    cleaned_colors = []
    skip_words = ['These', 'Wear', 'colors', 'complement', 'your', 'undertone']
    for color in colors:
        words = color.split()
        clean_words = [w for w in words if w not in skip_words]
        if clean_words:
            cleaned_colors.append(' '.join(clean_words))
    
    colors = cleaned_colors[:3] if cleaned_colors else []
    
    # Fallback: use color palette if available
    if len(colors) < 3 and color_palette and 'primary' in color_palette:
        # Map hex to color names
        hex_to_name_map = {
            '#E74C3C': 'Red', '#F39C12': 'Orange', '#27AE60': 'Green',
            '#D4AF37': 'Gold', '#8B4513': 'Brown', '#3498DB': 'Blue',
            '#9B59B6': 'Purple', '#E91E63': 'Pink', '#1ABC9C': 'Turquoise'
        }
        for hex_color in color_palette['primary'][:3]:
            color_name = hex_to_name_map.get(hex_color.upper(), 'Neutral')
            if color_name != 'Neutral':
                colors.append(color_name)
    
    # Final fallback
    if len(colors) < 3:
        colors = ['Red', 'Blue', 'Green']
    
    # Ensure we have at least 3 colors
    while len(colors) < 3:
        colors.append('Black')
    
    # Create separate categories for male and female with VARIED clothing types
    if gender.lower() == 'male':
        male_categories = {
            'Formal_Shirts': {
                'amazon': base['amazon'] + f'{colors[0]}+mens+formal+shirt'.replace(' ', '+'),
                'myntra': base['myntra'] + 'men-formal-shirts',
                'zara': base['zara'] + 'man-shirts-l1152.html'
            },
            'Casual_Tshirts': {
                'amazon': base['amazon'] + f'{colors[1]}+mens+tshirt+casual'.replace(' ', '+'),
                'myntra': base['myntra'] + 'men-tshirts',
                'zara': base['zara'] + 'man-tshirts-l1214.html'
            },
            'Trousers': {
                'amazon': base['amazon'] + f'{colors[2]}+mens+trousers+formal'.replace(' ', '+'),
                'myntra': base['myntra'] + 'men-trousers',
                'zara': base['zara'] + 'man-trousers-l1144.html'
            },
            'Shoes': {
                'amazon': base['amazon'] + f'{colors[0]}+mens+shoes+formal'.replace(' ', '+'),
                'myntra': base['myntra'] + 'men-formal-shoes',
                'zara': base['zara'] + 'man-shoes-l1201.html'
            }
        }
        female_categories = {}
    else:
        male_categories = {}
        female_categories = {
            'Dresses': {
                'amazon': base['amazon'] + f'{colors[0]}+womens+dress+{style_preference}'.replace(' ', '+'),
                'myntra': base['myntra'] + 'women-dresses',
                'zara': base['zara'] + 'woman-dresses-l1066.html'
            },
            'Tops_Blouses': {
                'amazon': base['amazon'] + f'{colors[1]}+womens+top+blouse'.replace(' ', '+'),
                'myntra': base['myntra'] + 'women-tops',
                'zara': base['zara'] + 'woman-tops-l1362.html'
            },
            'Skirts_Trousers': {
                'amazon': base['amazon'] + f'{colors[2]}+womens+skirt+trousers'.replace(' ', '+'),
                'myntra': base['myntra'] + 'women-skirts',
                'zara': base['zara'] + 'woman-trousers-l1335.html'
            },
            'Footwear': {
                'amazon': base['amazon'] + f'{colors[0]}+womens+heels+sandals'.replace(' ', '+'),
                'myntra': base['myntra'] + 'women-heels',
                'zara': base['zara'] + 'woman-shoes-l1251.html'
            }
        }
    
    links = {
        'male': male_categories,
        'female': female_categories
    }
    
    return links
