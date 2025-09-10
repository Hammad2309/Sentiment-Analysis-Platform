"""
Language Detection Module
Handles automatic language detection for input text
"""

from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException
import streamlit as st

# Set seed for consistent results
DetectorFactory.seed = 0

class LanguageDetector:
    def __init__(self):
        self.language_names = {
            'en': 'English',
            'es': 'Spanish', 
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'zh': 'Chinese',
            'ja': 'Japanese',
            'ko': 'Korean',
            'ar': 'Arabic',
            'hi': 'Hindi',
            'nl': 'Dutch',
            'sv': 'Swedish',
            'da': 'Danish',
            'no': 'Norwegian',
            'fi': 'Finnish',
            'pl': 'Polish',
            'tr': 'Turkish',
            'th': 'Thai'
        }
    
    def detect_language(self, text):
        """
        Detect the language of input text
        
        Args:
            text (str): Input text to analyze
            
        Returns:
            tuple: (language_code, language_name, confidence)
        """
        try:
            if not text or len(text.strip()) < 10:
                return None, "Text too short for detection", 0.0
            
            # Detect language
            lang_code = detect(text)
            lang_name = self.language_names.get(lang_code, f"Unknown ({lang_code})")
            
            # Simple confidence estimation based on text length
            confidence = min(0.95, 0.5 + (len(text) / 1000) * 0.4)
            
            return lang_code, lang_name, confidence
            
        except LangDetectException as e:
            st.error(f"Language detection failed: {str(e)}")
            return None, "Detection failed", 0.0
        except Exception as e:
            st.error(f"Unexpected error in language detection: {str(e)}")
            return None, "Error occurred", 0.0
    
    def get_supported_languages(self):
        """Return list of supported languages"""
        return list(self.language_names.items())