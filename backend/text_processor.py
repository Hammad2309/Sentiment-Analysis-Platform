"""
Text Processing Backend Module
Handles text cleaning, language detection, summarization, and sentiment analysis
"""

import re
from textblob import TextBlob
from config.settings import AppConfig

class TextProcessor:
    def __init__(self):
        self.config = AppConfig()
        
    def clean_text(self, text):
        """Clean and preprocess text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Check minimum length
        if len(text) < self.config.MIN_TEXT_LENGTH:
            return None
        
        # Limit text length for processing
        if len(text) > self.config.MAX_TEXT_LENGTH:
            text = text[:self.config.MAX_TEXT_LENGTH] + "..."
        
        return text
    
    def detect_language(self, text):
        """Detect language using keyword matching"""
        try:
            text_lower = text.lower()
            scores = {}
            
            for language, keywords in self.config.SUPPORTED_LANGUAGES.items():
                score = sum(1 for keyword in keywords if keyword in text_lower)
                scores[language] = score
            
            if not scores or max(scores.values()) == 0:
                return "Unknown", 0.5
            
            detected_language = max(scores, key=scores.get)
            confidence = min(0.95, scores[detected_language] / 10 + 0.6)
            
            return detected_language, confidence
            
        except Exception as e:
            print(f"Language detection error: {e}")
            return "Unknown", 0.0
    
    def extract_summary(self, text):
        """Extract key sentences for summary"""
        try:
            # Split into sentences
            sentences = [s.strip() for s in re.split(r'[.!?]+', text) if len(s.strip()) > 20]
            
            if len(sentences) <= self.config.SUMMARY_SENTENCES:
                return text
            
            # Score sentences by length and position
            scored_sentences = []
            for i, sentence in enumerate(sentences):
                # Favor longer sentences and those at the beginning
                length_score = len(sentence.split())
                position_score = (len(sentences) - i) * 0.1
                total_score = length_score + position_score
                scored_sentences.append((total_score, sentence, i))
            
            # Get top sentences
            scored_sentences.sort(reverse=True)
            top_sentences = scored_sentences[:self.config.SUMMARY_SENTENCES]
            
            # Sort by original order to maintain flow
            top_sentences.sort(key=lambda x: x[2])
            
            # Join sentences
            summary = '. '.join([s[1] for s in top_sentences]) + '.'
            return summary
            
        except Exception as e:
            print(f"Summarization error: {e}")
            return "Failed to generate summary."
    
    def analyze_sentiment(self, text):
        """Analyze sentiment using TextBlob"""
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                sentiment = "Positive"
                emoji = "😊"
            elif polarity < -0.1:
                sentiment = "Negative"
                emoji = "😞"
            else:
                sentiment = "Neutral"
                emoji = "😐"
            
            confidence = min(0.95, abs(polarity) + 0.6)
            
            return {
                'sentiment': sentiment,
                'confidence': confidence,
                'polarity': polarity,
                'emoji': emoji
            }
            
        except Exception as e:
            print(f"Sentiment analysis error: {e}")
            return {
                'sentiment': 'Unknown',
                'confidence': 0.0,
                'polarity': 0.0,
                'emoji': '❓'
            }
    
    def get_text_statistics(self, original_text, summary):
        """Calculate text statistics"""
        try:
            original_words = len(original_text.split())
            original_chars = len(original_text)
            original_sentences = len([s for s in re.split(r'[.!?]+', original_text) if s.strip()])
            
            summary_words = len(summary.split())
            summary_chars = len(summary)
            
            compression_ratio = (1 - summary_words / original_words) * 100 if original_words > 0 else 0
            
            return {
                'original_words': original_words,
                'original_chars': original_chars,
                'original_sentences': original_sentences,
                'summary_words': summary_words,
                'summary_chars': summary_chars,
                'compression_ratio': compression_ratio
            }
            
        except Exception as e:
            print(f"Statistics calculation error: {e}")
            return {
                'original_words': 0,
                'original_chars': 0,
                'original_sentences': 0,
                'summary_words': 0,
                'summary_chars': 0,
                'compression_ratio': 0
            }
    
    def analyze_text(self, text):
        """Perform comprehensive text analysis"""
        try:
            # Language detection
            language, lang_confidence = self.detect_language(text)
            
            # Text summarization
            summary = self.extract_summary(text)
            
            # Sentiment analysis
            sentiment_data = self.analyze_sentiment(text)
            
            # Text statistics
            statistics = self.get_text_statistics(text, summary)
            
            return {
                'language': {
                    'detected': language,
                    'confidence': lang_confidence
                },
                'summary': summary,
                'sentiment': sentiment_data,
                'statistics': statistics,
                'status': 'success'
            }
            
        except Exception as e:
            print(f"Text analysis error: {e}")
            return {
                'status': 'error',
                'error_message': str(e)
            }
    
    def get_sample_articles(self):
        """Return sample articles for testing"""
        return {
            "English News - Technology": """
            Scientists at MIT have developed revolutionary battery technology that could extend electric vehicle range by 300%. The breakthrough involves a novel lithium-metal battery design that significantly increases energy density while maintaining safety standards. This development could accelerate the adoption of electric vehicles worldwide and reduce dependence on fossil fuels. The research team expects commercial applications within the next five years. Major automotive manufacturers have already expressed interest in licensing the technology.
            """,
            
            "Spanish News - Environment": """
            El gobierno español ha anunciado nuevas medidas para combatir el cambio climático, incluyendo inversiones masivas en energías renovables. El plan incluye la instalación de paneles solares en edificios públicos y incentivos para vehículos eléctricos. Los expertos consideran que estas medidas podrían reducir las emisiones de carbono del país en un 40% para 2030. La iniciativa ha recibido apoyo de organizaciones ambientales internacionales y promete crear miles de empleos verdes.
            """,
            
            "French News - Technology": """
            La France lance un programme ambitieux d'intelligence artificielle pour moderniser ses services publics. Le projet vise à améliorer l'efficacité administrative et à réduire les délais de traitement des demandes citoyennes. Des algorithmes avancés seront déployés dans les secteurs de la santé, de l'éducation et des transports. Cette initiative pourrait transformer l'expérience des citoyens français avec l'administration publique et positionner le pays comme leader européen en IA.
            """,
            
            "German News - Economy": """
            Deutschland plant massive Investitionen in die digitale Infrastruktur, um die Wirtschaft zu modernisieren. Die Regierung hat ein 50-Milliarden-Euro-Programm angekündigt, das den Ausbau von 5G-Netzen und Glasfaseranschlüssen beschleunigen soll. Experten erwarten, dass diese Maßnahmen die Produktivität deutscher Unternehmen erheblich steigern werden. Das Programm soll auch kleinere Städte und ländliche Gebiete einschließen.
            """
        }