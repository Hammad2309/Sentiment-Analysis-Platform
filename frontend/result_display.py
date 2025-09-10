"""
Result Display Frontend Module
Handles the display of analysis results
"""

import streamlit as st
from config.settings import AppConfig

class ResultDisplay:
    def __init__(self):
        self.config = AppConfig()
    
    def display_results(self, results, original_text):
        """Display comprehensive analysis results"""
        if results.get('status') == 'error':
            st.error(f"Analysis failed: {results.get('error_message', 'Unknown error')}")
            return
        
        # Create main columns for layout
        col1, col2 = st.columns([1, 1])
        
        with col1:
            self._display_language_detection(results['language'])
            self._display_statistics(results['statistics'])
        
        with col2:
            self._display_sentiment_analysis(results['sentiment'])
            self._display_summary_info(results['summary'], results['statistics'])
        
        # Display summary in full width
        st.markdown("---")
        self._display_summary(results['summary'])
        
        # Export functionality
        st.markdown("---")
        self._display_export_options(results, original_text)
    
    def _display_language_detection(self, language_data):
        """Display language detection results"""
        detected = language_data['detected']
        confidence = language_data['confidence']
        
        # Language flag emojis
        flag_map = {
            'English': '🇺🇸',
            'Spanish': '🇪🇸',
            'French': '🇫🇷',
            'German': '🇩🇪',
            'Italian': '🇮🇹',
            'Portuguese': '🇵🇹'
        }
        
        flag = flag_map.get(detected, '🌐')
        
        st.markdown(f"""
        <div class="result-card">
            <h4>🌍 Language Detection</h4>
            <p><strong>Language:</strong> {flag} {detected}</p>
            <p><strong>Confidence:</strong> {confidence:.1%}</p>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {confidence * 100}%"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def _display_sentiment_analysis(self, sentiment_data):
        """Display sentiment analysis results"""
        sentiment = sentiment_data['sentiment']
        confidence = sentiment_data['confidence']
        emoji = sentiment_data['emoji']
        polarity = sentiment_data['polarity']
        
        # Sentiment color mapping
        color_map = {
            'Positive': self.config.THEME_COLORS['success'],
            'Negative': self.config.THEME_COLORS['danger'],
            'Neutral': self.config.THEME_COLORS['dark']
        }
        
        color = color_map.get(sentiment, self.config.THEME_COLORS['dark'])
        
        st.markdown(f"""
        <div class="result-card">
            <h4>😊 Sentiment Analysis</h4>
            <p><strong>Sentiment:</strong> <span style="color: {color};">{emoji} {sentiment}</span></p>
            <p><strong>Confidence:</strong> {confidence:.1%}</p>
            <p><strong>Polarity Score:</strong> {polarity:.3f}</p>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {confidence * 100}%; background-color: {color};"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def _display_statistics(self, stats):
        """Display text statistics"""
        st.markdown("""
        <div class="result-card">
            <h4>📊 Text Statistics</h4>
        </div>
        """, unsafe_allow_html=True)
        
        # Create metrics in a grid
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>{stats['original_words']}</h3>
                <p>Original Words</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="metric-card">
                <h3>{stats['original_sentences']}</h3>
                <p>Sentences</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>{stats['summary_words']}</h3>
                <p>Summary Words</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="metric-card">
                <h3>{stats['compression_ratio']:.1f}%</h3>
                <p>Compression</p>
            </div>
            """, unsafe_allow_html=True)
    
    def _display_summary_info(self, summary, stats):
        """Display summary information"""
        reading_time = max(1, stats['original_words'] // 200)  # Assume 200 words per minute
        summary_time = max(1, stats['summary_words'] // 200)
        
        st.markdown(f"""
        <div class="result-card">
            <h4>⏱️ Reading Time</h4>
            <p><strong>Original:</strong> ~{reading_time} min</p>
            <p><strong>Summary:</strong> ~{summary_time} min</p>
            <p><strong>Time Saved:</strong> ~{reading_time - summary_time} min</p>
        </div>
        """, unsafe_allow_html=True)
    
    def _display_summary(self, summary):
        """Display the generated summary"""
        st.subheader("📋 Generated Summary")
        
        st.markdown(f"""
        <div class="result-card">
            <p style="font-size: 1.1rem; line-height: 1.6;">{summary}</p>
        </div>
        """, unsafe_allow_html=True)
    
    def _display_export_options(self, results, original_text):
        """Display export options"""
        st.subheader("📥 Export Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Export as Markdown
            markdown_content = self._generate_markdown_export(results, original_text)
            st.download_button(
                label="📄 Export as Markdown",
                data=markdown_content,
                file_name="news_analysis_results.md",
                mime="text/markdown",
                use_container_width=True
            )
        
        with col2:
            # Export as Text
            text_content = self._generate_text_export(results, original_text)
            st.download_button(
                label="📝 Export as Text",
                data=text_content,
                file_name="news_analysis_results.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with col3:
            # Copy summary to clipboard (display only)
            if st.button("📋 Copy Summary", use_container_width=True):
                st.code(results['summary'], language=None)
                st.success("Summary displayed above - you can copy it manually!")
    
    def _generate_markdown_export(self, results, original_text):
        """Generate markdown export content"""
        language_data = results['language']
        sentiment_data = results['sentiment']
        stats = results['statistics']
        
        markdown = f"""# News Analysis Results

## 📄 Original Text
{original_text}

## 🌍 Language Detection
- **Language:** {language_data['detected']}
- **Confidence:** {language_data['confidence']:.1%}

## 😊 Sentiment Analysis
- **Sentiment:** {sentiment_data['sentiment']} {sentiment_data['emoji']}
- **Confidence:** {sentiment_data['confidence']:.1%}
- **Polarity Score:** {sentiment_data['polarity']:.3f}

## 📋 Summary
{results['summary']}

## 📊 Statistics
- **Original Words:** {stats['original_words']}
- **Original Characters:** {stats['original_chars']}
- **Original Sentences:** {stats['original_sentences']}
- **Summary Words:** {stats['summary_words']}
- **Summary Characters:** {stats['summary_chars']}
- **Compression Ratio:** {stats['compression_ratio']:.1f}%

---
*Generated by News Analysis Platform v{self.config.VERSION}*
"""
        return markdown
    
    def _generate_text_export(self, results, original_text):
        """Generate plain text export content"""
        language_data = results['language']
        sentiment_data = results['sentiment']
        stats = results['statistics']
        
        text = f"""NEWS ANALYSIS RESULTS
===================

ORIGINAL TEXT:
{original_text}

LANGUAGE DETECTION:
- Language: {language_data['detected']}
- Confidence: {language_data['confidence']:.1%}

SENTIMENT ANALYSIS:
- Sentiment: {sentiment_data['sentiment']}
- Confidence: {sentiment_data['confidence']:.1%}
- Polarity Score: {sentiment_data['polarity']:.3f}

SUMMARY:
{results['summary']}

STATISTICS:
- Original Words: {stats['original_words']}
- Original Characters: {stats['original_chars']}
- Original Sentences: {stats['original_sentences']}
- Summary Words: {stats['summary_words']}
- Summary Characters: {stats['summary_chars']}
- Compression Ratio: {stats['compression_ratio']:.1f}%

Generated by News Analysis Platform v{self.config.VERSION}
"""
        return text