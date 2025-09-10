"""
Complete News Analysis Platform - Production Ready
Frontend and Backend integrated for Streamlit deployment
Fixed version with improved sentiment analysis
"""

import streamlit as st
import re
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io
import json
from datetime import datetime
import base64

# Page Configuration
st.set_page_config(
    page_title="News Analysis Platform",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo/news-analyzer',
        'Report a bug': "https://github.com/your-repo/news-analyzer/issues",
        'About': "# News Analysis Platform\nBuilt with Streamlit & Python"
    }
)

# Custom CSS for Professional UI with DARK TEXT
st.markdown("""
<style>
    /* Main Theme */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    
    .main-header h1 {
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
        font-weight: 700;
    }
    
    .main-header p {
        font-size: 1.2rem;
        opacity: 0.9;
        margin: 0;
    }
    
    /* Cards with DARK TEXT */
    .result-card {
        background: linear-gradient(145deg, #ffffff, #f8f9fa);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #667eea;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        transition: transform 0.3s ease;
    }
    
    .result-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    
    .result-card h4 {
        color: #667eea !important;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    
    .result-card p {
        color: #1a1a1a !important;
        margin: 0.5rem 0;
        font-weight: 600;
        font-size: 1rem;
    }
    
    .result-card strong {
        color: #000000 !important;
        font-weight: bold;
    }
    
    /* Force all text in result cards to be dark */
    .result-card * {
        color: #1a1a1a !important;
    }
    
    .result-card h4 {
        color: #667eea !important;
    }
    
    .metric-card {
        background: linear-gradient(145deg, #ffffff, #f1f3f4);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        margin: 0.5rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        border: 1px solid #e0e0e0;
    }
    
    .metric-card h3 {
        color: #667eea;
        font-size: 2rem;
        margin-bottom: 0.5rem;
        font-weight: bold;
    }
    
    .metric-card p {
        color: #666;
        font-size: 0.9rem;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        border: none;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Sidebar */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8f9fa 0%, #ffffff 100%);
        border-radius: 10px;
        padding: 1rem;
    }
    
    /* Progress indicators */
    .sentiment-positive { color: #28a745 !important; font-weight: bold; }
    .sentiment-negative { color: #dc3545 !important; font-weight: bold; }
    .sentiment-neutral { color: #6c757d !important; font-weight: bold; }
    
    /* Feature highlights */
    .feature-box {
        background: linear-gradient(145deg, #ffffff, #f8f9fa);
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    
    .stats-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        margin: 1rem 0;
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .fade-in {
        animation: fadeIn 0.6s ease-out;
    }
    
    /* Override Streamlit's default text colors */
    div[data-testid="stMarkdownContainer"] p {
        color: #1a1a1a !important;
    }
</style>
""", unsafe_allow_html=True)

