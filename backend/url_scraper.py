"""
URL Scraping Backend Module
Handles web scraping for news articles and web content
"""

import requests
from bs4 import BeautifulSoup
import streamlit as st
from backend.text_processor import TextProcessor
from config.settings import AppConfig

class URLScraper:
    def __init__(self):
        self.text_processor = TextProcessor()
        self.config = AppConfig()
        
    def scrape_url(self, url):
        """Scrape content from URL"""
        try:
            # Validate and format URL
            formatted_url = self._format_url(url)
            if not formatted_url:
                st.error("Invalid URL format")
                return None
            
            # Make request
            response = self._make_request(formatted_url)
            if not response:
                return None
            
            # Extract text content
            text_content = self._extract_text(response.content)
            if not text_content:
                st.error("No text content found on the webpage")
                return None
            
            # Clean and return text
            return self.text_processor.clean_text(text_content)
            
        except Exception as e:
            st.error(f"Error scraping URL: {str(e)}")
            return None
    
    def _format_url(self, url):
        """Format and validate URL"""
        try:
            url = url.strip()
            if not url:
                return None
            
            # Add protocol if missing
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Basic URL validation
            if not any(domain in url for domain in ['.com', '.org', '.net', '.edu', '.gov', '.co.', '.news']):
                st.warning("URL might not be valid - proceeding anyway")
            
            return url
            
        except Exception as e:
            st.error(f"URL formatting error: {str(e)}")
            return None
    
    def _make_request(self, url):
        """Make HTTP request to URL"""
        try:
            headers = {
                'User-Agent': self.config.USER_AGENT,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
            }
            
            response = requests.get(
                url, 
                headers=headers, 
                timeout=self.config.REQUEST_TIMEOUT,
                allow_redirects=True
            )
            response.raise_for_status()
            
            return response
            
        except requests.exceptions.Timeout:
            st.error("Request timed out. The website might be slow or unresponsive.")
            return None
        except requests.exceptions.ConnectionError:
            st.error("Connection error. Please check the URL and your internet connection.")
            return None
        except requests.exceptions.HTTPError as e:
            st.error(f"HTTP error {e.response.status_code}: {e.response.reason}")
            return None
        except Exception as e:
            st.error(f"Request error: {str(e)}")
            return None
    
    def _extract_text(self, html_content):
        """Extract text content from HTML"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'menu']):
                element.decompose()
            
            # Try to find main content areas
            main_content = None
            
            # Look for common content containers
            content_selectors = [
                'article',
                '[role="main"]',
                '.content',
                '.article-content',
                '.post-content',
                '.entry-content',
                'main',
                '#content',
                '.main-content'
            ]
            
            for selector in content_selectors:
                elements = soup.select(selector)
                if elements:
                    main_content = elements[0]
                    break
            
            # If no specific content area found, use body
            if not main_content:
                main_content = soup.find('body')
            
            if not main_content:
                main_content = soup
            
            # Extract text
            text = main_content.get_text(separator=' ', strip=True)
            
            # Clean up text
            text = ' '.join(text.split())  # Remove extra whitespace
            
            return text if text else None
            
        except Exception as e:
            st.error(f"Text extraction error: {str(e)}")
            return None
    
    def get_url_info(self, url):
        """Get information about the URL"""
        try:
            formatted_url = self._format_url(url)
            response = self._make_request(formatted_url)
            
            if not response:
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract metadata
            title = soup.find('title')
            title_text = title.get_text().strip() if title else "No title found"
            
            description = soup.find('meta', attrs={'name': 'description'})
            description_text = description.get('content', '').strip() if description else "No description found"
            
            return {
                'url': formatted_url,
                'title': title_text,
                'description': description_text,
                'status_code': response.status_code
            }
            
        except Exception as e:
            return {
                'url': url,
                'title': 'Error',
                'description': f'Error getting URL info: {str(e)}',
                'status_code': 0
            }