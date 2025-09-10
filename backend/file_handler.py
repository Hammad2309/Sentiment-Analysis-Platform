"""
File Handling Backend Module
Handles file upload and processing for various file types
"""

import io
import PyPDF2
import streamlit as st
from backend.text_processor import TextProcessor

class FileHandler:
    def __init__(self):
        self.text_processor = TextProcessor()
        
    def process_file(self, uploaded_file):
        """Process uploaded file and extract text"""
        try:
            if uploaded_file.type == "text/plain":
                return self._process_text_file(uploaded_file)
            elif uploaded_file.type == "application/pdf":
                return self._process_pdf_file(uploaded_file)
            else:
                st.error(f"Unsupported file type: {uploaded_file.type}")
                return None
                
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            return None
    
    def _process_text_file(self, uploaded_file):
        """Process plain text file"""
        try:
            # Read text file
            text = str(uploaded_file.read(), "utf-8")
            return self.text_processor.clean_text(text)
            
        except UnicodeDecodeError:
            try:
                # Try different encoding
                uploaded_file.seek(0)
                text = str(uploaded_file.read(), "latin-1")
                return self.text_processor.clean_text(text)
            except Exception as e:
                st.error(f"Error reading text file: {str(e)}")
                return None
        except Exception as e:
            st.error(f"Error processing text file: {str(e)}")
            return None
    
    def _process_pdf_file(self, uploaded_file):
        """Process PDF file"""
        try:
            # Read PDF file
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
            text = ""
            
            # Extract text from all pages
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except Exception as e:
                    st.warning(f"Could not extract text from page {page_num + 1}: {str(e)}")
                    continue
            
            if not text.strip():
                st.error("No text could be extracted from the PDF file.")
                return None
            
            return self.text_processor.clean_text(text)
            
        except Exception as e:
            st.error(f"Error processing PDF file: {str(e)}")
            return None
    
    def get_file_info(self, uploaded_file):
        """Get information about uploaded file"""
        try:
            return {
                'name': uploaded_file.name,
                'type': uploaded_file.type,
                'size': uploaded_file.size,
                'size_mb': round(uploaded_file.size / (1024 * 1024), 2)
            }
        except Exception as e:
            return {
                'name': 'Unknown',
                'type': 'Unknown',
                'size': 0,
                'size_mb': 0
            }