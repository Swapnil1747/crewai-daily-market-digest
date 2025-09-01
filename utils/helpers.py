"""
Helper utility functions for Daily Market Digest

Provides common utility functions used across the application.
"""

import os
import re
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv


def load_environment() -> None:
    """Load environment variables from .env file."""
    load_dotenv()


def format_timestamp(timestamp: Optional[datetime] = None, 
                    format_str: str = "%Y-%m-%d %H:%M:%S UTC") -> str:
    """
    Format timestamp to string.
    
    Args:
        timestamp: Datetime object to format (defaults to current time)
        format_str: Format string for datetime
        
    Returns:
        Formatted timestamp string
    """
    if timestamp is None:
        timestamp = datetime.now(timezone.utc)
    
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    
    return timestamp.strftime(format_str)


def validate_api_keys() -> Dict[str, bool]:
    """
    Validate that all required API keys are present in environment.
    
    Returns:
        Dictionary with API key names and their validation status
    """
    required_keys = {
        'LITELLM_API_KEY': 'Google API key for Gemini 2.0 Flash access',
        'SERPER_API_KEY': 'Serper API key for news search',
        'TELEGRAM_BOT_TOKEN': 'Telegram bot token for messaging'
    }
    
    validation_results = {}
    
    for key, description in required_keys.items():
        value = os.getenv(key)
        validation_results[key] = bool(value and value.strip())
        
        if not validation_results[key]:
            print(f"⚠️  Missing {key}: {description}")
    
    return validation_results


def clean_text(text: str) -> str:
    """
    Clean and normalize text content while preserving emojis and non-Latin characters.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Normalize whitespace but preserve all characters (including emojis and RTL scripts)
    text = re.sub(r'\s+', ' ', text.strip())
    return text


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """
    Truncate text to a maximum number of words (default 500 words).
    
    Args:
        text: Text to truncate
        max_length: Maximum number of words allowed
        suffix: Suffix to add when truncating
        
    Returns:
        Truncated text
    """
    words = text.split()
    if len(words) <= max_length:
        return text
    return ' '.join(words[:max_length]) + f" {suffix}"


def extract_market_data(text: str) -> Dict[str, Any]:
    """
    Extract market data from text using regex patterns.
    
    Args:
        text: Text containing market information
        
    Returns:
        Dictionary with extracted market data
    """
    market_data = {
        'indices': {},
        'sentiment': None,
        'key_events': []
    }
    
    # Extract index values (e.g., S&P 500: +0.8% (4,721.23))
    index_pattern = r'([A-Z&]+)\s*[:\-]\s*([+-]?\d+\.?\d*%?)\s*\(([\d,]+\.?\d*)\)'
    indices = re.findall(index_pattern, text, re.IGNORECASE)
    
    for index_name, change, value in indices:
        market_data['indices'][index_name.strip()] = {
            'change': change,
            'value': value.replace(',', '')
        }
    
    # Extract sentiment keywords
    sentiment_keywords = {
        'bullish': ['bullish', 'positive', 'up', 'gain', 'rally', 'surge'],
        'bearish': ['bearish', 'negative', 'down', 'loss', 'decline', 'drop'],
        'neutral': ['neutral', 'stable', 'flat', 'unchanged']
    }
    
    text_lower = text.lower()
    for sentiment, keywords in sentiment_keywords.items():
        if any(keyword in text_lower for keyword in keywords):
            market_data['sentiment'] = sentiment
            break
    
    return market_data


def format_currency(amount: float, currency: str = "USD") -> str:
    """
    Format currency amount with proper formatting.
    
    Args:
        amount: Amount to format
        currency: Currency code
        
    Returns:
        Formatted currency string
    """
    if currency == "USD":
        return f"${amount:,.2f}"
    elif currency == "EUR":
        return f"€{amount:,.2f}"
    elif currency == "GBP":
        return f"£{amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency}"


def safe_get(dictionary: Dict[str, Any], key: str, default: Any = None) -> Any:
    """
    Safely get value from dictionary with default fallback.
    
    Args:
        dictionary: Dictionary to search in
        key: Key to look for
        default: Default value if key not found
        
    Returns:
        Value from dictionary or default
    """
    return dictionary.get(key, default)


def chunk_text(text: str, chunk_size: int = 1000) -> List[str]:
    """
    Split text into chunks of specified size.
    
    Args:
        text: Text to split
        chunk_size: Maximum size of each chunk
        
    Returns:
        List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size]
        # Try to break at sentence boundary
        if i + chunk_size < len(text):
            last_period = chunk.rfind('.')
            if last_period > chunk_size * 0.7:  # If period is in last 30% of chunk
                chunk = chunk[:last_period + 1]
        chunks.append(chunk)
    
    return chunks


def is_market_hours() -> bool:
    """
    Check if current time is during US market hours (9:30 AM - 4:00 PM ET).
    
    Returns:
        True if during market hours, False otherwise
    """
    from datetime import timedelta
    
    now = datetime.now(timezone.utc)
    et_time = now.astimezone(timezone(timedelta(hours=-5)))  # EST
    
    # Market hours: 9:30 AM - 4:00 PM ET (Monday-Friday)
    if et_time.weekday() >= 5:  # Saturday or Sunday
        return False
    
    market_open = et_time.replace(hour=9, minute=30, second=0, microsecond=0)
    market_close = et_time.replace(hour=16, minute=0, second=0, microsecond=0)
    
    return market_open <= et_time <= market_close
