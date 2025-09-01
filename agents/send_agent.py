"""
Send Agent for Daily Market Digest

This agent is responsible for sending the final market summaries
to Telegram channels in multiple languages.
"""

from crewai import Agent
from typing import Dict, Any, List
import asyncio
from utils.telegram_client import TelegramClient
from utils.logger import LoggerMixin
from utils.helpers import format_timestamp


class SendAgent(LoggerMixin):
    """Agent responsible for sending market summaries to Telegram."""
    
    def __init__(self):
        super().__init__("SendAgent")
        self.telegram_client = TelegramClient()
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI send agent."""
        return Agent(
            role="Telegram Content Publisher",
            goal="Send market summaries to Telegram channels with proper formatting and timing",
            backstory="""You are a social media manager specializing in financial content 
            distribution. You have extensive experience managing Telegram channels for 
            financial institutions and understand how to optimize content for maximum 
            engagement. You know how to format messages for different languages, handle 
            message length limits, and ensure timely delivery. You are responsible for 
            the final presentation of financial content to the audience.""",
            verbose=True,
            allow_delegation=False,
            memory=False
        )
    
    def _send_to_telegram(self, content: str, language: str = "en") -> str:
        """
        Send content to Telegram channel.
        
        Args:
            content: Content to send
            language: Language code for formatting
            
        Returns:
            Status message
        """
        try:
            self.log_info(f"Sending content to Telegram in {language}")
            
            # Format content for Telegram
            formatted_content = self.telegram_client.format_summary_for_telegram(content, language)
            
            # Send message synchronously using requests to avoid event loop issues
            import requests
            
            bot_token = self.telegram_client.bot_token
            channel_id = self.telegram_client.channel_id
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            data = {
                'chat_id': channel_id,
                'text': formatted_content,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, data=data, timeout=30)
            response.raise_for_status()
            
            return f"Successfully sent {language} summary to Telegram"
            
        except Exception as e:
            error_msg = f"Error sending to Telegram: {str(e)}"
            self.log_error(error_msg)
            return error_msg
    
    def execute(self, translation_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the send agent to post summaries to Telegram.
        
        Args:
            translation_results: Results from the translation agent
            
        Returns:
            Dictionary containing sending results and metadata
        """
        try:
            self.log_info("Starting Telegram distribution")
            
            if translation_results.get('status') != 'success':
                raise ValueError("Translation results indicate failure")
            
            translations = translation_results.get('translations', {})
            if not translations:
                raise ValueError("No translations provided for sending")
            
            # Send each translation
            send_results = {}
            success_count = 0
            
            for language, content in translations.items():
                try:
                    status = self._send_to_telegram(content, language)
                    send_results[language] = {
                        'status': 'success' if 'Successfully' in status else 'error',
                        'message': status,
                        'timestamp': format_timestamp()
                    }
                    
                    if 'Successfully' in status:
                        success_count += 1
                        self.log_info(f"Successfully sent {language} summary")
                    else:
                        self.log_error(f"Failed to send {language} summary: {status}")
                    
                    # Small delay between messages
                    import time
                    time.sleep(2)
                    
                except Exception as e:
                    error_msg = f"Error sending {language} summary: {str(e)}"
                    self.log_error(error_msg)
                    send_results[language] = {
                        'status': 'error',
                        'message': error_msg,
                        'timestamp': format_timestamp()
                    }
            
            # Send success notification
            self._send_success_notification(translation_results, send_results)
            
            send_agent_results = {
                'send_results': send_results,
                'languages_sent': len(send_results),
                'successful_sends': success_count,
                'send_timestamp': format_timestamp(),
                'status': 'success' if success_count > 0 else 'error',
                'total_translations': len(translations),
                # Bubble up article count for final summary
                'source_articles': translation_results.get('source_articles', 0)
            }
            
            self.log_info(f"Distribution completed. Successfully sent {success_count}/{len(translations)} languages")
            return send_agent_results
            
        except Exception as e:
            error_msg = f"Send agent execution failed: {str(e)}"
            self.log_error(error_msg)
            
            # Try to send error notification
            try:
                self._send_error_notification(error_msg)
            except:
                pass
            
            return {
                'send_results': {},
                'languages_sent': 0,
                'successful_sends': 0,
                'send_timestamp': format_timestamp(),
                'status': 'error',
                'error': str(e)
            }
    
    def _send_success_notification(self, translation_results: Dict[str, Any], 
                                 send_results: Dict[str, Any]) -> None:
        """
        Send success notification to Telegram.
        
        Args:
            translation_results: Results from translation agent
            send_results: Results from sending process
        """
        try:
            # Derive simple numeric stats
            source_articles = 0
            try:
                source_articles = int(translation_results.get('source_articles', 0))
            except Exception:
                pass
            stats = {
                'articles_processed': source_articles,
                'languages_translated': translation_results.get('languages_translated', 0),
                'processing_time': 'N/A',
                'timestamp': format_timestamp()
            }
            
            # Send notification synchronously using requests
            import requests
            
            bot_token = self.telegram_client.bot_token
            channel_id = self.telegram_client.channel_id
            
            stats_text = f"✅ <b>Daily Market Digest Completed</b>\n\n"
            stats_text += f"📊 <b>Summary Statistics:</b>\n"
            stats_text += f"• Articles processed: {stats.get('articles_processed', 0)}\n"
            stats_text += f"• Languages translated: {stats.get('languages_translated', 0)}\n"
            stats_text += f"• Processing time: {stats.get('processing_time', 'N/A')}\n"
            stats_text += f"• Generated at: {stats.get('timestamp', 'N/A')}"
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            data = {
                'chat_id': channel_id,
                'text': stats_text,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, data=data, timeout=30)
            response.raise_for_status()
                
        except Exception as e:
            self.log_error(f"Failed to send success notification: {str(e)}")
    
    def _send_error_notification(self, error_message: str) -> None:
        """
        Send error notification to Telegram.
        
        Args:
            error_message: Error message to send
        """
        try:
            # Send error notification synchronously using requests
            import requests
            
            bot_token = self.telegram_client.bot_token
            channel_id = self.telegram_client.channel_id
            
            formatted_error = f"⚠️ <b>Daily Market Digest Error</b>\n\n{error_message}"
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            data = {
                'chat_id': channel_id,
                'text': formatted_error,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, data=data, timeout=30)
            response.raise_for_status()
                
        except Exception as e:
            self.log_error(f"Failed to send error notification: {str(e)}")
    
    def get_send_status_summary(self, send_results: Dict[str, Any]) -> str:
        """
        Generate a summary of sending results.
        
        Args:
            send_results: Results from sending process
            
        Returns:
            Formatted status summary
        """
        total = send_results.get('total_translations', 0)
        successful = send_results.get('successful_sends', 0)
        failed = total - successful
        
        summary = f"📊 Distribution Summary:\n"
        summary += f"• Total languages: {total}\n"
        summary += f"• Successfully sent: {successful}\n"
        summary += f"• Failed: {failed}\n"
        summary += f"• Success rate: {(successful/total*100):.1f}%" if total > 0 else "• Success rate: 0%"
        
        return summary
