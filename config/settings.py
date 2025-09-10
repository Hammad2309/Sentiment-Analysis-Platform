"""
Application Configuration Settings
"""

class AppConfig:
    # App Settings
    APP_TITLE = "News Analysis Platform"
    APP_ICON = "📰"
    VERSION = "1.0.0"
    
    # Text Processing Settings
    MAX_TEXT_LENGTH = 5000
    MIN_TEXT_LENGTH = 50
    SUMMARY_SENTENCES = 3
    
    # Language Detection Settings
    SUPPORTED_LANGUAGES = {
        'English': ['the', 'and', 'is', 'are', 'was', 'were', 'have', 'has', 'will', 'would'],
        'Spanish': ['el', 'la', 'es', 'son', 'de', 'en', 'que', 'con', 'por', 'para'],
        'French': ['le', 'la', 'est', 'sont', 'de', 'en', 'que', 'avec', 'pour', 'dans'],
        'German': ['der', 'die', 'das', 'ist', 'sind', 'und', 'mit', 'für', 'von', 'zu'],
        'Italian': ['il', 'la', 'è', 'sono', 'di', 'in', 'che', 'con', 'per', 'da'],
        'Portuguese': ['o', 'a', 'é', 'são', 'de', 'em', 'que', 'com', 'para', 'do']
    }
    
    # URL Scraping Settings
    REQUEST_TIMEOUT = 10
    USER_AGENT = "Mozilla/5.0 (compatible; NewsAnalyzer/1.0)"
    
    # UI Settings
    THEME_COLORS = {
        'primary': '#1f77b4',
        'secondary': '#17a2b8',
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'light': '#f8f9fa',
        'dark': '#343a40'
    }