"""
Simplified Multilingual News Summarization & Sentiment Analysis Platform
Lightweight version for reliable deployment
"""

import streamlit as st
import re
from textblob import TextBlob
from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io

# Set seed for consistent results
DetectorFactory.seed = 0

# Configure Streamlit page
st.set_page_config(
    page_title="News Analysis Platform",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f77b4, #17a2b8);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
    }
    
    .result-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

class SimpleNLPProcessor:
    def __init__(self):
        self.language_names = {
            'en': 'English', 'es': 'Spanish', 'fr': 'French', 'de': 'German',
            'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian', 'zh': 'Chinese',
            'ja': 'Japanese', 'ko': 'Korean', 'ar': 'Arabic', 'hi': 'Hindi'
        }
    
    def detect_language(self, text):
        """Detect language using langdetect"""
        try:
            if len(text.strip()) < 10:
                return None, "Text too short", 0.0
            
            lang_code = detect(text)
            lang_name = self.language_names.get(lang_code, f"Unknown ({lang_code})")
            confidence = min(0.95, 0.5 + (len(text) / 1000) * 0.4)
            
            return lang_code, lang_name, confidence
        except:
            return None, "Detection failed", 0.0
    
    def simple_summarize(self, text, sentences=3):
        """Simple extractive summarization"""
        try:
            # Split into sentences
            sentences_list = re.split(r'[.!?]+', text)
            sentences_list = [s.strip() for s in sentences_list if len(s.strip()) > 20]
            
            if len(sentences_list) <= sentences:
                return text
            
            # Score sentences by length and position (simple heuristic)
            scored_sentences = []
            for i, sentence in enumerate(sentences_list):
                # Favor longer sentences and those at the beginning
                score = len(sentence.split()) + (len(sentences_list) - i) * 0.1
                scored_sentences.append((score, sentence))
            
            # Get top sentences
            scored_sentences.sort(reverse=True)
            top_sentences = [s[1] for s in scored_sentences[:sentences]]
            
            # Maintain original order
            summary_sentences = []
            for sentence in sentences_list:
                if sentence in top_sentences:
                    summary_sentences.append(sentence)
            
            return '. '.join(summary_sentences) + '.'
            
        except Exception as e:
            return f"Summarization failed: {str(e)}"
    
    def analyze_sentiment(self, text):
        """Simple sentiment analysis using TextBlob"""
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                sentiment = "Positive"
            elif polarity < -0.1:
                sentiment = "Negative"
            else:
                sentiment = "Neutral"
            
            confidence = min(0.95, abs(polarity) + 0.5)
            return sentiment, confidence
            
        except Exception as e:
            return "Error", 0.0

def clean_text(text):
    """Clean and preprocess text"""
    if not text:
        return ""
    
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    if len(text) > 5000:
        text = text[:5000] + "..."
        st.warning("Text truncated to 5000 characters for processing.")
    
    return text

def process_file_upload(uploaded_file):
    """Process uploaded file"""
    try:
        if uploaded_file.type == "text/plain":
            text = str(uploaded_file.read(), "utf-8")
            return clean_text(text)
        
        elif uploaded_file.type == "application/pdf":
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return clean_text(text)
        
        else:
            st.error("Unsupported file type. Please upload .txt or .pdf files only.")
            return None
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        return None

def process_url(url):
    """Process URL input"""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        return clean_text(text)
        
    except Exception as e:
        st.error(f"Error processing URL: {str(e)}")
        return None

def get_sample_articles():
    """Return sample articles"""
    return {
        "English News": """
        Scientists at MIT have developed a revolutionary new battery technology that could extend electric vehicle range by 300%. The breakthrough involves a novel lithium-metal battery design that significantly increases energy density while maintaining safety standards. This development could accelerate the adoption of electric vehicles worldwide and reduce dependence on fossil fuels. The research team expects commercial applications within the next five years. Major automotive manufacturers have already expressed interest in licensing the technology.
        """,
        
        "Spanish News": """
        El gobierno español ha anunciado nuevas medidas para combatir el cambio climático, incluyendo inversiones masivas en energías renovables. El plan incluye la instalación de paneles solares en edificios públicos y incentivos para vehículos eléctricos. Los expertos consideran que estas medidas podrían reducir las emisiones de carbono del país en un 40% para 2030. La iniciativa ha recibido apoyo de organizaciones ambientales internacionales.
        """,
        
        "French News": """
        La France lance un programme ambitieux d'intelligence artificielle pour moderniser ses services publics. Le projet vise à améliorer l'efficacité administrative et à réduire les délais de traitement des demandes citoyennes. Des algorithmes avancés seront déployés dans les secteurs de la santé, de l'éducation et des transports. Cette initiative pourrait transformer l'expérience des citoyens français avec l'administration publique.
        """
    }

