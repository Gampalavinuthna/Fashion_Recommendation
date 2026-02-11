# StyleAI - AI-Powered Fashion Styling Advisor

StyleAI is an intelligent fashion styling platform that leverages Groq's LLaMA 3.3 70B AI model to provide comprehensive personal styling recommendations based on skin tone analysis and user preferences.

## Features

- 🎨 **Skin Tone Detection**: Advanced face detection and color analysis using OpenCV
- 🤖 **AI-Powered Recommendations**: Personalized styling advice from Groq's LLaMA 3.3 70B model
- 👔 **Gender-Specific Styling**: Tailored recommendations for male and female users
- 🛍️ **Curated Shopping Links**: Direct links to Amazon, Myntra, and Zara
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile devices
- ⚡ **Fast Processing**: Optimized with Groq's high-performance API

## Prerequisites

- Python 3.8 or higher
- Groq API Key (obtain from [https://console.groq.com](https://console.groq.com))
- Git

## Installation

1. **Clone or download the project**
   ```bash
   cd styleai
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Groq API Key**
   
   Edit the `.env` file and add your Groq API key:
   ```
   GROQ_API_KEY=your_actual_groq_api_key_here
   ```

   To get your API key:
   - Visit [https://console.groq.com](https://console.groq.com)
   - Sign up or log in
   - Navigate to API Keys section
   - Create a new API key
   - Copy and paste it into the `.env` file

## Usage

1. **Start the application**
   ```bash
   python app.py
   ```

2. **Open your browser**
   
   Navigate to: `http://localhost:5000`

3. **Upload your photo**
   - Click the upload area or drag and drop your photo
   - Select your gender (Male/Female)
   - Click "Analyze & Get Recommendations"

4. **View results**
   - Skin tone analysis with RGB values
   - Personalized color palette recommendations
   - Outfit suggestions for different occasions
   - Hairstyle recommendations
   - Curated shopping links

## Project Structure

```
styleai/
├── app.py                 # Flask application and core logic
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (API keys)
├── .gitignore            # Git ignore file
├── README.md             # This file
├── templates/
│   ├── index.html        # Main application page
│   └── shopping.html     # Shopping portal page
├── static/               # Static assets (if needed)
└── uploads/              # Temporary upload folder (auto-created)
```

## How It Works

1. **Image Upload**: User uploads a clear facial photograph
2. **Face Detection**: OpenCV detects facial region for accurate analysis
3. **Skin Tone Analysis**: Calculates average RGB values and classifies tone (Fair, Medium, Olive, Deep)
4. **AI Processing**: Groq's LLaMA 3.3 70B generates personalized recommendations
5. **Results Display**: Shows skin tone, styling advice, and shopping links

## Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| MAX_FILE_SIZE | 10MB | Maximum upload file size |
| ALLOWED_EXTENSIONS | png, jpg, jpeg, gif, webp | Supported image formats |
| GROQ_MODEL | llama-3.3-70b-versatile | AI model used |
| MAX_TOKENS | 1200 | Maximum response length |
| TIMEOUT | 90 seconds | API request timeout |
| TEMPERATURE | 0.7 | AI creativity level |

## Troubleshooting

### Common Issues

1. **"No module named 'cv2'"**
   - Solution: `pip install opencv-python`

2. **"Groq API key not found"**
   - Solution: Ensure `.env` file exists with valid `GROQ_API_KEY`

3. **"Face detection failed"**
   - Solution: Use a clear, well-lit frontal photo

4. **Port 5000 already in use**
   - Solution: Change port in `app.py`: `app.run(port=5001)`

## API Endpoints

- `GET /` - Main application page
- `POST /analyze` - Analyze uploaded image
  - Parameters: `image` (file), `gender` (string)
  - Returns: JSON with skin tone, recommendations, shopping links
- `GET /shopping` - Shopping portal page

## Future Enhancements

- [ ] Continuous skin tone mapping (beyond 4 categories)
- [ ] Additional gender options
- [ ] User accounts and styling history
- [ ] Multiple photo uploads for consistency
- [ ] Virtual try-on features
- [ ] Seasonal trend integration
- [ ] Style preference learning
- [ ] Database integration for product catalogs

## Technologies Used

- **Backend**: Flask (Python web framework)
- **AI**: Groq API with LLaMA 3.3 70B model
- **Image Processing**: OpenCV, Pillow
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with gradients and animations

## Security Notes

- Never commit your `.env` file with real API keys
- The `.gitignore` file is configured to exclude sensitive files
- Uploaded images are temporarily stored and deleted after processing
- Maximum file size limit prevents abuse

## License

This project is for educational purposes. Please ensure you comply with:
- Groq API terms of service
- OpenCV license
- Third-party shopping platform terms

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review Groq API documentation: [https://console.groq.com/docs](https://console.groq.com/docs)
3. Check Flask documentation: [https://flask.palletsprojects.com](https://flask.palletsprojects.com)

## Credits

- AI Model: Groq LLaMA 3.3 70B
- Face Detection: OpenCV Haar Cascades
- Shopping Partners: Amazon.in, Myntra, Zara

---

**Note**: This application requires an active internet connection for AI processing through Groq's API.
