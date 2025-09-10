"""
Minimal News Analysis Platform - Fixed Version
No heavy AI models, fast and reliable
"""

import streamlit as st
import re
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io
from textblob import TextBlob

# Configure page
st.set_page_config(
    page_title="News Analysis Platform",
    page_icon="📰",
    layout="wide"
)

# CSS styling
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

def clean_text(text):
    """Clean input text"""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) > 3000:
        text = text[:3000] + "..."
    return text

def detect_language(text):
    """Simple language detection"""
    text_lower = text.lower()
    
    # Language keywords
    langs = {
        'English': ['the', 'and', 'is', 'are', 'was', 'were', 'have', 'has'],
        'Spanish': ['el', 'la', 'es', 'son', 'de', 'en', 'que', 'con'],
        'French': ['le', 'la', 'est', 'sont', 'de', 'en', 'que', 'avec'],
        'German': ['der', 'die', 'das', 'ist', 'sind', 'und', 'mit']
    }
    
    scores = {}
    for lang, words in langs.items():
        scores[lang] = sum(1 for word in words if word in text_lower)
    
    detected = max(scores, key=scores.get)
    confidence = min(0.95, scores[detected] / 10 + 0.6)
    
    return detected, confidence

def simple_summarize(text):
    """Extract key sentences"""
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if len(s.strip()) > 20]
    
    if len(sentences) <= 3:
        return text
    
    # Score by length and position
    scored = []
    for i, sentence in enumerate(sentences):
        score = len(sentence.split()) + (len(sentences) - i) * 0.1
        scored.append((score, sentence, i))
    
    # Get top 3 sentences
    scored.sort(reverse=True)
    top_sentences = scored[:3]
    top_sentences.sort(key=lambda x: x[2])  # Original order
    
    return '. '.join([s[1] for s in top_sentences]) + '.'

def analyze_sentiment(text):
    """Simple sentiment analysis"""
    try:
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        
        if polarity > 0.1:
            return "Positive", min(0.95, abs(polarity) + 0.6)
        elif polarity < -0.1:
            return "Negative", min(0.95, abs(polarity) + 0.6)
        else:
            return "Neutral", 0.7
    except:
        return "Neutral", 0.5

def process_file(uploaded_file):
    """Process uploaded file"""
    try:
        if uploaded_file.type == "text/plain":
            return clean_text(str(uploaded_file.read(), "utf-8"))
        elif uploaded_file.type == "application/pdf":
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return clean_text(text)
        else:
            st.error("Unsupported file type")
            return None
    except Exception as e:
        st.error(f"File processing error: {str(e)}")
        return None

def process_url(url):
    """Process URL"""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        headers = {'User-Agent': 'Mozilla/5.0 (compatible; NewsAnalyzer/1.0)'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        for script in soup(["script", "style"]):
            script.decompose()
        
        return clean_text(soup.get_text())
    except Exception as e:
        st.error(f"URL processing error: {str(e)}")
        return None

def get_samples():
    """Sample articles"""
    return {
        "English News": """
        Scientists at MIT have developed revolutionary battery technology that could extend electric vehicle range by 300%. The breakthrough involves a novel lithium-metal battery design that significantly increases energy density while maintaining safety standards. This development could accelerate the adoption of electric vehicles worldwide and reduce dependence on fossil fuels. The research team expects commercial applications within the next five years.
        """,
        
        "Spanish News": """
        El gobierno español ha anunciado nuevas medidas para combatir el cambio climático, incluyendo inversiones masivas en energías renovables. El plan incluye la instalación de paneles solares en edificios públicos y incentivos para vehículos eléctricos. Los expertos consideran que estas medidas podrían reducir las emisiones de carbono del país en un 40% para 2030.
        """,
        
        "French News": """
        La France lance un programme ambitieux d'intelligence artificielle pour moderniser ses services publics. Le projet vise à améliorer l'efficacité administrative et à réduire les délais de traitement des demandes citoyennes. Des algorithmes avancés seront déployés dans les secteurs de la santé, de l'éducation et des transports.
        """
    }

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>📰 News Analysis Platform</h1>
        <p>Multilingual Summarization & Sentiment Analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if 'processed_text' not in st.session_state:
        st.session_state.processed_text = None
    if 'results' not in st.session_state:
        st.session_state.results = None
    
    # Sidebar
    with st.sidebar:
        st.header("📥 Input Options")
        
        method = st.selectbox("Choose method:", 
                             ["Paste Text", "Upload File", "Enter URL", "Use Sample"])
        
        processed_text = None
        
        if method == "Paste Text":
            st.subheader("📝 Paste Text")
            user_text = st.text_area("Enter text:", height=200, 
                                    placeholder="Paste your news article here...")
            if st.button("Process Text") and user_text:
                processed_text = clean_text(user_text)
        
        elif method == "Upload File":
            st.subheader("📁 Upload File")
            uploaded_file = st.file_uploader("Choose file (.txt or .pdf):", 
                                           type=['txt', 'pdf'])
            if uploaded_file and st.button("Process File"):
                processed_text = process_file(uploaded_file)
        
        elif method == "Enter URL":
            st.subheader("🌐 Enter URL")
            url = st.text_input("Enter URL:", 
                              placeholder="https://example.com/news")
            if st.button("Process URL") and url:
                with st.spinner("Fetching..."):
                    processed_text = process_url(url)
        
        elif method == "Use Sample":
            st.subheader("📋 Sample Articles")
            samples = get_samples()
            selected = st.selectbox("Choose sample:", list(samples.keys()))
            if st.button("Load Sample"):
                processed_text = clean_text(samples[selected])
        
        if processed_text:
            st.session_state.processed_text = processed_text
            st.success("✅ Text processed!")
    
    # Main content
    if st.session_state.processed_text:
        # Show original text
        with st.expander("📄 Original Text", expanded=False):
            st.text_area("Text:", value=st.session_state.processed_text, 
                        height=150, disabled=True)
        
        # Analysis button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔍 Analyze Text", type="primary", use_container_width=True):
                with st.spinner("Analyzing..."):
                    text = st.session_state.processed_text
                    
                    # Perform analysis
                    language, lang_conf = detect_language(text)
                    summary = simple_summarize(text)
                    sentiment, sent_conf = analyze_sentiment(text)
                    
                    st.session_state.results = {
                        'language': (language, lang_conf),
                        'summary': summary,
                        'sentiment': (sentiment, sent_conf)
                    }
        
        # Display results
        if st.session_state.results:
            st.markdown("---")
            st.header("📊 Analysis Results")
            
            results = st.session_state.results
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                <div class="result-card">
                    <h4>🌍 Language Detection</h4>
                    <p><strong>Language:</strong> {results['language'][0]}</p>
                    <p><strong>Confidence:</strong> {results['language'][1]:.1%}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="result-card">
                    <h4>😊 Sentiment Analysis</h4>
                    <p><strong>Sentiment:</strong> {results['sentiment'][0]}</p>
                    <p><strong>Confidence:</strong> {results['sentiment'][1]:.1%}</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="result-card">
                <h4>📋 Summary</h4>
                <p>{results['summary']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Statistics
            original_words = len(st.session_state.processed_text.split())
            summary_words = len(results['summary'].split())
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
        - **🌍 Language Detection**: English, Spanish, French, German
        - **📋 Smart Summarization**: Key sentence extraction
        - **😊 Sentiment Analysis**: Positive/Negative/Neutral
        - **📊 Statistics**: Word counts and compression ratios
        """)

if __name__ == "__main__":
    main()