"""
UI Components Frontend Module
Handles user interface components and styling
"""

import streamlit as st
from config.settings import AppConfig

class UIComponents:
    def __init__(self):
        self.config = AppConfig()
    
    def load_custom_css(self):
        """Load custom CSS styling"""
        css = f"""
        <style>
            /* Main header styling */
            .main-header {{
                background: linear-gradient(90deg, {self.config.THEME_COLORS['primary']}, {self.config.THEME_COLORS['secondary']});
                padding: 30px;
                border-radius: 15px;
                color: white;
                text-align: center;
                margin-bottom: 30px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }}
            
            .main-header h1 {{
                margin: 0;
                font-size: 2.5rem;
                font-weight: bold;
            }}
            
            .main-header p {{
                margin: 10px 0 0 0;
                font-size: 1.2rem;
                opacity: 0.9;
            }}
            
            /* Button styling */
            .stButton > button {{
                background-color: {self.config.THEME_COLORS['primary']};
                color: white;
                border-radius: 8px;
                border: none;
                padding: 0.5rem 1rem;
                font-weight: bold;
                transition: all 0.3s ease;
            }}
            
            .stButton > button:hover {{
                background-color: {self.config.THEME_COLORS['secondary']};
                transform: translateY(-2px);
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
            }}
            
            /* Result cards */
            .result-card {{
                background-color: {self.config.THEME_COLORS['light']};
                padding: 20px;
                border-radius: 10px;
                border-left: 5px solid {self.config.THEME_COLORS['primary']};
                margin: 15px 0;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            }}
            
            .result-card h4 {{
                margin-top: 0;
                color: {self.config.THEME_COLORS['primary']};
            }}
            
            /* Metric cards */
            .metric-card {{
                background-color: white;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                margin: 10px 0;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                border: 1px solid #e0e0e0;
            }}
            
            .metric-card h3 {{
                margin: 0;
                font-size: 2rem;
                color: {self.config.THEME_COLORS['primary']};
            }}
            
            .metric-card p {{
                margin: 5px 0 0 0;
                color: #666;
                font-weight: 500;
            }}
            
            /* Sidebar styling */
            .sidebar .sidebar-content {{
                background-color: {self.config.THEME_COLORS['light']};
            }}
            
            /* Welcome screen */
            .welcome-card {{
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                padding: 30px;
                border-radius: 15px;
                text-align: center;
                margin: 20px 0;
            }}
            
            .feature-card {{
                background: white;
                padding: 20px;
                border-radius: 10px;
                margin: 10px 0;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            }}
            
            /* Sentiment colors */
            .sentiment-positive {{
                color: {self.config.THEME_COLORS['success']};
                font-weight: bold;
            }}
            
            .sentiment-negative {{
                color: {self.config.THEME_COLORS['danger']};
                font-weight: bold;
            }}
            
            .sentiment-neutral {{
                color: {self.config.THEME_COLORS['dark']};
                font-weight: bold;
            }}
            
            /* Progress bars */
            .progress-bar {{
                background-color: #e0e0e0;
                border-radius: 10px;
                overflow: hidden;
                height: 20px;
                margin: 10px 0;
            }}
            
            .progress-fill {{
                height: 100%;
                background-color: {self.config.THEME_COLORS['primary']};
                transition: width 0.3s ease;
            }}
        </style>
        """
        st.markdown(css, unsafe_allow_html=True)
    
    def render_header(self):
        """Render main application header"""
        st.markdown(f"""
        <div class="main-header">
            <h1>{self.config.APP_ICON} {self.config.APP_TITLE}</h1>
            <p>AI-Powered Multilingual Summarization & Sentiment Analysis</p>
            <small>Version {self.config.VERSION}</small>
        </div>
        """, unsafe_allow_html=True)
    
    def render_welcome_screen(self):
        """Render welcome screen when no text is processed"""
        st.markdown("""
        <div class="welcome-card">
            <h2>🚀 Welcome to News Analysis Platform</h2>
            <p>Get started by selecting an input method from the sidebar!</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Feature cards
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="feature-card">
                <h3>🌍 Multi-Language Support</h3>
                <p>Supports English, Spanish, French, German, Italian, and Portuguese</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div class="feature-card">
                <h3>📋 Smart Summarization</h3>
                <p>Extracts key sentences to create concise summaries</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="feature-card">
                <h3>😊 Sentiment Analysis</h3>
                <p>Analyzes emotional tone: Positive, Negative, or Neutral</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div class="feature-card">
                <h3>📊 Detailed Statistics</h3>
                <p>Word counts, compression ratios, and more insights</p>
            </div>
            """, unsafe_allow_html=True)
        
        # How to use section
        st.markdown("---")
        st.markdown("## 📖 How to Use")
        
        steps = [
            "1️⃣ **Choose Input Method**: Select from text paste, file upload, URL scraping, or sample data",
            "2️⃣ **Provide Content**: Enter your text using your chosen method",
            "3️⃣ **Process Text**: Click the process button to prepare your content",
            "4️⃣ **Analyze**: Click '🔍 Analyze Text' to run the analysis",
            "5️⃣ **View Results**: Explore language detection, summary, sentiment, and statistics"
        ]
        
        for step in steps:
            st.markdown(step)
    
    def render_progress_bar(self, value, max_value, label=""):
        """Render a custom progress bar"""
        percentage = (value / max_value) * 100 if max_value > 0 else 0
        
        st.markdown(f"""
        <div>
            <small>{label}</small>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {percentage}%"></div>
            </div>
            <small>{value} / {max_value} ({percentage:.1f}%)</small>
        </div>
        """, unsafe_allow_html=True)
    
    def render_status_badge(self, status, message):
        """Render status badge"""
        color_map = {
            'success': self.config.THEME_COLORS['success'],
            'warning': self.config.THEME_COLORS['warning'],
            'error': self.config.THEME_COLORS['danger'],
            'info': self.config.THEME_COLORS['primary']
        }
        
        color = color_map.get(status, self.config.THEME_COLORS['dark'])
        
        st.markdown(f"""
        <div style="
            background-color: {color};
            color: white;
            padding: 10px 15px;
            border-radius: 5px;
            margin: 10px 0;
            font-weight: bold;
        ">
            {message}
        </div>
        """, unsafe_allow_html=True)