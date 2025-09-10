import streamlit as st
import re

st.set_page_config(page_title="News Analysis", page_icon="📰")

st.title("📰 News Analysis Platform")
st.write("Simple text analysis tool")

# Sidebar
with st.sidebar:
    st.header("Input Text")
    
    option = st.selectbox("Choose option:", ["Enter Text", "Sample"])
    
    if option == "Enter Text":
        text = st.text_area("Paste your text:", height=200)
    else:
        samples = {
            "English": "Scientists have developed new battery technology that could revolutionize electric vehicles. This breakthrough promises 300% longer range and faster charging times.",
            "Spanish": "Los científicos han desarrollado una nueva tecnología de baterías que podría revolucionar los vehículos eléctricos.",
            "French": "Les scientifiques ont développé une nouvelle technologie de batterie qui pourrait révolutionner les véhicules électriques."
        }
        sample_choice = st.selectbox("Sample:", list(samples.keys()))
        text = samples[sample_choice]
        st.text_area("Selected text:", value=text, height=100, disabled=True)

# Main area
if st.button("Analyze Text"):
    if text:
        st.success("✅ Analysis Complete!")
        
        # Simple analysis
        words = len(text.split())
        sentences = len([s for s in re.split(r'[.!?]', text) if s.strip()])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Words", words)
            st.metric("Sentences", sentences)
        
        with col2:
            # Simple language detection
            if any(word in text.lower() for word in ['the', 'and', 'is', 'are']):
                language = "English"
            elif any(word in text.lower() for word in ['el', 'la', 'es', 'son']):
                language = "Spanish"  
            elif any(word in text.lower() for word in ['le', 'la', 'est', 'sont']):
                language = "French"
            else:
                language = "Unknown"
            
            st.write(f"**Language:** {language}")
            
            # Simple sentiment
            positive_words = ['good', 'great', 'excellent', 'amazing', 'breakthrough', 'revolutionize']
            negative_words = ['bad', 'terrible', 'awful', 'crisis', 'problem', 'failure']
            
            pos_count = sum(1 for word in positive_words if word in text.lower())
            neg_count = sum(1 for word in negative_words if word in text.lower())
            
            if pos_count > neg_count:
                sentiment = "Positive"
            elif neg_count > pos_count:
                sentiment = "Negative"
            else:
                sentiment = "Neutral"
            
            st.write(f"**Sentiment:** {sentiment}")
        
        # Simple summary (first 2 sentences)
        sentences_list = [s.strip() for s in re.split(r'[.!?]', text) if s.strip()]
        summary = '. '.join(sentences_list[:2]) + '.' if len(sentences_list) >= 2 else text
        
        st.subheader("Summary")
        st.write(summary)
    else:
        st.error("Please enter some text first!")

st.info("This is a basic version of the news analysis platform.")