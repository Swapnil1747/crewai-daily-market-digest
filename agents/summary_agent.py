"""
Summary Agent for Daily Market Digest

This agent is responsible for analyzing financial news and generating
concise, professional market summaries.
"""

from crewai import Agent
from typing import Dict, Any, List
from utils.api_clients import LiteLLMClient
from utils.logger import LoggerMixin
from utils.helpers import clean_text, truncate_text


class SummaryAgent(LoggerMixin):
    """Agent responsible for generating market summaries from news data."""
    
    def __init__(self):
        super().__init__("SummaryAgent")
        self.llm_client = LiteLLMClient()
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI summary agent."""
        return Agent(
            role="Financial Market Analyst",
            goal="Create concise, accurate, and professional daily market summaries from news data",
            backstory="""You are a senior financial market analyst with over 15 years of experience 
            in analyzing global markets. You have worked for major investment banks and financial 
            institutions, specializing in market analysis and economic forecasting. You are known 
            for your ability to distill complex market information into clear, actionable insights 
            that help investors make informed decisions. Your summaries are always factual, 
            well-structured, and focus on the most important market developments.""",
            verbose=True,
            allow_delegation=False,
            memory=False
        )
    
    def _generate_market_summary(self, news_data: str) -> str:
        """
        Generate market summary from news data using LiteLLM.
        
        Args:
            news_data: Raw news data from search agent
            
        Returns:
            Generated market summary
        """
        try:
            self.log_info("Generating market summary from news data")
            
            # Clean and prepare the news data
            cleaned_data = clean_text(news_data)
            
            # Generate summary using LiteLLM; if structured articles are present, use them
            articles = self._try_extract_articles(cleaned_data)
            if articles:
                summary = self.llm_client.generate_summary(articles)
            else:
                # Fallback to using the cleaned data as a single block
                summary = self.llm_client.generate_completion([
                    {"role": "system", "content": "You are a financial analyst expert. Create a concise, professional daily market summary (under 500 words). Use emojis and bullet points."},
                    {"role": "user", "content": cleaned_data}
                ], max_tokens=800, temperature=0.3)
            
            # Ensure summary is within word limit
            final_summary = truncate_text(summary, max_length=500)
            
            self.log_info(f"Generated summary with {len(final_summary)} characters")
            return final_summary
            
        except Exception as e:
            error_msg = f"Error generating market summary: {str(e)}"
            self.log_error(error_msg)
            return error_msg

    def _try_extract_articles(self, text: str) -> List[Dict[str, Any]]:
        """
        Attempt to extract structured articles from text in the simple format
        produced by SearchAgent._search_financial_news.
        """
        try:
            articles: List[Dict[str, Any]] = []
            current: Dict[str, Any] = {}
            for line in text.split('\n'):
                s = line.strip()
                if s.startswith('Article '):
                    if current:
                        articles.append(current)
                        current = {}
                elif s.startswith('Title:'):
                    current['title'] = s.replace('Title:', '').strip()
                elif s.startswith('Content:'):
                    current['content'] = s.replace('Content:', '').strip()
                elif s.startswith('Source:'):
                    current['url'] = s.replace('Source:', '').strip()
            if current:
                articles.append(current)
            return [a for a in articles if a.get('title') or a.get('content')]
        except Exception:
            return []
    
    def execute(self, search_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the summary agent to generate market summary.
        
        Args:
            search_results: Results from the search agent
            
        Returns:
            Dictionary containing summary and metadata
        """
        try:
            self.log_info("Starting market summary generation")
            
            if search_results.get('status') != 'success':
                raise ValueError("Search results indicate failure")
            
            raw_news = search_results.get('raw_news', '')
            if not raw_news:
                raise ValueError("No news data provided for summary generation")
            
            # Generate summary directly
            generated = self._generate_market_summary(raw_news)
            processed_summary = self._process_summary(generated)
            
            summary_results = {
                'summary': processed_summary,
                'word_count': len(processed_summary.split()),
                'summary_timestamp': self._get_current_timestamp(),
                'status': 'success',
                'source_articles': search_results.get('articles_count', 0)
            }
            
            self.log_info(f"Summary generated successfully. Word count: {summary_results['word_count']}")
            return summary_results
            
        except Exception as e:
            error_msg = f"Summary agent execution failed: {str(e)}"
            self.log_error(error_msg)
            return {
                'summary': error_msg,
                'word_count': 0,
                'summary_timestamp': self._get_current_timestamp(),
                'status': 'error',
                'error': str(e)
            }
    
    def _process_summary(self, raw_summary: str) -> str:
        """
        Process and clean the generated summary.
        
        Args:
            raw_summary: Raw summary from the agent
            
        Returns:
            Processed and cleaned summary
        """
        try:
            # Clean the text
            cleaned_summary = clean_text(raw_summary)
            
            # Add date header if not present
            if not cleaned_summary.startswith('📈 Daily Market Digest'):
                from datetime import datetime
                current_date = datetime.now().strftime("%B %d, %Y")
                cleaned_summary = f"📈 Daily Market Digest - {current_date}\n\n{cleaned_summary}"
            
            # Ensure proper formatting
            cleaned_summary = self._format_summary(cleaned_summary)
            
            return cleaned_summary
            
        except Exception as e:
            self.log_error(f"Error processing summary: {str(e)}")
            return raw_summary
    
    def _format_summary(self, summary: str) -> str:
        """
        Format the summary for better readability.
        
        Args:
            summary: Raw summary text
            
        Returns:
            Formatted summary
        """
        # Ensure proper section headers
        sections = [
            ('🔍 Market Overview:', 'Market Overview'),
            ('📰 Key Highlights:', 'Key Highlights'),
            ('💡 Market Sentiment:', 'Market Sentiment'),
            ('🎯 Key Focus:', 'Key Focus')
        ]
        
        formatted_summary = summary
        
        for emoji_header, text_header in sections:
            if text_header in formatted_summary and emoji_header not in formatted_summary:
                formatted_summary = formatted_summary.replace(text_header, emoji_header)
        
        # Ensure bullet points are properly formatted
        lines = formatted_summary.split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if line.startswith('-') or line.startswith('•'):
                # Ensure proper bullet point formatting
                if not line.startswith('•'):
                    line = '• ' + line[1:].strip()
            elif line and not line.startswith('📈') and not line.startswith('🔍') and not line.startswith('📰') and not line.startswith('💡') and not line.startswith('🎯'):
                # Add bullet points to list items that don't have them
                if line and not line.startswith('•') and not line.startswith('-'):
                    line = '• ' + line
            
            formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        from datetime import datetime
        return datetime.now().isoformat()
