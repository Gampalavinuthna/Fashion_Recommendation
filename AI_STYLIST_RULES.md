# StyleAI - Professional Fashion Stylist Rules

## AI Behavior Rules Implemented

### 1. Skin Tone-Based Color Recommendations ✅

**Fair Skin:**
- Suggests: Light and soft colors (pastels, light blues, soft pinks, cream, beige, light grays)
- Default hex colors: #E8D5C4, #B8A99A, #F5F5DC, #D3D3D3, #FFE4E1

**Medium/Olive Skin:**
- Suggests: Rich and balanced colors (navy, burgundy, olive green, warm browns, deep teals)
- Default hex colors: #000080, #800020, #556B2F, #8B4513, #008080

**Deep/Dark Skin:**
- Suggests: Bold and bright colors (royal blue, emerald green, bright red, golden yellow, vibrant purple)
- Default hex colors: #4169E1, #50C878, #DC143C, #FFD700, #9370DB

### 2. Gender-Specific Recommendations ✅

**Male Users:**
- Recommends ONLY men's clothing
- Shopping suggestions: "men's formal shirt", "men's trousers", "men's shoes"
- Outfit descriptions use masculine terms

**Female Users:**
- Recommends ONLY women's clothing
- Shopping suggestions: "women's dress", "women's tops", "women's heels"
- Outfit descriptions use feminine terms

### 3. Color Output Format ✅

**NO Technical Values:**
- ❌ No hex codes in text (#RRGGBB)
- ❌ No RGB values (180, 150, 120)
- ❌ No percentages (90%)
- ✅ Only color names (Navy Blue, Burgundy, Cream)

**Simple Language:**
- "Navy blue shirt + Gray trousers + Black shoes"
- Not: "#032B44 top + #333333 bottom + #000000 footwear"

### 4. Outfit Combination Rules ✅

**Based on Displayed Colors:**
- AI recommends outfits using the color combinations shown in the UI
- Three outfit types: Formal, Casual, Party
- Each outfit has: Top color, Bottom color, Shoe color

**Example Format:**
```
FORMAL OUTFIT:
Navy blue shirt + Gray trousers + Black shoes
Perfect for: Office meetings and professional events
```

### 5. Shopping Integration ✅

**Platform-Specific Suggestions:**
Each outfit includes shopping search terms for:
- Amazon
- Myntra
- Zara

**Format:**
```
🛍️ Shopping:
Amazon: "Navy blue men's formal shirt"
Myntra: "Gray men's formal trousers"
Zara: "Black men's formal shoes"
```

**Rules:**
- Match recommended color combinations
- Match user's gender
- Match outfit type (formal/casual/party)

### 6. Personalization ✅

**Different Recommendations for Different Users:**
- Fair skin gets different colors than dark skin
- Male users get different items than female users
- Style preference influences recommendations
- Mood affects outfit suggestions

**Temperature Setting:**
- Set to 0.8 for more variety in responses
- Ensures different users get unique recommendations

## AI Prompt Structure

```
CLIENT PROFILE:
- Gender: [Male/Female]
- Skin Tone: [Fair/Medium/Olive/Deep]
- Style: [Minimalist/Bold/Streetwear/etc.]
- Mood: [Confident/Romantic/Professional/etc.]

SKIN TONE ANALYSIS:
For [tone] skin tone, recommend [specific color guidance]

OUTPUT FORMAT:
✨ BEST COLORS FOR YOUR [TONE] SKIN TONE:
Wear: [Color1], [Color2], [Color3]

❌ COLORS TO AVOID:
Avoid: [Color1], [Color2]

👔 FORMAL OUTFIT:
[Color1] shirt + [Color2] trousers + [Color3] shoes
🛍️ Shopping: [Platform-specific suggestions]

👕 CASUAL OUTFIT:
[Similar format]

🎉 PARTY OUTFIT:
[Similar format]

💡 WHY THESE WORK:
[Explanation]
```

## Response Examples

### Example 1: Fair Skin, Male
```
✨ BEST COLORS FOR YOUR FAIR SKIN TONE:
Wear: Light Blue, Beige, Soft Gray
(These colors complement your skin beautifully)

❌ COLORS TO AVOID:
Avoid: Neon Yellow, Bright Orange
(These may wash out your complexion)

👔 FORMAL OUTFIT:
Light blue shirt + Beige trousers + Brown shoes
Perfect for: Office meetings and professional events

🛍️ Shopping:
Amazon: "Light blue men's formal shirt"
Myntra: "Beige men's formal trousers"
Zara: "Brown men's formal shoes"
```

### Example 2: Deep Skin, Female
```
✨ BEST COLORS FOR YOUR DEEP SKIN TONE:
Wear: Royal Blue, Emerald Green, Golden Yellow
(These colors complement your skin beautifully)

❌ COLORS TO AVOID:
Avoid: Pale Pink, Light Beige
(These may wash out your complexion)

👔 FORMAL OUTFIT:
Royal blue blouse + Black pencil skirt + Gold heels
Perfect for: Office meetings and professional events

🛍️ Shopping:
Amazon: "Royal blue women's formal blouse"
Myntra: "Black women's pencil skirt"
Zara: "Gold women's formal heels"
```

## Technical Implementation

### Backend (ai_service_simple.py)
- Analyzes skin tone (Fair/Medium/Olive/Deep)
- Determines appropriate color palette
- Generates gender-specific recommendations
- Provides shopping search terms
- Returns hex colors for visual display (circles)

### Frontend (tryit.html)
- Displays color circles with names
- Shows outfit images from Unsplash
- Extracts colors from AI text
- Displays shopping links by gender

### Color Extraction
- AI provides color names in text
- Frontend extracts hex codes for circles
- Color name mapping converts hex to names
- Visual circles show actual colors

## Benefits

1. **Personalized**: Different recommendations for different skin tones
2. **Gender-Appropriate**: Only relevant clothing suggestions
3. **Professional**: Clear, actionable fashion advice
4. **Shoppable**: Direct search terms for major platforms
5. **Visual**: Color circles + outfit images
6. **Human-Friendly**: Simple language, no technical jargon

## Files Modified
- `backend/services/ai_service_simple.py` - Updated AI prompt and logic

## Server Status
Running at: http://127.0.0.1:5000

## Testing Scenarios

Test with different combinations:
1. Fair skin + Male → Light colors, men's clothing
2. Deep skin + Female → Bold colors, women's clothing
3. Medium skin + Male → Rich colors, men's clothing
4. Olive skin + Female → Balanced colors, women's clothing

Each should produce DIFFERENT recommendations!
