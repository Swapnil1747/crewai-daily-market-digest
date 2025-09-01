"""
CrewAI Agents Package for Daily Market Digest

This package contains all the specialized agents for the daily market digest system:
- Search Agent: Fetches financial news
- Summary Agent: Generates market summaries
- Formatting Agent: Formats content with charts
- Translation Agent: Translates to multiple languages
- Send Agent: Posts to Telegram
"""

from .search_agent import SearchAgent
from .summary_agent import SummaryAgent
from .formatting_agent import FormattingAgent
from .translation_agent import TranslationAgent
from .send_agent import SendAgent

__all__ = [
    'SearchAgent',
    'SummaryAgent', 
    'FormattingAgent',
    'TranslationAgent',
    'SendAgent'
]