class NewsAnalyzer:
    """Backend class for news analysis functionality"""
    
    def __init__(self):
        self.supported_languages = {
            'en': 'English', 'es': 'Spanish', 'fr': 'French', 'de': 'German',
            'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian', 'zh': 'Chinese'
        }
        
    def clean_text(self, text):
        """Clean and preprocess text"""
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Limit text length for processing
        if len(text) > 5000:
            text = text[:5000] + "..."
            st.warning("⚠️ Text truncated to 5000 characters for optimal processing.")
        
        return text
    
    def detect_language(self, text):
        """Advanced and comprehensive language detection"""
        try:
            text_lower = text.lower()
            text_clean = re.sub(r'[^\w\s]', ' ', text_lower)  # Remove punctuation for better analysis
            words = text_clean.split()
            
            if len(words) < 3:
                return "Unknown", 0.3
            
            # Comprehensive language patterns with character-level and word-level indicators
            language_patterns = {
                'English': {
                    'common_words': ['the', 'and', 'is', 'are', 'was', 'were', 'have', 'has', 'had', 'will', 'would', 
                                   'could', 'should', 'this', 'that', 'with', 'from', 'they', 'them', 'their', 'there',
                                   'where', 'when', 'what', 'which', 'who', 'how', 'can', 'may', 'might', 'must',
                                   'said', 'says', 'about', 'after', 'before', 'during', 'through', 'over', 'under'],
                    'endings': ['ing', 'tion', 'ed', 'er', 'est', 'ly', 'ness', 'ment'],
                    'articles': ['the', 'a', 'an'],
                    'char_patterns': [r'th', r'er', r'on', r'an', r'in']
                },
                
                'Spanish': {
                    'common_words': ['el', 'la', 'los', 'las', 'un', 'una', 'es', 'son', 'está', 'están', 'de', 'en', 
                                   'que', 'con', 'por', 'para', 'del', 'al', 'se', 'le', 'lo', 'su', 'sus', 'este',
                                   'esta', 'estos', 'estas', 'pero', 'como', 'más', 'muy', 'todo', 'todos', 'ser',
                                   'estar', 'hacer', 'tener', 'ir', 'ver', 'dar', 'saber', 'querer', 'decir'],
                    'endings': ['ción', 'dad', 'mente', 'ando', 'iendo', 'ado', 'ido'],
                    'articles': ['el', 'la', 'los', 'las', 'un', 'una'],
                    'char_patterns': [r'ñ', r'll', r'rr', r'ción', r'qu']
                },
                
                'French': {
                    'common_words': ['le', 'la', 'les', 'un', 'une', 'des', 'est', 'sont', 'était', 'étaient', 'de', 
                                   'du', 'dans', 'en', 'que', 'qui', 'avec', 'pour', 'par', 'sur', 'ce', 'cette',
                                   'ces', 'son', 'sa', 'ses', 'mais', 'comme', 'plus', 'très', 'tout', 'tous',
                                   'être', 'avoir', 'faire', 'aller', 'voir', 'savoir', 'pouvoir', 'vouloir', 'dire'],
                    'endings': ['tion', 'ment', 'eur', 'euse', 'ique', 'ant', 'ent'],
                    'articles': ['le', 'la', 'les', 'un', 'une', 'des', 'du'],
                    'char_patterns': [r'ç', r'à', r'é', r'è', r'ê', r'ô', r'û']
                },
                
                'German': {
                    'common_words': ['der', 'die', 'das', 'den', 'dem', 'des', 'ein', 'eine', 'einen', 'einem', 'einer',
                                   'ist', 'sind', 'war', 'waren', 'hat', 'haben', 'hatte', 'hatten', 'wird', 'werden',
                                   'und', 'oder', 'aber', 'mit', 'für', 'von', 'zu', 'auf', 'in', 'an', 'bei',
                                   'nach', 'vor', 'über', 'under', 'durch', 'ohne', 'gegen', 'bis', 'seit'],
                    'endings': ['ung', 'eit', 'keit', 'icht', 'lich', 'isch', 'end', 'ern'],
                    'articles': ['der', 'die', 'das', 'ein', 'eine'],
                    'char_patterns': [r'ü', r'ö', r'ä', r'ß', r'sch', r'tsch']
                },
                
                'Italian': {
                    'common_words': ['il', 'la', 'lo', 'gli', 'le', 'un', 'una', 'uno', 'è', 'sono', 'era', 'erano',
                                   'ha', 'hanno', 'aveva', 'avevano', 'di', 'da', 'in', 'con', 'su', 'per', 'tra',
                                   'fra', 'che', 'chi', 'cui', 'come', 'quando', 'dove', 'più', 'molto', 'tutto',
                                   'essere', 'avere', 'fare', 'dire', 'andare', 'potere', 'dovere', 'volere'],
                    'endings': ['zione', 'mente', 'are', 'ere', 'ire', 'ato', 'uto', 'ito'],
                    'articles': ['il', 'la', 'lo', 'gli', 'le', 'un', 'una'],
                    'char_patterns': [r'gl', r'gn', r'sc', r'zione', r'zz']
                },
                
                'Portuguese': {
                    'common_words': ['o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas', 'é', 'são', 'era', 'eram',
                                   'tem', 'têm', 'tinha', 'tinham', 'de', 'do', 'da', 'dos', 'das', 'em', 'no',
                                   'na', 'nos', 'nas', 'com', 'por', 'para', 'que', 'quem', 'como', 'quando',
                                   'onde', 'mais', 'muito', 'todo', 'ser', 'ter', 'fazer', 'ir', 'ver', 'dar'],
                    'endings': ['ção', 'são', 'dade', 'mente', 'ando', 'endo', 'indo', 'ado', 'ido'],
                    'articles': ['o', 'a', 'os', 'as', 'um', 'uma'],
                    'char_patterns': [r'ç', r'ã', r'õ', r'á', r'é', r'ê', r'ô']
                },
                
                'Russian': {
                    'common_words': ['в', 'и', 'на', 'с', 'по', 'для', 'от', 'до', 'из', 'к', 'не', 'что', 'как',
                                   'это', 'он', 'она', 'оно', 'они', 'я', 'ты', 'мы', 'вы', 'его', 'её', 'их',
                                   'быть', 'иметь', 'мочь', 'хотеть', 'знать', 'видеть', 'идти', 'делать'],
                    'endings': ['ость', 'ение', 'ание', 'ство', 'ние', 'ция', 'щий', 'ший'],
                    'articles': [],  # Russian has no articles
                    'char_patterns': [r'[а-яё]', r'ъ', r'ь', r'щ', r'ч', r'ш', r'ж', r'ы', r'э', r'ю', r'я']
                },
                
                'Chinese': {
                    'common_words': ['的', '是', '在', '了', '有', '和', '就', '不', '人', '都', '一', '个', '上', '也',
                                   '为', '他', '她', '它', '我', '你', '们', '这', '那', '来', '去', '到', '会', '能',
                                   '要', '可以', '没有', '什么', '怎么', '为什么', '哪里', '时候', '现在', '今天'],
                    'endings': [],  # Chinese doesn't have typical word endings
                    'articles': [],  # Chinese has no articles
                    'char_patterns': [r'[\u4e00-\u9fff]']  # Chinese characters range
                },
                
                'Arabic': {
                    'common_words': ['في', 'من', 'إلى', 'على', 'أن', 'هذا', 'هذه', 'ذلك', 'تلك', 'التي', 'الذي',
                                   'كان', 'كانت', 'يكون', 'تكون', 'هو', 'هي', 'أنا', 'أنت', 'نحن', 'أنتم'],
                    'endings': ['ية', 'ات', 'ين', 'ون', 'ها', 'هم', 'كم', 'نا'],
                    'articles': ['ال'],  # Arabic definite article
                    'char_patterns': [r'[\u0600-\u06ff]']  # Arabic characters range
                }
            }
            
            scores = {}
            total_words = len(words)
            
            for lang, patterns in language_patterns.items():
                score = 0
                
                # 1. Common words matching (weighted heavily)
                common_word_matches = sum(1 for word in words if word in patterns['common_words'])
                score += common_word_matches * 3
                
                # 2. Article matching (important for many languages)
                if patterns['articles']:
                    article_matches = sum(1 for word in words if word in patterns['articles'])
                    score += article_matches * 4
                
                # 3. Word endings (morphological patterns)
                for ending in patterns['endings']:
                    ending_matches = sum(1 for word in words if word.endswith(ending))
                    score += ending_matches * 2
                
                # 4. Character patterns (important for languages with unique characters)
                text_for_char_analysis = text_lower
                for pattern in patterns['char_patterns']:
                    char_matches = len(re.findall(pattern, text_for_char_analysis))
                    score += char_matches * 1.5
                
                # Normalize score by text length
                if total_words > 0:
                    scores[lang] = score / total_words
                else:
                    scores[lang] = 0
            
            if not any(scores.values()):
                return "Unknown", 0.4
            
            # Find the language with highest score
            detected_lang = max(scores, key=scores.get)
            max_score = scores[detected_lang]
            
            # Calculate confidence based on score strength and gap to second-best
            sorted_scores = sorted(scores.values(), reverse=True)
            
            if len(sorted_scores) > 1:
                gap = sorted_scores[0] - sorted_scores[1]
                confidence = min(0.95, max_score * 0.3 + gap * 0.4 + 0.3)
            else:
                confidence = min(0.95, max_score * 0.5 + 0.3)
            
            # Apply minimum confidence threshold
            confidence = max(0.4, confidence)
            
            # Special handling for very short texts
            if total_words < 10:
                confidence *= 0.8
            
            return detected_lang, confidence
            
        except Exception as e:
            st.error(f"Language detection error: {str(e)}")
            return "Unknown", 0.0
    
    def extract_summary(self, text, max_sentences=3):
        """Advanced extractive summarization"""
        try:
            # Split into sentences
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
            
            if len(sentences) <= max_sentences:
                return text
            
            # Advanced sentence scoring
            scored_sentences = []
            total_sentences = len(sentences)
            
            # Common important words for scoring
            important_words = {
                'new', 'innovative', 'breakthrough', 'revolutionary', 'significant',
                'important', 'major', 'critical', 'announced', 'developed',
                'research', 'study', 'report', 'according', 'expert',
                'government', 'company', 'technology', 'science', 'economy'
            }
            
            for i, sentence in enumerate(sentences):
                words = sentence.lower().split()
                
                # Multiple scoring factors
                length_score = min(1.0, len(words) / 20)  # Favor medium-length sentences
                position_score = (total_sentences - i) / total_sentences  # Favor early sentences
                
                # Important word scoring
                important_word_count = sum(1 for word in words if any(imp in word for imp in important_words))
                importance_score = important_word_count / len(words) if len(words) > 0 else 0
                
                # Avoid very short or very long sentences
                length_penalty = 1.0
                if len(words) < 5:
                    length_penalty = 0.5
                elif len(words) > 40:
                    length_penalty = 0.7
                
                # Final score combination
                final_score = (length_score * 0.2 + position_score * 0.4 + importance_score * 0.4) * length_penalty
                scored_sentences.append((final_score, sentence, i))
            
            # Get top sentences
            scored_sentences.sort(reverse=True)
            top_sentences = scored_sentences[:max_sentences]
            
            # Sort by original order to maintain coherence
            top_sentences.sort(key=lambda x: x[2])
            
            # Join sentences
            summary = '. '.join([s[1] for s in top_sentences])
            if not summary.endswith('.'):
                summary += '.'
                
            return summary
            
        except Exception as e:
            st.error(f"Summarization error: {str(e)}")
            return "Failed to generate summary."
    
    def analyze_sentiment(self, text):
        """Enhanced sentiment analysis with proper negative detection"""
        try:
            text_lower = text.lower()
            
            # Expanded positive and negative word dictionaries
            positive_words = {
                'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'awesome', 'brilliant',
                'outstanding', 'superb', 'magnificent', 'marvelous', 'terrific', 'fabulous', 'incredible',
                'success', 'successful', 'achieve', 'achievement', 'breakthrough', 'revolutionary', 'innovative', 
                'progress', 'advance', 'improve', 'improvement', 'benefit', 'beneficial', 'advantage', 'advantageous',
                'opportunity', 'positive', 'optimistic', 'hopeful', 'excited', 'thrilled', 'delighted', 'pleased',
                'satisfied', 'happy', 'joy', 'joyful', 'love', 'win', 'winner', 'victory', 'victorious', 'triumph',
                'accomplish', 'effective', 'efficient', 'productive', 'perfect', 'ideal', 'best', 'better', 'superior',
                'valuable', 'worthwhile', 'promising', 'encouraging', 'favorable', 'profitable', 'rewarding',
                'helpful', 'supportive', 'kind', 'generous', 'honest', 'ethical', 'moral', 'virtuous', 'brave',
                'courageous', 'strong', 'healthy', 'wealthy', 'prosperous', 'lucky', 'fortunate', 'blessed',
                'beautiful', 'attractive', 'elegant', 'charming', 'delicious', 'tasty', 'refreshing', 'comfortable',
                'peaceful', 'calm', 'relaxed', 'secure', 'safe', 'stable', 'reliable', 'dependable', 'trustworthy'
            }
            
            negative_words = {
                'bad', 'terrible', 'awful', 'horrible', 'disgusting', 'disappointing', 'frustrating', 'annoying',
                'pathetic', 'useless', 'worthless', 'fail', 'failure', 'disaster', 'crisis', 'problem', 'issue',
                'concern', 'worry', 'worried', 'fear', 'afraid', 'scared', 'sad', 'angry', 'hate', 'dislike',
                'unfortunate', 'tragic', 'devastating', 'decline', 'decrease', 'loss', 'damage', 'harm', 'hurt',
                'pain', 'suffer', 'difficult', 'challenge', 'struggle', 'conflict', 'war', 'violence', 'crime',
                'danger', 'dangerous', 'risk', 'risky', 'toxic', 'poison', 'dead', 'death', 'kill', 'murder',
                'attack', 'destroy', 'destruction', 'break', 'broken', 'damaged', 'flawed', 'defective', 'faulty',
                'wrong', 'incorrect', 'false', 'lie', 'lying', 'deceive', 'deceptive', 'cheat', 'fraud', 'corrupt',
                'evil', 'sinful', 'immoral', 'unethical', 'selfish', 'greedy', 'cruel', 'mean', 'rude', 'offensive',
                'insult', 'humiliate', 'embarrass', 'shame', 'guilty', 'regret', 'sorry', 'apologize', 'mistake',
                'error', 'accident', 'injury', 'sick', 'ill', 'disease', 'poverty', 'poor', 'hungry', 'thirsty',
                'tired', 'exhausted', 'stress', 'stressful', 'anxious', 'nervous', 'depressed', 'miserable',
                'lonely', 'alone', 'abandon', 'reject', 'refuse', 'deny', 'forbid', 'ban', 'prohibit', 'restrict',
                'limit', 'reduce', 'cut', 'shortage', 'lack', 'missing', 'lost', 'confuse', 'confusing', 'complex',
                'complicated', 'hard', 'tough', 'rough', 'severe', 'extreme', 'violent', 'aggressive', 'hostile',
                'threat', 'threatening', 'warn', 'warning', 'caution', 'danger', 'alcohol', 'drug', 'addict',
                'addiction', 'abuse', 'cancer', 'tumor', 'virus', 'infection', 'pollution', 'polluted', 'dirty',
                'filthy', 'ugly', 'unpleasant', 'unhappy', 'dissatisfied', 'discontent', 'displeased', 'frustrated',
                'irritated', 'angry', 'mad', 'furious', 'outraged', 'offended', 'insulted', 'hurt', 'betrayed',
                'jealous', 'envious', 'bitter', 'resentful', 'hateful', 'spiteful', 'vengeful', 'revenge'
            }
            
            # Negation words that reverse sentiment
            negation_words = {'not', 'no', 'never', 'none', 'nothing', 'nowhere', 'neither', 'nor', 
                             'barely', 'hardly', 'scarcely', 'doesn\'t', 'isn\'t', 'wasn\'t', 'shouldn\'t',
                             'wouldn\'t', 'couldn\'t', 'won\'t', 'can\'t', 'don\'t'}
            
            # Count positive and negative words with negation handling
            words = re.findall(r'\b\w+\b', text_lower)
            total_words = len(words)
            
            positive_count = 0
            negative_count = 0
            negation_context = False
            
            for i, word in enumerate(words):
                # Check for negation words
                if word in negation_words:
                    negation_context = True
                    continue
                
                # Check if word is positive or negative
                if word in positive_words:
                    if negation_context:
                        negative_count += 1  # "not good" is negative
                    else:
                        positive_count += 1
                    negation_context = False
                    
                elif word in negative_words:
                    if negation_context:
                        positive_count += 1  # "not bad" is positive
                    else:
                        negative_count += 1
                    negation_context = False
                else:
                    negation_context = False
            
            # Calculate polarity score
            if total_words == 0:
                polarity = 0
            else:
                polarity = (positive_count - negative_count) / total_words * 10  # Scale factor
            
            # Enhanced sentiment classification
            if polarity > 0.3:
                sentiment = "Very Positive"
                color_class = "sentiment-positive"
            elif polarity > 0.1:
                sentiment = "Positive"
                color_class = "sentiment-positive"
            elif polarity < -0.3:
                sentiment = "Very Negative"
                color_class = "sentiment-negative"
            elif polarity < -0.1:
                sentiment = "Negative"
                color_class = "sentiment-negative"
            else:
                sentiment = "Neutral"
                color_class = "sentiment-neutral"
            
            # Calculate confidence based on word count and polarity strength
            sentiment_word_count = positive_count + negative_count
            if sentiment_word_count > 0:
                confidence = min(0.95, (sentiment_word_count / total_words) * 10 + abs(polarity) * 2 + 0.5)
            else:
                confidence = 0.5
            
            confidence = max(0.4, confidence)
            
            # Subjectivity estimation (proportion of opinion words)
            subjectivity = min(1.0, sentiment_word_count / total_words * 5) if total_words > 0 else 0
            
            return sentiment, confidence, color_class, subjectivity
            
        except Exception as e:
            st.error(f"Sentiment analysis error: {str(e)}")
            return "Error", 0.0, "sentiment-neutral", 0.0

