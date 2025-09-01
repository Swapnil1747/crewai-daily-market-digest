#!/usr/bin/env python3
"""
Daily Market Digest - Main Application

A CrewAI-based system that automatically generates and distributes
daily financial market summaries after US markets close.

Workflow:
1. Search Agent: Fetches latest financial news
2. Summary Agent: Generates market summary
3. Formatting Agent: Adds charts and formatting
4. Translation Agent: Translates to multiple languages
5. Send Agent: Posts to Telegram channels
"""

import os
import sys
import time
import asyncio
from datetime import datetime, timezone
from typing import Dict, Any, Optional

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.helpers import load_environment, validate_api_keys, format_timestamp
from utils.logger import setup_logger, get_logger
from agents import SearchAgent, SummaryAgent, FormattingAgent, TranslationAgent, SendAgent


class DailyMarketDigest:
    """Main orchestrator for the daily market digest system."""
    
    def __init__(self):
        """Initialize the daily market digest system."""
        # Load environment variables
        load_environment()
        
        # Setup logging
        self.logger = setup_logger("DailyMarketDigest")
        
        # Validate API keys
        self.api_keys_valid = self._validate_environment()
        
        # Initialize agents
        self.agents = self._initialize_agents()
        
        # Execution results
        self.execution_results = {}
    
    def _validate_environment(self) -> bool:
        """
        Validate environment setup and API keys.
        
        Returns:
            True if environment is valid, False otherwise
        """
        try:
            self.logger.info("Validating environment setup...")
            
            # Check API keys
            api_validation = validate_api_keys()
            missing_keys = [key for key, valid in api_validation.items() if not valid]
            
            if missing_keys:
                self.logger.error(f"Missing API keys: {', '.join(missing_keys)}")
                return False
            
            self.logger.info("Environment validation successful")
            return True
            
        except Exception as e:
            self.logger.error(f"Environment validation failed: {str(e)}")
            return False
    
    def _initialize_agents(self) -> Dict[str, Any]:
        """
        Initialize all CrewAI agents.
        
        Returns:
            Dictionary containing initialized agents
        """
        try:
            self.logger.info("Initializing CrewAI agents...")
            
            agents = {
                'search': SearchAgent(),
                'summary': SummaryAgent(),
                'formatting': FormattingAgent(),
                'translation': TranslationAgent(),
                'send': SendAgent()
            }
            
            self.logger.info("All agents initialized successfully")
            return agents
            
        except Exception as e:
            self.logger.error(f"Agent initialization failed: {str(e)}")
            raise
    
    def execute_workflow(self, context: str = "") -> Dict[str, Any]:
        """
        Execute the complete daily market digest workflow.
        
        Args:
            context: Additional context for the workflow
            
        Returns:
            Dictionary containing execution results and metadata
        """
        start_time = time.time()
        
        try:
            if not self.api_keys_valid:
                raise ValueError("Environment validation failed")
            
            self.logger.info("Starting daily market digest workflow")
            
            # Step 1: Search for financial news
            self.logger.info("Step 1: Executing Search Agent")
            search_results = self.agents['search'].execute(context)
            self.execution_results['search'] = search_results
            
            if search_results.get('status') != 'success':
                raise ValueError(f"Search agent failed: {search_results.get('error', 'Unknown error')}")
            
            # Step 2: Generate market summary
            self.logger.info("Step 2: Executing Summary Agent")
            summary_results = self.agents['summary'].execute(search_results)
            self.execution_results['summary'] = summary_results
            
            if summary_results.get('status') != 'success':
                raise ValueError(f"Summary agent failed: {summary_results.get('error', 'Unknown error')}")
            
            # Step 3: Format summary with charts
            self.logger.info("Step 3: Executing Formatting Agent")
            formatting_results = self.agents['formatting'].execute(summary_results)
            self.execution_results['formatting'] = formatting_results
            
            if formatting_results.get('status') != 'success':
                raise ValueError(f"Formatting agent failed: {formatting_results.get('error', 'Unknown error')}")
            
            # Step 4: Translate to multiple languages
            self.logger.info("Step 4: Executing Translation Agent")
            translation_results = self.agents['translation'].execute(formatting_results)
            self.execution_results['translation'] = translation_results
            
            if translation_results.get('status') != 'success':
                raise ValueError(f"Translation agent failed: {translation_results.get('error', 'Unknown error')}")
            
            # Step 5: Send to Telegram
            self.logger.info("Step 5: Executing Send Agent")
            send_results = self.agents['send'].execute(translation_results)
            self.execution_results['send'] = send_results
            
            # Calculate execution time
            execution_time = time.time() - start_time
            
            # Determine overall status: success only if all steps succeeded
            all_success = all(
                result.get('status') == 'success' for result in self.execution_results.values()
            )
            overall_status = 'success' if all_success else 'error'

            # Prepare final results
            final_results = {
                'status': overall_status,
                'execution_time': execution_time,
                'timestamp': format_timestamp(),
                'steps_completed': len(self.execution_results),
                'results': self.execution_results,
                'summary': self._generate_execution_summary()
            }
            
            self.logger.info(f"Workflow completed successfully in {execution_time:.2f} seconds")
            return final_results
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Workflow execution failed: {str(e)}"
            self.logger.error(error_msg)
            
            return {
                'status': 'error',
                'execution_time': execution_time,
                'timestamp': format_timestamp(),
                'steps_completed': len(self.execution_results),
                'results': self.execution_results,
                'error': str(e)
            }
    
    def _generate_execution_summary(self) -> str:
        """
        Generate a summary of the execution results.
        
        Returns:
            Formatted execution summary
        """
        summary = "📊 Daily Market Digest Execution Summary\n\n"
        
        # Add step-by-step results
        for step_name, results in self.execution_results.items():
            status = results.get('status', 'unknown')
            status_emoji = "✅" if status == 'success' else "❌"
            
            summary += f"{status_emoji} {step_name.title()}: {status}\n"
            
            # Add step-specific details
            if step_name == 'search':
                articles_count = results.get('articles_count', 0)
                summary += f"   • Articles found: {articles_count}\n"
            
            elif step_name == 'summary':
                word_count = results.get('word_count', 0)
                summary += f"   • Summary length: {word_count} words\n"
            
            elif step_name == 'formatting':
                chart_count = results.get('chart_count', 0)
                summary += f"   • Charts added: {chart_count}\n"
            
            elif step_name == 'translation':
                languages_count = results.get('languages_translated', 0)
                summary += f"   • Languages translated: {languages_count}\n"
            
            elif step_name == 'send':
                successful_sends = results.get('successful_sends', 0)
                total_sends = results.get('total_translations', 0)
                summary += f"   • Messages sent: {successful_sends}/{total_sends}\n"
            
            summary += "\n"
        
        return summary
    
    def print_results(self, results: Dict[str, Any]) -> None:
        """
        Print execution results in a formatted way.
        
        Args:
            results: Execution results to print
        """
        print("\n" + "="*60)
        print("📈 DAILY MARKET DIGEST EXECUTION RESULTS")
        print("="*60)
        
        # Print status
        status = results.get('status', 'unknown')
        status_emoji = "✅" if status == 'success' else "❌"
        print(f"\n{status_emoji} Status: {status.upper()}")
        
        # Print execution time
        execution_time = results.get('execution_time', 0)
        print(f"⏱️  Execution Time: {execution_time:.2f} seconds")
        
        # Print timestamp
        timestamp = results.get('timestamp', 'N/A')
        print(f"🕐 Timestamp: {timestamp}")
        
        # Print steps completed
        steps_completed = results.get('steps_completed', 0)
        print(f"📋 Steps Completed: {steps_completed}/5")
        
        # Print error if any
        if status == 'error':
            error = results.get('error', 'Unknown error')
            print(f"\n❌ Error: {error}")
        
        # Print detailed summary
        if 'summary' in results:
            print(f"\n{results['summary']}")
        
        print("="*60)


def main():
    """Main entry point for the daily market digest application."""
    try:
        print("🚀 Starting Daily Market Digest System")
        print("="*50)
        
        # Initialize the system
        digest_system = DailyMarketDigest()
        
        # Execute the workflow
        results = digest_system.execute_workflow()
        
        # Print results
        digest_system.print_results(results)
        
        # Exit with appropriate code
        if results.get('status') == 'success':
            print("\n✅ Daily Market Digest completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ Daily Market Digest failed!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Execution interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
