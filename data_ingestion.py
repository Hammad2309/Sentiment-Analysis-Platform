"""
Data Ingestion Module
Handles text input, file uploads, and URL scraping
"""

import streamlit as st
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io
import re

class DataIngestion:
    def __init__(self):
        self.max_text_length = 10000  # Limit text length for processing
    
    def clean_text(self, text):
        """Clean and preprocess text"""
        if not text:
            return ""
        
        # Remove extra whitespaces and newlines
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Limit text length
        if len(text) > self.max_text_length:
            text = text[:self.max_text_length] + "..."
            st.warning(f"Text truncated to {self.max_text_length} characters for processing efficiency.")
        
        return text
    
    def process_text_input(self, text):
        """Process direct text input"""
        return self.clean_text(text)
    
    def process_file_upload(self, uploaded_file):
        """Process uploaded file (.txt or .pdf)"""
        try:
            if uploaded_file.type == "text/plain":
                # Handle .txt files
                text = str(uploaded_file.read(), "utf-8")
                return self.clean_text(text)
            
            elif uploaded_file.type == "application/pdf":
                # Handle .pdf files
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
                text = ""
                
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return self.clean_text(text)
            
            else:
                st.error("Unsupported file type. Please upload .txt or .pdf files only.")
                return None
                
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            return None
    
    def process_url_input(self, url):
        """Process URL input by scraping content"""
        try:
            # Add protocol if missing
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Set headers to mimic a browser
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            # Fetch the webpage
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Parse HTML content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text from common news article elements
            article_selectors = [
                'article', '.article-content', '.post-content', 
                '.entry-content', '.content', 'main', '.main-content'
            ]
            
            text = ""
            for selector in article_selectors:
                elements = soup.select(selector)
                if elements:
                    text = elements[0].get_text()
                    break
            
            # Fallback to body if no article content found
            if not text:
                text = soup.get_text()
            
            return self.clean_text(text)
            
        except requests.RequestException as e:
            st.error(f"Error fetching URL: {str(e)}")
            return None
        except Exception as e:
            st.error(f"Error processing URL content: {str(e)}")
            return None
    
    def get_sample_articles(self):
        """Return sample articles for demo purposes"""
        return {
            "English News": """
            Breaking News: Scientists at MIT have developed a revolutionary new battery technology that could extend electric vehicle range by 300%. The breakthrough involves a novel lithium-metal battery design that significantly increases energy density while maintaining safety standards. This development could accelerate the adoption of electric vehicles worldwide and reduce dependence on fossil fuels. The research team expects commercial applications within the next five years.
            """,
            
            "Spanish News": """
            Noticias de Última Hora: El gobierno español ha anunciado nuevas medidas para combatir el cambio climático, incluyendo inversiones masivas en energías renovables. El plan incluye la instalación de paneles solares en edificios públicos y incentivos para vehículos eléctricos. Los expertos consideran que estas medidas podrían reducir las emisiones de carbono del país en un 40% para 2030. La iniciativa ha recibido apoyo de organizaciones ambientales internacionales.
            """,
            
            "French News": """
            Actualités: La France lance un programme ambitieux d'intelligence artificielle pour moderniser ses services publics. Le projet vise à améliorer l'efficacité administrative et à réduire les délais de traitement des demandes citoyennes. Des algorithmes avancés seront déployés dans les secteurs de la santé, de l'éducation et des transports. Cette initiative pourrait transformer l'expérience des citoyens français avec l'administration publique.
            """
        }