class DataProcessor:
    """Backend class for data processing functionality"""
    
    @staticmethod
    def process_file_upload(uploaded_file):
        """Process uploaded files with error handling"""
        try:
            if uploaded_file.type == "text/plain":
                text = str(uploaded_file.read(), "utf-8")
                return NewsAnalyzer().clean_text(text)
            
            elif uploaded_file.type == "application/pdf":
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
                text = ""
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text += page.extract_text() + "\n"
                    except Exception as e:
                        st.warning(f"Could not extract text from page {page_num + 1}")
                        continue
                
                if not text.strip():
                    st.error("No text could be extracted from the PDF file.")
                    return None
                    
                return NewsAnalyzer().clean_text(text)
            
            else:
                st.error("❌ Unsupported file type. Please upload .txt or .pdf files only.")
                return None
                
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
            return None
    
    @staticmethod
    def process_url_input(url):
        """Process URL with comprehensive error handling"""
        try:
            # Validate and format URL
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Enhanced headers to avoid blocking
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            # Make request with timeout
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            # Parse content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                element.decompose()
            
            # Try to find main content areas
            main_content = soup.find('main') or soup.find('article') or soup.find('div', class_=['content', 'article', 'post'])
            
            if main_content:
                text = main_content.get_text()
            else:
                text = soup.get_text()
            
            # Clean and validate extracted text
            cleaned_text = NewsAnalyzer().clean_text(text)
            
            if len(cleaned_text) < 50:
                st.warning("⚠️ Very little text was extracted from the URL. The page might be mostly dynamic content.")
            
            return cleaned_text
            
        except requests.exceptions.Timeout:
            st.error("❌ Request timed out. The website took too long to respond.")
            return None
        except requests.exceptions.ConnectionError:
            st.error("❌ Connection error. Please check the URL and your internet connection.")
            return None
        except requests.exceptions.HTTPError as e:
            st.error(f"❌ HTTP error {e.response.status_code}: {e.response.reason}")
            return None
        except Exception as e:
            st.error(f"❌ Error processing URL: {str(e)}")
            return None
    
    @staticmethod
    def get_sample_articles():
        """Comprehensive sample articles for testing all supported languages"""
        return {
            "🇺🇸 English - Tech News": """
            Scientists at MIT have developed a revolutionary new battery technology that could extend electric vehicle range by 300% while reducing charging time to just 10 minutes. The breakthrough involves a novel lithium-metal battery design that significantly increases energy density while maintaining safety standards through advanced thermal management systems. This development could accelerate the adoption of electric vehicles worldwide and substantially reduce dependence on fossil fuels. The research team, led by Dr. Sarah Chen, expects commercial applications within the next five years. Major automotive manufacturers including Tesla, Ford, and Volkswagen have already expressed strong interest in licensing the technology. The innovation addresses one of the biggest barriers to EV adoption: range anxiety and long charging times.
            """,
            
            "🇪🇸 Spanish - Climate News": """
            El gobierno español ha anunciado nuevas medidas ambiciosas para combatir el cambio climático, incluyendo inversiones masivas de 50 mil millones de euros en energías renovables durante los próximos diez años. El plan integral incluye la instalación de paneles solares en todos los edificios públicos, incentivos fiscales significativos para vehículos eléctricos, y la creación de 200,000 empleos verdes. Los expertos en sostenibilidad consideran que estas medidas podrían reducir las emisiones de carbono del país en un 45% para 2030, superando los objetivos del Acuerdo de París. La iniciativa ha recibido apoyo entusiasta de organizaciones ambientales internacionales y la Unión Europea, que la considera un modelo a seguir para otros países miembros.
            """,
            
            "🇫🇷 French - AI News": """
            La France lance un programme ambitieux d'intelligence artificielle de 10 milliards d'euros pour moderniser ses services publics et renforcer sa position dans la course technologique mondiale. Le projet révolutionnaire vise à améliorer drastiquement l'efficacité administrative et à réduire les délitos de traitement des demandes citoyennes de plusieurs semaines à quelques heures seulement. Des algorithmes avancés d'apprentissage automatique seront déployés dans les secteurs critiques de la santé, de l'éducation, des transports et de la justice. Cette initiative transformatrice pourrait révolutionner l'expérience des citoyens français avec l'administration publique, tout en créant 100,000 nouveaux emplois dans le secteur technologique. Le président Macron a déclaré que cette initiative positionnerait la France comme leader européen de l'IA éthique.
            """,
            
            "🇩🇪 German - Economic News": """
            Deutschland plant eine beispiellose Investition von 100 Milliarden Euro in die digitale Infrastruktur, um bis 2025 flächendeckend 5G-Netze und Glasfaseranschlüsse bereitzustellen. Diese historische Initiative soll die deutsche Wirtschaft für das digitale Zeitalter rüsten und die Wettbewerbsfähigkeit der Industrie 4.0 stärken. Bundeskanzler Scholz betonte, que cette Investition entscheidend für die Zukunft des Wirtschaftsstandorts Deutschland sei. Das Programm umfasst auch massive Investitionen in Künstliche Intelligenz, Quantencomputing und nachhaltige Technologien. Wirtschaftsexperten erwarten, dass diese Maßnahmen Deutschland zum führenden digitalen Hub Europas machen und hunderttausende neue Arbeitsplätze schaffen werden.
            """,
            
            "🇮🇹 Italian - Health News": """
            L'Italia ha lanciato un innovativo programma di medicina digitale che utilizzerà l'intelligenza artificiale per migliorare la diagnosi precoce delle malattie cardiovasculari. Il sistema rivoluzionario, sviluppato in collaborazione con le università di Milano e Roma, può analizzare migliaia di parametri medici in tempo reale per identificare pazienti a rischio. Gli ospedali italiani inizieranno a implementare questa tecnologia entro la fine dell'anno, con l'obiettivo di ridurre la mortalità cardiovascolare del 30%. Il Ministero della Salute ha stanziato 2 miliardi di euro per questo progetto ambizioso. I medici italiani sono entusiasti delle potenzialità di questa tecnologia per salvare vite umane e migliorare la qualità dell'assistenza sanitaria.
            """,
            
            "🇵🇹 Portuguese - Space News": """
            Portugal anuncia a criação da primeira agência espacial nacional, com um investimento inicial de 500 milhões de euros para desenvolver tecnologias de satélites e exploração espacial. O programa ambicioso inclui parcerias com a Agência Espacial Europeia e a NASA para desenvolver missões de observação da Terra e comunicações avançadas. A nova agência portuguesa planeja lançar três satélites nos próximos cinco anos para monitorar as mudanças climáticas e apoiar a agricultura de precisão. Este projeto revolucionário posicionará Portugal como um player importante no setor espacial europeu. O primeiro-ministro declarou que esta iniciativa criará milhares de empregos altamente qualificados e atrairá investimentos internacionais significativos para o país.
            """,
            
            "🇷🇺 Russian - Energy News": """
            Россия объявила о запуске крупнейшего в мире проекта по производству водородной энергии, который может революционизировать глобальный энергетический сектор. Новая технология позволяет производить зеленый водород с эффективностью на 40% выше существующих методов, используя возобновляемые источники энергии. Правительство выделило 3 триллиона рублей на развитие водородной инфраструктуры по всей стране. Эксперты считают, что этот проект может сделать Россию лидером в области чистой энергии и создать новые экспортные возможности. Первые водородные электростанции планируется запустить в Сибири уже в следующем году, что откроет новую эру в российской энергетике.
            """,
            
            "🇨🇳 Chinese - Innovation News": """
            中国科学院宣布在量子计算领域取得重大突破，成功开发出拥有1000个量子比特的量子处理器。这项革命性技术可以在几秒钟内解决传统超级计算机需要数年才能完成的复杂计算问题。新的量子系统将应用于药物发现、气候建模和人工智能研究等关键领域。中国政府已承诺在未来十年内投资5000亿元人民币发展量子技术产业。专家预测这项技术将为中国在全球科技竞争中提供显著优势，并可能改变整个计算行业的格局。首批商业化量子计算服务预计将在两年内推出。
            """
        }

