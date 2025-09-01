"""
Search Agent for Daily Market Digest

This agent is responsible for fetching the latest financial news
from various sources using the Tavily search API.
"""

from crewai import Agent
from typing import List, Dict, Any
from utils.api_clients import SerperClient
from utils.logger import LoggerMixin


class SearchAgent(LoggerMixin):
    """Agent responsible for searching and collecting financial news."""
    
    def __init__(self):
        super().__init__("SearchAgent")
        self.serper_client = SerperClient()
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI search agent."""
        return Agent(
            role="Financial News Researcher",
            goal="Find the most relevant and recent financial market news from reliable sources",
            backstory="""You are an expert financial news researcher with years of experience 
            in monitoring global markets. You have a deep understanding of financial markets, 
            economic indicators, and the ability to identify the most impactful news stories 
            that drive market movements. You work for a prestigious financial analysis firm 
            and are known for your ability to find the most relevant information quickly.""",
            verbose=True,
            allow_delegation=False,
            memory=False
        )
    
    def _search_financial_news(self, query: str = "latest US financial market news") -> str:
        """
        Search for financial news using Serper API.
        
        Args:
            query: Search query for financial news
            
        Returns:
            Formatted string with search results
        """
        try:
            self.log_info(f"Searching for financial news with query: {query}")
            
            # Search for recent financial news
            news_results = self.serper_client.search_financial_news(time_period="1h")
            
            if not news_results:
                self.log_warning("No news results found")
                return "No recent financial news found in the last hour."
            
            # Format results for the agent
            formatted_results = []
            for i, article in enumerate(news_results[:15], 1):  # Limit to 15 articles
                title = article.get('title', 'No title')
                content = article.get('content', 'No content')
                url = article.get('url', 'No URL')
                
                formatted_article = f"""
Article {i}:
Title: {title}
Content: {content[:300]}...
Source: {url}
"""
                formatted_results.append(formatted_article)
            
            result_text = f"Found {len(news_results)} recent financial news articles:\n\n"
            result_text += "\n".join(formatted_results)
            
            self.log_info(f"Successfully formatted {len(formatted_results)} news articles")
            return result_text
            
        except Exception as e:
            error_msg = f"Error searching for financial news: {str(e)}"
            self.log_error(error_msg)
            return error_msg
    
    def execute(self, context: str = "") -> Dict[str, Any]:
        """
        Execute the search agent to collect financial news.
        
        Args:
            context: Additional context for the search
            
        Returns:
            Dictionary containing search results and metadata
        """
        try:
            self.log_info("Starting financial news search (direct API)")
            # Directly query Tavily and format results
            result = self._search_financial_news()
            articles = self._extract_articles(result)
            search_results = {
                'raw_news': result,
                'articles_count': len(articles),
                'search_timestamp': self._get_current_timestamp(),
                'status': 'success'
            }
            self.log_info(f"Search completed successfully. Found {search_results['articles_count']} articles")
            return search_results
        except Exception as e:
            error_msg = f"Search agent execution failed: {str(e)}"
            self.log_error(error_msg)
            return {
                'raw_news': error_msg,
                'articles_count': 0,
                'search_timestamp': self._get_current_timestamp(),
                'status': 'error',
                'error': str(e)
            }
    
    def _extract_articles(self, result_text: str) -> List[Dict[str, str]]:
        """
        Extract structured article data from agent result.
        
        Args:
            result_text: Raw result text from agent
            
        Returns:
            List of article dictionaries
        """
        articles = []
        
        # Simple parsing - in a real implementation, you might use more sophisticated parsing
        lines = result_text.split('\n')
        current_article = {}
        
        for line in lines:
            line = line.strip()
            if line.startswith('Article'):
                if current_article:
                    articles.append(current_article)
                current_article = {}
            elif line.startswith('Title:'):
                current_article['title'] = line.replace('Title:', '').strip()
            elif line.startswith('Content:'):
                current_article['content'] = line.replace('Content:', '').strip()
            elif line.startswith('Source:'):
                current_article['url'] = line.replace('Source:', '').strip()
        
        if current_article:
            articles.append(current_article)
        
        return articles
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        from datetime import datetime
        return datetime.now().isoformat()
