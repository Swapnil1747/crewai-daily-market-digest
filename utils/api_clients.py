"""
API Client configurations for Daily Market Digest

Provides client classes for external API integrations including
Serper (Google Search) for news and LiteLLM for language model access.
"""

import os
import json
from typing import Dict, List, Optional, Any
from tenacity import retry, stop_after_attempt, wait_exponential
import requests
from litellm import completion
from .logger import LoggerMixin


class SerperClient(LoggerMixin):
    """Client for Serper (serper.dev) Google Search API (news endpoint)."""
    
    def __init__(self):
        super().__init__("SerperClient")
        self.api_key = os.getenv('SERPER_API_KEY')
        self.base_url = "https://google.serper.dev/news"
        
        if not self.api_key:
            raise ValueError("SERPER_API_KEY not found in environment variables")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def search_news(self, query: str, max_results: int = 10, gl: str = "us") -> List[Dict[str, Any]]:
        """
        Search for financial news using Serper API.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            gl: Country code (defaults to US)
            
        Returns:
            List of normalized search results
        """
        try:
            self.log_info(f"Searching (Serper) for: {query}")
            headers = {
                'X-API-KEY': self.api_key,
                'Content-Type': 'application/json'
            }
            payload = {
                'q': query,
                'gl': gl,
                'num': max_results
            }
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            items = data.get('news', [])
            results: List[Dict[str, Any]] = []
            for item in items:
                results.append({
                    'title': item.get('title', ''),
                    'content': item.get('snippet', ''),
                    'url': item.get('link', ''),
                    'date': item.get('date')
                })
            self.log_info(f"Found {len(results)} serper results for query: {query}")
            return results
        except requests.exceptions.RequestException as e:
            self.log_error(f"Serper API request failed: {str(e)}")
            raise
        except Exception as e:
            self.log_error(f"Unexpected error in Serper search: {str(e)}")
            raise
    
    def search_financial_news(self, time_period: str = "1h") -> List[Dict[str, Any]]:
        """
        Search for recent financial market news via Serper.
        time_period is not directly supported; using recency keywords.
        """
        recency = "past hour" if time_period == "1h" else "today"
        queries = [
            f"US stock market news {recency}",
            f"S&P 500 NASDAQ DOW market update {recency}",
            f"Federal Reserve news monetary policy {recency}",
            f"earnings reports stock market {recency}",
            f"economic indicators inflation jobs {recency}"
        ]
        all_results: List[Dict[str, Any]] = []
        for query in queries:
            try:
                results = self.search_news(query, max_results=5, gl="us")
                all_results.extend(results)
            except Exception as e:
                self.log_warning(f"Failed to search for '{query}': {str(e)}")
                continue
        seen_urls = set()
        unique_results: List[Dict[str, Any]] = []
        for result in all_results:
            url = result.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(result)
        return unique_results[:20]

        


class LiteLLMClient(LoggerMixin):
    """Client for LiteLLM language model access."""
    
    def __init__(self, model: str = None):
        super().__init__("LiteLLMClient")
        self.api_key = os.getenv('LITELLM_API_KEY')
        self.model = model or os.getenv('LITELLM_MODEL', 'gemini/gemini-2.0-flash-exp')
        
        if not self.api_key:
            raise ValueError("LITELLM_API_KEY (Google API key) not found in environment variables")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def generate_completion(self, messages: List[Dict[str, str]], 
                          max_tokens: int = 1000,
                          temperature: float = 0.7) -> str:
        """
        Generate completion using LiteLLM.
        
        Args:
            messages: List of message dictionaries
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Returns:
            Generated text response
        """
        try:
            self.log_info(f"Generating completion with model: {self.model}")
            
            response = completion(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                api_key=self.api_key
            )
            
            content = response.choices[0].message.content
            self.log_info(f"Generated {len(content)} characters")
            
            return content
            
        except Exception as e:
            self.log_error(f"LiteLLM completion failed: {str(e)}")
            raise
    
    def generate_summary(self, news_data: List[Dict[str, Any]]) -> str:
        """
        Generate market summary from news data.
        
        Args:
            news_data: List of news articles
            
        Returns:
            Generated market summary
        """
        # Prepare news content for summary
        news_content = []
        for article in news_data[:10]:  # Limit to 10 articles
            title = article.get('title', '')
            content = article.get('content', '')
            if title and content:
                news_content.append(f"Title: {title}\nContent: {content[:500]}...")
        
        news_text = "\n\n".join(news_content)
        
        messages = [
            {
                "role": "system",
                "content": """You are a financial analyst expert. Create a concise, professional 
                daily market summary (under 500 words) based on the provided news articles. 
                Include:
                1. Market overview with key indices
                2. Key highlights and events
                3. Market sentiment
                4. Key focus areas for tomorrow
                
                Use emojis and bullet points for readability. Be factual and avoid speculation."""
            },
            {
                "role": "user",
                "content": f"Generate a daily market summary based on these news articles:\n\n{news_text}"
            }
        ]
        
        return self.generate_completion(messages, max_tokens=800, temperature=0.3)
    
    def translate_text(self, text: str, target_language: str) -> str:
        """
        Translate text to target language.
        
        Args:
            text: Text to translate
            target_language: Target language code
            
        Returns:
            Translated text
        """
        language_names = {
            'ar': 'Arabic',
            'hi': 'Hindi', 
            'he': 'Hebrew'
        }
        
        language_name = language_names.get(target_language, target_language)
        
        messages = [
            {
                "role": "system",
                "content": f"You are a professional translator. Translate the following text to {language_name}. "
                          f"Maintain the original formatting, emojis, and structure. "
                          f"Keep financial terms accurate and professional."
            },
            {
                "role": "user",
                "content": text
            }
        ]
        
        return self.generate_completion(messages, max_tokens=1000, temperature=0.1)
    
    def format_with_charts(self, summary: str) -> str:
        """
        Add chart placeholders and formatting to summary.
        
        Args:
            summary: Original summary text
            
        Returns:
            Formatted summary with chart placeholders
        """
        messages = [
            {
                "role": "system",
                "content": """You are a financial content formatter. Add 2 relevant chart/image 
                placeholders to the market summary. Use format: [CHART: description]. 
                Place them strategically in the content where they would be most relevant. 
                Keep the original content intact, just add the chart placeholders."""
            },
            {
                "role": "user", 
                "content": summary
            }
        ]
        
        return self.generate_completion(messages, max_tokens=600, temperature=0.2)
