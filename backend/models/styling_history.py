from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class StylingHistory(Base):
    __tablename__ = "styling_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Image data
    image_path = Column(String, nullable=True)
    avatar_path = Column(String, nullable=True)
    
    # Skin tone data
    skin_tone_category = Column(String, nullable=False)
    skin_tone_rgb = Column(String, nullable=False)
    
    # User inputs
    gender = Column(String, nullable=False)
    style_preference = Column(String, nullable=False)
    mood = Column(String, nullable=False)
    
    # AI recommendations
    recommendations = Column(Text, nullable=False)
    color_palette = Column(JSON, nullable=True)
    style_match_score = Column(Float, nullable=True)
    
    # User feedback
    rating = Column(Integer, nullable=True)
    feedback = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    user = relationship("User", back_populates="styling_history")

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'image_path': self.image_path,
            'avatar_path': self.avatar_path,
            'skin_tone_category': self.skin_tone_category,
            'skin_tone_rgb': self.skin_tone_rgb,
            'gender': self.gender,
            'style_preference': self.style_preference,
            'mood': self.mood,
            'recommendations': self.recommendations,
            'color_palette': self.color_palette,
            'style_match_score': self.style_match_score,
            'rating': self.rating,
            'feedback': self.feedback,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