def main():
    """Main application function"""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>📰 News Analysis Platform</h1>
        <p>Multilingual Summarization & Sentiment Analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize processor
    processor = SimpleNLPProcessor()
    
    # Sidebar for input
    with st.sidebar:
        st.header("📥 Input Options")
        
        input_method = st.selectbox(
            "Choose Input Method:",
            ["Paste Text", "Upload File", "Enter URL", "Use Sample Data"]
        )
        
        processed_text = None
        
        if input_method == "Paste Text":
            st.subheader("📝 Paste Your Text")
            user_text = st.text_area(
                "Enter text:",
                height=200,
                placeholder="Paste your news article here..."
            )
            
            if st.button("Process Text") and user_text:
                processed_text = clean_text(user_text)
        
        elif input_method == "Upload File":
            st.subheader("📁 Upload File")
            uploaded_file = st.file_uploader(
                "Choose a file (.txt or .pdf):",
                type=['txt', 'pdf']
            )
            
            if uploaded_file and st.button("Process File"):
                processed_text = process_file_upload(uploaded_file)
        
        elif input_method == "Enter URL":
            st.subheader("🌐 Enter URL")
            url = st.text_input(
                "Enter URL:",
                placeholder="https://example.com/news-article"
            )
            
            if st.button("Scrape URL") and url:
                with st.spinner("Fetching content..."):
                    processed_text = process_url(url)
        
        elif input_method == "Use Sample Data":
            st.subheader("📋 Sample Articles")
            sample_articles = get_sample_articles()
            
            selected_sample = st.selectbox(
                "Choose a sample:",
                list(sample_articles.keys())
            )
            
            if st.button("Load Sample"):
                processed_text = clean_text(sample_articles[selected_sample])
    
    # Main content
    if processed_text:
        # Display original text
        with st.expander("📄 Original Text", expanded=False):
            st.text_area("Text:", value=processed_text, height=150, disabled=True)
        
        # Analysis button
        if st.button("🔍 Analyze Text", type="primary", use_container_width=True):
            with st.spinner("Analyzing..."):
                
                # Language detection
                lang_code, lang_name, lang_confidence = processor.detect_language(processed_text)
                
                # Summarization
                summary = processor.simple_summarize(processed_text)
                
                # Sentiment analysis
                sentiment, sentiment_confidence = processor.analyze_sentiment(processed_text)
                
                # Display results
                st.markdown("---")
                st.header("📊 Analysis Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"""
                    <div class="result-card">
                        <h4>🌍 Language Detection</h4>
                        <p><strong>Language:</strong> {lang_name}</p>
                        <p><strong>Confidence:</strong> {lang_confidence:.1%}</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                    <div class="result-card">
                        <h4>😊 Sentiment Analysis</h4>
                        <p><strong>Sentiment:</strong> {sentiment}</p>
                        <p><strong>Confidence:</strong> {sentiment_confidence:.1%}</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div class="result-card">
                    <h4>📋 Summary</h4>
                    <p>{summary}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Statistics
                original_words = len(processed_text.split())
                summary_words = len(summary.split())
                compression = (1 - summary_words / original_words) * 100 if original_words > 0 else 0
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Original Words", original_words)
                col2.metric("Summary Words", summary_words)
                col3.metric("Compression", f"{compression:.1f}%")
    
    else:
        st.info("👆 Please select an input method from the sidebar to get started!")
        
        st.markdown("""
        ## 🚀 Features
        - **📝 Multiple Input Methods**: Text, files, URLs, samples
        - **🌍 Language Detection**: 12+ languages supported
        - **📋 Smart Summarization**: Extractive summarization
        - **😊 Sentiment Analysis**: Positive/Negative/Neutral classification
        - **📊 Statistics**: Word counts and compression ratios
        """)

if __name__ == "__main__":
    main()