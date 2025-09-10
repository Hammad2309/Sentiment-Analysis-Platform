"""
Fixed Multilingual News Summarization & Sentiment Analysis Platform
Lightweight version without heavy AI models
"""

import streamlit as st
import re
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io
from textblob import TextBlob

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
    
    .stButton > button {
        background-color: #1f77b4;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    
    .stButton > button:hover {
        background-color: #0d5aa7;
    }
    
    .result-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 10px 0;
    }
    
    .metric-card {
        background-color: #e8f4fd;
        padding: 15px;
        border-radius: 8px;
        text-align: center;
        margin: 5px 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'processed_text' not in st.session_state:
        st.session_state.processed_text = None
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None

def clean_text(text):
    """Clean and preprocess text"""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    # Limit text length for processing
    if len(text) > 5000:
        text = text[:5000] + "..."
        st.warning("Text truncated to 5000 characters for processing.")
    
    return text

def detect_language(text):
    """Simple language detection"""
    try:
        # Simple keyword-based detection
        text_lower = text.lower()
        
        english_words = ['the', 'and', 'is', 'are', 'was', 'were', 'have', 'has', 'will', 'would']
        spanish_words = ['el', 'la', 'es', 'son', 'de', 'en', 'que', 'con', 'por', 'para']
        french_words = ['le', 'la', 'est', 'sont', 'de', 'en', 'que', 'avec', 'pour', 'dans']
        german_words = ['der', 'die', 'das', 'ist', 'sind', 'und', 'mit', 'für', 'von', 'zu']
        
        en_count = sum(1 for word in english_words if word in text_lower)
        es_count = sum(1 for word in spanish_words if word in text_lower)
        fr_count = sum(1 for word in french_words if word in text_lower)
        de_count = sum(1 for word in german_words if word in text_lower)
        
        counts = {'en': en_count, 'es': es_count, 'fr': fr_count, 'de': de_count}
        detected_lang = max(counts, key=counts.get)
        
        lang_names = {
            'en': 'English',
            'es': 'Spanish', 
            'fr': 'French',
            'de': 'German'
        }
        
        confidence = min(0.95, counts[detected_lang] / 10 + 0.5)
        
        return detected_lang, lang_names.get(detected_lang, 'Unknown'), confidence
        
    except Exception as e:
        return None, "Detection failed", 0.0

def simple_summarize(text, max_sentences=3):
    """Simple extractive summarization"""
    try:
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        if len(sentences) <= max_sentences:
            return text
        
        # Score sentences by length and position
        scored_sentences = []
        for i, sentence in enumerate(sentences):
            # Favor longer sentences and those at the beginning
            score = len(sentence.split()) + (len(sentences) - i) * 0.1
            scored_sentences.append((score, sentence, i))
        
        # Get top sentences
        scored_sentences.sort(reverse=True)
        top_sentences = scored_sentences[:max_sentences]
        
        # Sort by original order
        top_sentences.sort(key=lambda x: x[2])
        
        # Join sentences
        summary = '. '.join([s[1] for s in top_sentences]) + '.'
        return summary
        
    except Exception as e:
        return f"Summarization failed: {str(e)}"

def analyze_sentiment(text):
    """Simple sentiment analysis"""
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
        
        # Remove script and style elements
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

def display_results():
    """Display analysis results"""
    if st.session_state.analysis_results:
        results = st.session_state.analysis_results
        
        # Create columns for layout
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # Language Detection
            st.markdown(f"""
            <div class="result-card">
                <h4>🌍 Language Detection</h4>
                <p><strong>Language:</strong> {results['language'][1]}</p>
                <p><strong>Code:</strong> {results['language'][0]}</p>
                <p><strong>Confidence:</strong> {results['language'][2]:.1%}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            # Sentiment Analysis
            st.markdown(f"""
            <div class="result-card">
                <h4>😊 Sentiment Analysis</h4>
                <p><strong>Sentiment:</strong> {results['sentiment'][0]}</p>
                <p><strong>Confidence:</strong> {results['sentiment'][1]:.1%}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Summary
        st.markdown(f"""
        <div class="result-card">
            <h4>📋 Generated Summary</h4>
            <p>{results['summary']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Statistics
        original_words = len(st.session_state.processed_text.split())
        summary_words = len(results['summary'].split())
        compression = (1 - summary_words / original_words) * 100 if original_words > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        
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

def main():
    """Main application function"""
    initialize_session_state()
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>📰 Multilingual News Analysis Platform</h1>
        <p>AI-Powered Summarization & Sentiment Analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for input options
    with st.sidebar:
        st.header("📥 Input Options")
        
        input_method = st.selectbox(
            "Choose Input Method:",
            ["Paste Text", "Upload File", "Enter URL", "Use Sample Data"]
        )
        
        processed_text = None
        
        # Handle different input methods
        if input_method == "Paste Text":
            st.subheader("📝 Paste Your Text")
            user_text = st.text_area(
                "Enter news article or text:",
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
                "Enter news article URL:",
                placeholder="https://example.com/news-article"
            )
            
            if st.button("Scrape URL") and url:
                with st.spinner("Fetching content from URL..."):
                    processed_text = process_url(url)
        
        elif input_method == "Use Sample Data":
            st.subheader("📋 Sample Articles")
            sample_articles = get_sample_articles()
            
            selected_sample = st.selectbox(
                "Choose a sample article:",
                list(sample_articles.keys())
            )
            
            if st.button("Load Sample"):
                processed_text = clean_text(sample_articles[selected_sample])
        
        # Store processed text in session state
        if processed_text:
            st.session_state.processed_text = processed_text
            st.success("✅ Text processed successfully!")
    
    # Main content area
    if st.session_state.processed_text:
        # Display original text
        with st.expander("📄 Original Text", expanded=False):
            st.text_area(
                "Processed Text:",
                value=st.session_state.processed_text,
                height=200,
                disabled=True
            )
        
        # Analysis button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔍 Analyze Text", type="primary", use_container_width=True):
                with st.spinner("Analyzing text..."):
                    # Perform analysis
                    text = st.session_state.processed_text
                    
                    # Language detection
                    lang_code, lang_name, lang_confidence = detect_language(text)
                    
                    # Text summarization
                    summary = simple_summarize(text)
                    
                    # Sentiment analysis
                    sentiment, sentiment_confidence = analyze_sentiment(text)
                    
                    # Store results
                    st.session_state.analysis_results = {
                        'language': (lang_code, lang_name, lang_confidence),
                        'summary': summary,
                        'sentiment': (sentiment, sentiment_confidence)
                    }
        
        # Display results if available
        if st.session_state.analysis_results:
            st.markdown("---")
            st.header("📊 Analysis Results")
            display_results()
    
    else:
        # Show app information when no text is processed
        st.info("👆 Please select an input method from the sidebar to get started!")
        
        st.markdown("""
        ## 🚀 Features
        - **📝 Multiple Input Methods**: Text paste, file upload, URL scraping, sample data
        - **🌍 Language Detection**: English, Spanish, French, German support
        - **📋 Smart Summarization**: Extractive text summarization
        - **😊 Sentiment Analysis**: Positive/Negative/Neutral classification
        - **📊 Statistics**: Word counts, compression ratios
        - **💾 Export Results**: Download analysis as Markdown
        
        ## 📖 How to Use
        1. Choose an input method from the sidebar
        2. Provide your text (paste, upload, URL, or sample)
        3. Click "Process Text" to prepare the content
        4. Click "🔍 Analyze Text" to run the analysis
        5. View results including language, summary, and sentiment
        """)

if __name__ == "__main__":
    main()