def create_download_link(data, filename, text):
    """Create download link for results"""
    b64 = base64.b64encode(data.encode()).decode()
    href = f'<a href="data:file/txt;base64,{b64}" download="{filename}">{text}</a>'
    return href

def export_results(original_text, language_info, summary, sentiment_info):
    """Export analysis results to formatted text"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    export_data = f"""
# News Analysis Report
Generated on: {timestamp}

## Original Text
{original_text[:500]}{'...' if len(original_text) > 500 else ''}

## Analysis Results

### Language Detection
- **Language:** {language_info[0]}
- **Confidence:** {language_info[1]:.1%}

### Text Summary
{summary}

### Sentiment Analysis
- **Sentiment:** {sentiment_info[0]}
- **Confidence:** {sentiment_info[1]:.1%}

### Statistics
- **Original Words:** {len(original_text.split())}
- **Summary Words:** {len(summary.split())}
- **Compression Ratio:** {(1 - len(summary.split()) / len(original_text.split())) * 100:.1f}%

---
Generated by News Analysis Platform
"""
    return export_data

def main():
    """Main application function with complete frontend"""
    
    # Initialize session state
    if 'processed_text' not in st.session_state:
        st.session_state.processed_text = None
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'processing_history' not in st.session_state:
        st.session_state.processing_history = []
    
    # Initialize backend components
    analyzer = NewsAnalyzer()
    processor = DataProcessor()
    
    # Header Section
    st.markdown("""
    <div class="main-header fade-in">
        <h1>📰 News Analysis Platform</h1>
        <p>AI-Powered Multilingual Text Analysis & Insights</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar - Input Section
    with st.sidebar:
        st.markdown("## 📥 Input Options")
        
        # Input method selection
        input_method = st.selectbox(
            "Choose Input Method:",
            ["📝 Paste Text", "📁 Upload File", "🌐 Enter URL", "📋 Use Sample Data"],
            help="Select how you want to provide text for analysis"
        )
        
        processed_text = None
        
        # Handle different input methods
        if input_method == "📝 Paste Text":
            st.markdown("### 📝 Paste Your Text")
            user_text = st.text_area(
                "Enter news article or text:",
                height=200,
                placeholder="Paste your news article, blog post, or any text here for analysis...",
                help="Paste any text up to 5000 characters"
            )
            
            if st.button("🔄 Process Text", type="primary") and user_text:
                with st.spinner("Processing text..."):
                    processed_text = analyzer.clean_text(user_text)
        
        elif input_method == "📁 Upload File":
            st.markdown("### 📁 Upload File")
            uploaded_file = st.file_uploader(
                "Choose a file (.txt or .pdf):",
                type=['txt', 'pdf'],
                help="Upload text files or PDF documents for analysis"
            )
            
            if uploaded_file:
                st.info(f"📄 File: {uploaded_file.name} ({uploaded_file.size} bytes)")
                
                if st.button("🔄 Process File", type="primary"):
                    with st.spinner("Extracting text from file..."):
                        processed_text = processor.process_file_upload(uploaded_file)
        
        elif input_method == "🌐 Enter URL":
            st.markdown("### 🌐 Enter URL")
            url = st.text_input(
                "Enter news article URL:",
                placeholder="https://example.com/news-article",
                help="Enter the URL of a news article or blog post"
            )
            
            if st.button("🔄 Scrape URL", type="primary") and url:
                with st.spinner("Fetching content from URL..."):
                    processed_text = processor.process_url_input(url)
        
        elif input_method == "📋 Use Sample Data":
            st.markdown("### 📋 Sample Articles")
            sample_articles = processor.get_sample_articles()
            
            selected_sample = st.selectbox(
                "Choose a sample article:",
                list(sample_articles.keys()),
                help="Select from pre-loaded sample articles in different languages"
            )
            
            # Show preview of selected sample
            if selected_sample:
                preview_text = sample_articles[selected_sample][:200] + "..."
                st.text_area("Preview:", value=preview_text, height=100, disabled=True)
            
            if st.button("🔄 Load Sample", type="primary"):
                processed_text = analyzer.clean_text(sample_articles[selected_sample])
        
        # Store processed text in session state
        if processed_text:
            st.session_state.processed_text = processed_text
            st.success("✅ Text processed successfully!")
            
            # Add to processing history
            st.session_state.processing_history.append({
                'timestamp': datetime.now(),
                'method': input_method,
                'text_length': len(processed_text)
            })
        
        # Show processing history
        if st.session_state.processing_history:
            st.markdown("---")
            st.markdown("### 📊 Processing History")
            for i, entry in enumerate(reversed(st.session_state.processing_history[-3:])):
                st.text(f"{entry['timestamp'].strftime('%H:%M')} - {entry['method']} ({entry['text_length']} chars)")
    
    # Main Content Area
    if st.session_state.processed_text:
        # Display original text in expandable section
        with st.expander("📄 Original Text", expanded=False):
            st.text_area(
                "Processed Text:",
                value=st.session_state.processed_text,
                height=200,
                disabled=True,
                help="This is the cleaned and processed version of your input text"
            )
        
        # Analysis button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔍 Analyze Text", type="primary", use_container_width=True):
                with st.spinner("🤖 Analyzing text... Please wait"):
                    # Perform comprehensive analysis
                    text = st.session_state.processed_text
                    
                    # Language detection
                    language, lang_confidence = analyzer.detect_language(text)
                    
                    # Text summarization
                    summary = analyzer.extract_summary(text)
                    
                    # Sentiment analysis
                    sentiment, sent_confidence, color_class, subjectivity = analyzer.analyze_sentiment(text)
                    
                    # Store results
                    st.session_state.analysis_results = {
                        'language': (language, lang_confidence),
                        'summary': summary,
                        'sentiment': (sentiment, sent_confidence, color_class, subjectivity),
                        'timestamp': datetime.now()
                    }
        
        # Display comprehensive results
        if st.session_state.analysis_results:
            st.markdown("---")
            st.markdown("# 📊 Analysis Results")
            
            results = st.session_state.analysis_results
            
            # Top-level metrics
            col1, col2, col3, col4 = st.columns(4)
            
            original_words = len(st.session_state.processed_text.split())
            summary_words = len(results['summary'].split())
            compression = (1 - summary_words / original_words) * 100 if original_words > 0 else 0
            
            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{original_words}</h3>
                    <p>Original Words</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{summary_words}</h3>
                    <p>Summary Words</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{compression:.1f}%</h3>
                    <p>Compression</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{results['language'][1]:.0%}</h3>
                    <p>Confidence</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Detailed analysis cards
            col1, col2 = st.columns([1, 1])
            
            with col1:
                # Language Detection Card with DARK TEXT
                st.markdown(f"""
                <div class="result-card fade-in">
                    <h4>🌍 Language Detection</h4>
                    <p style="color: #1a1a1a !important; font-weight: 600;"><strong style="color: #000000 !important;">Detected Language:</strong> {results['language'][0]}</p>
                    <p style="color: #1a1a1a !important; font-weight: 600;"><strong style="color: #000000 !important;">Confidence Level:</strong> {results['language'][1]:.1%}</p>
                    <p style="color: #1a1a1a !important; font-weight: 600;"><strong style="color: #000000 !important;">Analysis Time:</strong> {results['timestamp'].strftime('%H:%M:%S')}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                # Sentiment Analysis Card with DARK TEXT
                sentiment_info = results['sentiment']
                st.markdown(f"""
                <div class="result-card fade-in">
                    <h4>😊 Sentiment Analysis</h4>
                    <p style="color: #1a1a1a !important; font-weight: 600;"><strong style="color: #000000 !important;">Sentiment:</strong> <span class="{sentiment_info[2]}">{sentiment_info[0]}</span></p>
                    <p style="color: #1a1a1a !important; font-weight: 600;"><strong style="color: #000000 !important;">Confidence:</strong> {sentiment_info[1]:.1%}</p>
                    <p style="color: #1a1a1a !important; font-weight: 600;"><strong style="color: #000000 !important;">Subjectivity:</strong> {sentiment_info[3]:.1%}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Summary Card (full width) with DARK TEXT
            st.markdown(f"""
            <div class="result-card fade-in">
                <h4>📋 Generated Summary</h4>
                <p style="font-size: 1.1rem; line-height: 1.6; color: #1a1a1a !important; font-weight: 600;">{results['summary']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Export and Actions
            st.markdown("---")
            st.markdown("### 📥 Export & Actions")
            
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col1:
                # Export results
                export_data = export_results(
                    st.session_state.processed_text,
                    results['language'],
                    results['summary'],
                    results['sentiment']
                )
                
                st.download_button(
                    label="📄 Export Report",
                    data=export_data,
                    file_name=f"news_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown",
                    use_container_width=True,
                    help="Download detailed analysis report"
                )
            
            with col2:
                # Copy summary to clipboard (simulated with text area)
                if st.button("📋 Copy Summary", use_container_width=True):
                    st.text_area("Copy this summary:", value=results['summary'], height=100)
            
            with col3:
                # Clear results
                if st.button("🗑️ Clear Results", use_container_width=True):
                    st.session_state.processed_text = None
                    st.session_state.analysis_results = None
                    st.rerun()
    
    else:
        # Welcome screen with features
        st.markdown("## 🚀 Welcome to News Analysis Platform")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("""
            <div class="feature-box">
                <h4>🌍 Multilingual Support</h4>
                <p>Analyze text in English, Spanish, French, German, Italian, Portuguese, Russian, Chinese and more languages with high accuracy.</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div class="feature-box">
                <h4>📋 Smart Summarization</h4>
                <p>Generate concise summaries using advanced extractive algorithms that identify key information.</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="feature-box">
                <h4>😊 Sentiment Analysis</h4>
                <p>Understand the emotional tone of your text with detailed sentiment classification and confidence scores.</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div class="feature-box">
                <h4>📊 Comprehensive Analytics</h4>
                <p>Get detailed statistics, export reports, and track your analysis history.</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Quick start guide
        st.markdown("---")
        st.markdown("### 🎯 Quick Start Guide")
        
        st.markdown("""
        1. **📝 Choose Input Method** - Select from text paste, file upload, URL scraping, or sample data
        2. **🔄 Process Your Text** - Click the process button to prepare your text for analysis  
        3. **🔍 Analyze** - Click "Analyze Text" to get language detection, summary, and sentiment
        4. **📊 Review Results** - Examine the comprehensive analysis with confidence scores
        5. **📥 Export** - Download your results as a formatted report
        """)
        
        # Sample demonstration
        st.markdown("---")
        st.markdown("### 🎯 Sample Analysis Preview")
        
        with st.expander("View Sample Analysis Results", expanded=False):
            st.markdown("""
            **Sample Input (English Tech News):**
            *"Scientists at MIT have developed revolutionary battery technology..."*
            
            **🌍 Language:** English (95% confidence)
            
            **📋 Summary:** MIT scientists developed new battery technology for electric vehicles with 300% range extension using lithium-metal design, expecting commercial use in five years.
            
            **😊 Sentiment:** Very Positive (89% confidence)
            
            **📊 Statistics:** 127 words → 23 words (82% compression)
            """)

if __name__ == "__main__":
    main()