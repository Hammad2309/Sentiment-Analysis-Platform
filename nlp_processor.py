"""
NLP Processing Module
Handles text summarization and sentiment analysis using Hugging Face models
"""

import streamlit as st
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch

class NLPProcessor:
    def __init__(self):
        self.summarizer = None
        self.sentiment_analyzer = None
        self.device = 0 if torch.cuda.is_available() else -1
        
        # Initialize models
        self._load_models()
    
    @st.cache_resource
    def _load_models(_self):
        """Load and cache NLP models"""
        try:
            # Load summarization model (BART for multilingual support)
            _self.summarizer = pipeline(
                "summarization",
                model="facebook/bart-large-cnn",
                device=_self.device
            )
            
            # Load multilingual sentiment analysis model
            _self.sentiment_analyzer = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                device=_self.device
            )
            
            return _self.summarizer, _self.sentiment_analyzer
            
        except Exception as e:
            st.error(f"Error loading NLP models: {str(e)}")
            return None, None
    
    def summarize_text(self, text, max_length=150, min_length=50):
        """
        Generate summary of input text
        
        Args:
            text (str): Input text to summarize
            max_length (int): Maximum summary length
            min_length (int): Minimum summary length
            
        Returns:
            str: Generated summary
        """
        try:
            if not text or len(text.strip()) < 100:
                return "Text too short for meaningful summarization."
            
            # Ensure models are loaded
            if not self.summarizer:
                self.summarizer, _ = self._load_models()
            
            if not self.summarizer:
                return "Summarization model not available."
            
            # Truncate text if too long (BART has token limits)
            max_input_length = 1024
            if len(text) > max_input_length:
                text = text[:max_input_length]
            
            # Generate summary
            summary = self.summarizer(
                text,
                max_length=max_length,
                min_length=min_length,
                do_sample=False,
                truncation=True
            )
            
            return summary[0]['summary_text']
            
        except Exception as e:
            st.error(f"Error in text summarization: {str(e)}")
            return "Failed to generate summary."
    
    def analyze_sentiment(self, text):
        """
        Perform sentiment analysis on input text
        
        Args:
            text (str): Input text to analyze
            
        Returns:
            tuple: (sentiment_label, confidence_score)
        """
        try:
            if not text or len(text.strip()) < 10:
                return "Neutral", 0.0
            
            # Ensure models are loaded
            if not self.sentiment_analyzer:
                _, self.sentiment_analyzer = self._load_models()
            
            if not self.sentiment_analyzer:
                return "Error", 0.0
            
            # Truncate text if too long
            max_input_length = 512
            if len(text) > max_input_length:
                text = text[:max_input_length]
            
            # Perform sentiment analysis
            result = self.sentiment_analyzer(text)
            
            # Map labels to more user-friendly names
            label_mapping = {
                'LABEL_0': 'Negative',
                'LABEL_1': 'Neutral', 
                'LABEL_2': 'Positive',
                'NEGATIVE': 'Negative',
                'NEUTRAL': 'Neutral',
                'POSITIVE': 'Positive'
            }
            
            sentiment_label = label_mapping.get(result[0]['label'], result[0]['label'])
            confidence_score = result[0]['score']
            
            return sentiment_label, confidence_score
            
        except Exception as e:
            st.error(f"Error in sentiment analysis: {str(e)}")
            return "Error", 0.0
    
    def get_sentiment_color(self, sentiment):
        """Return color code for sentiment visualization"""
        color_map = {
            'Positive': '#28a745',  # Green
            'Negative': '#dc3545',  # Red
            'Neutral': '#6c757d',   # Gray
            'Error': '#ffc107'      # Yellow
        }
        return color_map.get(sentiment, '#6c757d')