"""
Telegram Client for Daily Market Digest

Provides functionality to send market summaries to Telegram channels
with support for multiple languages and formatting.
"""

import os
import asyncio
from typing import Optional, List, Dict, Any
from telegram import Bot
from telegram.error import TelegramError
from .logger import LoggerMixin


class TelegramClient(LoggerMixin):
    """Client for Telegram bot integration."""
    
    def __init__(self):
        super().__init__("TelegramClient")
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.channel_id = os.getenv('TELEGRAM_CHANNEL_ID')
        
        if not self.bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN not found in environment variables")
        
        if not self.channel_id:
            raise ValueError("TELEGRAM_CHANNEL_ID not found in environment variables")
        # Do not bind a Bot to a potentially closed event loop; create per-send
    
    async def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """
        Send message to Telegram channel.
        
        Args:
            text: Message text to send
            parse_mode: Parse mode for formatting (HTML, Markdown)
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            self.log_info(f"Sending message to channel: {self.channel_id}")
            
            # Create a fresh Bot bound to the current running event loop
            bot = Bot(token=self.bot_token)

            # Split long messages if needed (Telegram limit is 4096 characters)
            if len(text) > 4000:
                messages = self._split_message(text)
                for i, message in enumerate(messages):
                    await bot.send_message(
                        chat_id=self.channel_id,
                        text=message,
                        parse_mode=parse_mode
                    )
                    self.log_info(f"Sent message part {i+1}/{len(messages)}")
                    await asyncio.sleep(1)  # Small delay between messages
            else:
                await bot.send_message(
                    chat_id=self.channel_id,
                    text=text,
                    parse_mode=parse_mode
                )
            
            self.log_info("Message sent successfully")
            return True
            
        except TelegramError as e:
            self.log_error(f"Telegram error: {str(e)}")
            return False
        except Exception as e:
            self.log_error(f"Unexpected error sending message: {str(e)}")
            return False
    
    def _split_message(self, text: str, max_length: int = 4000) -> List[str]:
        """
        Split long message into smaller chunks.
        
        Args:
            text: Text to split
            max_length: Maximum length per chunk
            
        Returns:
            List of message chunks
        """
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        current_chunk = ""
        
        # Split by paragraphs first
        paragraphs = text.split('\n\n')
        
        for paragraph in paragraphs:
            if len(current_chunk) + len(paragraph) + 2 <= max_length:
                current_chunk += paragraph + '\n\n'
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = paragraph + '\n\n'
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # If still too long, split by sentences
        if any(len(chunk) > max_length for chunk in chunks):
            new_chunks = []
            for chunk in chunks:
                if len(chunk) <= max_length:
                    new_chunks.append(chunk)
                else:
                    sentences = chunk.split('. ')
                    current_sentence_chunk = ""
                    for sentence in sentences:
                        if len(current_sentence_chunk) + len(sentence) + 2 <= max_length:
                            current_sentence_chunk += sentence + '. '
                        else:
                            if current_sentence_chunk:
                                new_chunks.append(current_sentence_chunk.strip())
                            current_sentence_chunk = sentence + '. '
                    if current_sentence_chunk:
                        new_chunks.append(current_sentence_chunk.strip())
            chunks = new_chunks
        
        return chunks
    
    async def send_market_summary(self, summary_data: Dict[str, str]) -> bool:
        """
        Send market summary in multiple languages.
        
        Args:
            summary_data: Dictionary with language codes as keys and summaries as values
            
        Returns:
            True if all messages sent successfully, False otherwise
        """
        try:
            self.log_info("Sending market summary to Telegram")
            
            success_count = 0
            total_messages = len(summary_data)
            
            for language, summary in summary_data.items():
                language_names = {
                    'en': 'English',
                    'hi': 'Hindi',
                    'he': 'Hebrew'
                }
                
                language_name = language_names.get(language, language.upper())
                
                # Add language header
                formatted_summary = f"🌍 {language_name} Version\n\n{summary}"
                
                success = await self.send_message(formatted_summary)
                if success:
                    success_count += 1
                    self.log_info(f"Sent {language_name} summary successfully")
                else:
                    self.log_error(f"Failed to send {language_name} summary")
                
                # Small delay between messages
                await asyncio.sleep(2)
            
            success_rate = success_count / total_messages if total_messages > 0 else 0
            self.log_info(f"Sent {success_count}/{total_messages} summaries successfully")
            
            return success_rate > 0.5  # Return True if more than half succeeded
            
        except Exception as e:
            self.log_error(f"Error sending market summary: {str(e)}")
            return False
    
    async def send_error_notification(self, error_message: str) -> bool:
        """
        Send error notification to Telegram channel.
        
        Args:
            error_message: Error message to send
            
        Returns:
            True if notification sent successfully, False otherwise
        """
        try:
            formatted_error = f"⚠️ <b>Daily Market Digest Error</b>\n\n{error_message}"
            return await self.send_message(formatted_error)
        except Exception as e:
            self.log_error(f"Failed to send error notification: {str(e)}")
            return False
    
    async def send_success_notification(self, summary_stats: Dict[str, Any]) -> bool:
        """
        Send success notification with summary statistics.
        
        Args:
            summary_stats: Dictionary with summary statistics
            
        Returns:
            True if notification sent successfully, False otherwise
        """
        try:
            stats_text = f"✅ <b>Daily Market Digest Completed</b>\n\n"
            stats_text += f"📊 <b>Summary Statistics:</b>\n"
            stats_text += f"• Articles processed: {summary_stats.get('articles_processed', 0)}\n"
            stats_text += f"• Languages translated: {summary_stats.get('languages_translated', 0)}\n"
            stats_text += f"• Processing time: {summary_stats.get('processing_time', 'N/A')}\n"
            stats_text += f"• Generated at: {summary_stats.get('timestamp', 'N/A')}"
            
            return await self.send_message(stats_text)
        except Exception as e:
            self.log_error(f"Failed to send success notification: {str(e)}")
            return False
    
    def format_summary_for_telegram(self, summary: str, language: str = 'en') -> str:
        """
        Format summary for Telegram with proper HTML formatting.
        
        Args:
            summary: Raw summary text
            language: Language code
            
        Returns:
            Formatted summary for Telegram
        """
        # Minimal markdown-like to HTML conversion for bold/italics using regex on balanced pairs
        import re
        formatted = summary
        # Bold: **text** -> <b>text</b>
        formatted = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", formatted)
        # Italic: *text* -> <i>text</i> (avoid matching inside bold)
        formatted = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", formatted)
        
        # Add language-specific formatting (use Unicode RTL marks; avoid unsupported HTML tags like <div>)
        if language == 'he':
            RLE = '\u202B'  # Right-to-Left Embedding
            PDF = '\u202C'  # Pop Directional Formatting
            formatted = f"{RLE}{formatted}{PDF}"
        
        return formatted
