"""
Formatting Agent for Daily Market Digest

This agent is responsible for adding charts, images, and improving
the overall formatting of the market summary.
"""

from crewai import Agent
from typing import Dict, Any, List
from utils.api_clients import LiteLLMClient
from utils.logger import LoggerMixin
from utils.helpers import clean_text


class FormattingAgent(LoggerMixin):
    """Agent responsible for formatting and enhancing market summaries."""
    
    def __init__(self):
        super().__init__("FormattingAgent")
        self.llm_client = LiteLLMClient()
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI formatting agent."""
        return Agent(
            role="Financial Content Formatter",
            goal="Enhance market summaries with charts, images, and professional formatting",
            backstory="""You are a senior financial content editor with expertise in 
            creating visually appealing and informative financial reports. You have 
            worked for major financial publications and understand how to present 
            complex market data in an engaging and accessible way. You excel at 
            identifying where charts and images would enhance understanding and 
            know how to format content for maximum readability and impact.""",
            verbose=True,
            allow_delegation=False,
            memory=False
        )
    
    def _format_with_charts(self, summary: str) -> str:
        """
        Add chart placeholders and enhance formatting.
        
        Args:
            summary: Original market summary
            
        Returns:
            Formatted summary with chart placeholders
        """
        try:
            self.log_info("Adding charts and formatting to summary")
            
            # Use LiteLLM to add chart placeholders
            formatted_summary = self.llm_client.format_with_charts(summary)
            
            # Clean and enhance the formatting
            enhanced_summary = self._enhance_formatting(formatted_summary)
            
            self.log_info("Successfully formatted summary with charts")
            return enhanced_summary
            
        except Exception as e:
            error_msg = f"Error formatting summary: {str(e)}"
            self.log_error(error_msg)
            return summary  # Return original if formatting fails
    
    def execute(self, summary_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the formatting agent to enhance the summary.
        
        Args:
            summary_results: Results from the summary agent
            
        Returns:
            Dictionary containing formatted summary and metadata
        """
        try:
            self.log_info("Starting summary formatting")
            
            if summary_results.get('status') != 'success':
                raise ValueError("Summary results indicate failure")
            
            summary = summary_results.get('summary', '')
            if not summary:
                raise ValueError("No summary provided for formatting")
            
            # Format directly via LLM
            result = self._format_with_charts(summary)
            processed_summary = self._process_formatted_summary(result)
            
            formatting_results = {
                'formatted_summary': processed_summary,
                'chart_count': self._count_charts(processed_summary),
                'formatting_timestamp': self._get_current_timestamp(),
                'status': 'success',
                'original_summary': summary_results.get('summary', ''),
                # Carry forward article count for stats
                'source_articles': summary_results.get('source_articles', 0)
            }
            
            self.log_info(f"Formatting completed successfully. Added {formatting_results['chart_count']} charts")
            return formatting_results
            
        except Exception as e:
            error_msg = f"Formatting agent execution failed: {str(e)}"
            self.log_error(error_msg)
            return {
                'formatted_summary': summary_results.get('summary', ''),
                'chart_count': 0,
                'formatting_timestamp': self._get_current_timestamp(),
                'status': 'error',
                'error': str(e)
            }
    
    def _process_formatted_summary(self, raw_formatted: str) -> str:
        """
        Process and clean the formatted summary.
        
        Args:
            raw_formatted: Raw formatted summary from agent
            
        Returns:
            Processed and cleaned formatted summary
        """
        try:
            # Clean the text
            cleaned_summary = clean_text(raw_formatted)
            
            # Ensure proper chart placeholder formatting
            cleaned_summary = self._standardize_chart_placeholders(cleaned_summary)
            
            # Enhance visual formatting
            cleaned_summary = self._enhance_visual_formatting(cleaned_summary)
            
            return cleaned_summary
            
        except Exception as e:
            self.log_error(f"Error processing formatted summary: {str(e)}")
            return raw_formatted
    
    def _standardize_chart_placeholders(self, summary: str) -> str:
        """
        Standardize chart placeholder formatting.
        
        Args:
            summary: Summary text with chart placeholders
            
        Returns:
            Summary with standardized chart placeholders
        """
        import re
        
        # Find and standardize chart placeholders
        chart_patterns = [
            r'\[CHART:\s*(.*?)\]',
            r'\[Chart:\s*(.*?)\]',
            r'\[chart:\s*(.*?)\]',
            r'Chart:\s*(.*?)(?=\n|$)',
            r'chart:\s*(.*?)(?=\n|$)'
        ]
        
        standardized_summary = summary
        
        for pattern in chart_patterns:
            matches = re.findall(pattern, standardized_summary, re.IGNORECASE)
            for match in matches:
                old_placeholder = f"[CHART: {match}]" if "[CHART:" in standardized_summary else f"Chart: {match}"
                new_placeholder = f"[CHART: {match.strip()}]"
                standardized_summary = standardized_summary.replace(old_placeholder, new_placeholder)
        
        return standardized_summary
    
    def _enhance_visual_formatting(self, summary: str) -> str:
        """
        Enhance visual formatting of the summary.
        
        Args:
            summary: Summary text to enhance
            
        Returns:
            Enhanced summary with better visual formatting
        """
        lines = summary.split('\n')
        enhanced_lines = []
        
        for line in lines:
            line = line.strip()
            
            # Add spacing around chart placeholders
            if '[CHART:' in line:
                enhanced_lines.append('')  # Add space before chart
                enhanced_lines.append(line)
                enhanced_lines.append('')  # Add space after chart
            else:
                enhanced_lines.append(line)
        
        # Remove consecutive empty lines
        cleaned_lines = []
        prev_empty = False
        
        for line in enhanced_lines:
            if line.strip() == '':
                if not prev_empty:
                    cleaned_lines.append(line)
                prev_empty = True
            else:
                cleaned_lines.append(line)
                prev_empty = False
        
        return '\n'.join(cleaned_lines)
    
    def _enhance_formatting(self, summary: str) -> str:
        """
        Additional formatting enhancements.
        
        Args:
            summary: Summary to enhance
            
        Returns:
            Enhanced summary
        """
        # Add section dividers
        summary = summary.replace('🔍 Market Overview:', '\n🔍 Market Overview:\n')
        summary = summary.replace('📰 Key Highlights:', '\n📰 Key Highlights:\n')
        summary = summary.replace('💡 Market Sentiment:', '\n💡 Market Sentiment:\n')
        summary = summary.replace('🎯 Key Focus:', '\n🎯 Key Focus:\n')
        
        # Ensure proper spacing
        summary = summary.replace('\n\n\n', '\n\n')
        
        return summary
    
    def _count_charts(self, summary: str) -> int:
        """
        Count the number of chart placeholders in the summary.
        
        Args:
            summary: Summary text to analyze
            
        Returns:
            Number of chart placeholders
        """
        import re
        chart_matches = re.findall(r'\[CHART:', summary, re.IGNORECASE)
        return len(chart_matches)
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        from datetime import datetime
        return datetime.now().isoformat()
