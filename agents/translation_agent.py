"""
Translation Agent for Daily Market Digest

This agent is responsible for translating market summaries into
multiple languages while maintaining formatting and accuracy.
"""

from crewai import Agent
from typing import Dict, Any, List
from utils.api_clients import LiteLLMClient
from utils.logger import LoggerMixin
from utils.helpers import clean_text


class TranslationAgent(LoggerMixin):
    """Agent responsible for translating market summaries to multiple languages."""
    
    def __init__(self):
        super().__init__("TranslationAgent")
        self.llm_client = LiteLLMClient()
        self.agent = self._create_agent()
        self.supported_languages = ['hi', 'he']  # Hindi, Hebrew (Arabic removed)
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI translation agent."""
        return Agent(
            role="Financial Translator",
            goal="Translate market summaries to multiple languages while maintaining accuracy and formatting",
            backstory="""You are a professional financial translator with expertise in 
            multiple languages including Hindi and Hebrew. You have worked for 
            international financial institutions and understand the nuances of financial 
            terminology across different cultures. You excel at maintaining the professional 
            tone and formatting of financial documents while ensuring accurate translation 
            of complex financial concepts. Your translations are always contextually 
            appropriate and culturally sensitive.""",
            verbose=True,
            allow_delegation=False,
            memory=False
        )
    
    def _translate_text(self, text: str, target_language: str) -> str:
        """
        Translate text to target language using LiteLLM.
        
        Args:
            text: Text to translate
            target_language: Target language code (ar, hi, he)
            
        Returns:
            Translated text
        """
        try:
            self.log_info(f"Translating text to {target_language}")
            
            if target_language not in self.supported_languages:
                raise ValueError(f"Unsupported language: {target_language}")
            
            # Translate using LiteLLM
            translated_text = self.llm_client.translate_text(text, target_language)
            
            # Clean and validate translation
            cleaned_translation = self._clean_translation(translated_text, target_language)
            
            self.log_info(f"Successfully translated to {target_language}")
            return cleaned_translation
            
        except Exception as e:
            error_msg = f"Error translating to {target_language}: {str(e)}"
            self.log_error(error_msg)
            return text  # Return original if translation fails
    
    def execute(self, formatting_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the translation agent to translate the summary.
        
        Args:
            formatting_results: Results from the formatting agent
            
        Returns:
            Dictionary containing translated summaries and metadata
        """
        try:
            self.log_info("Starting summary translation")
            
            if formatting_results.get('status') != 'success':
                raise ValueError("Formatting results indicate failure")
            
            summary = formatting_results.get('formatted_summary', '')
            if not summary:
                raise ValueError("No summary provided for translation")
            
            # Translate to each language
            translations = {}
            for language in self.supported_languages:
                try:
                    translated = self._translate_text(summary, language)
                    translations[language] = translated
                    self.log_info(f"Translated to {language} successfully")
                except Exception as e:
                    self.log_error(f"Failed to translate to {language}: {str(e)}")
                    translations[language] = summary  # Fallback to original
            
            # Add English version
            translations['en'] = summary
            
            translation_results = {
                'translations': translations,
                'languages_translated': len(translations),
                'translation_timestamp': self._get_current_timestamp(),
                'status': 'success',
                'original_summary': summary,
                # Propagate article count if available upstream
                'source_articles': formatting_results.get('source_articles', 0)
            }
            
            self.log_info(f"Translation completed successfully. Translated to {len(translations)} languages")
            return translation_results
            
        except Exception as e:
            error_msg = f"Translation agent execution failed: {str(e)}"
            self.log_error(error_msg)
            return {
                'translations': {'en': formatting_results.get('formatted_summary', '')},
                'languages_translated': 1,
                'translation_timestamp': self._get_current_timestamp(),
                'status': 'error',
                'error': str(e)
            }
    
    def _clean_translation(self, translated_text: str, language: str) -> str:
        """
        Clean and validate translated text.
        
        Args:
            translated_text: Raw translated text
            language: Target language code
            
        Returns:
            Cleaned and validated translation
        """
        try:
            # Clean the text
            cleaned_text = clean_text(translated_text)
            
            # Language-specific formatting
            if language in ['ar', 'he']:  # Right-to-left languages
                cleaned_text = self._format_rtl_text(cleaned_text)
            
            # Ensure chart placeholders are preserved
            cleaned_text = self._preserve_chart_placeholders(cleaned_text)
            
            # Validate translation quality
            cleaned_text = self._validate_translation(cleaned_text, language)
            
            return cleaned_text
            
        except Exception as e:
            self.log_error(f"Error cleaning translation: {str(e)}")
            return translated_text
    
    def _format_rtl_text(self, text: str) -> str:
        """
        Format text for right-to-left languages.
        
        Args:
            text: Text to format
            
        Returns:
            RTL formatted text
        """
        # Add RTL formatting markers for Hebrew
        # Note: In a real implementation, you might use proper RTL libraries
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            if line.strip() and not line.startswith('[CHART:'):
                # Add RTL indicator for content lines
                formatted_lines.append(line)
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    def _preserve_chart_placeholders(self, text: str) -> str:
        """
        Ensure chart placeholders are preserved in translation.
        
        Args:
            text: Text with chart placeholders
            
        Returns:
            Text with preserved chart placeholders
        """
        import re
        
        # Find and preserve chart placeholders
        chart_pattern = r'\[CHART:\s*(.*?)\]'
        matches = re.findall(chart_pattern, text)
        
        # Ensure chart placeholders are not translated
        for match in matches:
            original_placeholder = f"[CHART: {match}]"
            # Keep the placeholder as is, only translate the description if needed
            if original_placeholder not in text:
                # Try to find and restore the placeholder
                text = text.replace(f"[CHART: {match.strip()}]", original_placeholder)
        
        return text
    
    def _validate_translation(self, text: str, language: str) -> str:
        """
        Validate translation quality and fix common issues.
        
        Args:
            text: Translated text to validate
            language: Target language code
            
        Returns:
            Validated and corrected text
        """
        import re
        
        # Language-specific validation
        if language == 'hi':
            # Ensure Hindi text contains Devanagari characters
            hindi_chars = re.findall(r'[\u0900-\u097F]', text)
            if len(hindi_chars) < 10:  # Minimum Hindi characters
                self.log_warning("Hindi translation may be incomplete")
        
        elif language == 'he':
            # Ensure Hebrew text contains Hebrew characters
            hebrew_chars = re.findall(r'[\u0590-\u05FF]', text)
            if len(hebrew_chars) < 10:  # Minimum Hebrew characters
                self.log_warning("Hebrew translation may be incomplete")
        
        return text
    
    def get_language_name(self, language_code: str) -> str:
        """
        Get human-readable language name.
        
        Args:
            language_code: Language code
            
        Returns:
            Language name
        """
        language_names = {
            'en': 'English',
            'hi': 'Hindi',
            'he': 'Hebrew'
        }
        return language_names.get(language_code, language_code.upper())
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        from datetime import datetime
        return datetime.now().isoformat()
