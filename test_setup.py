#!/usr/bin/env python3
"""
Test Setup Script for Daily Market Digest

This script tests the basic setup and imports to ensure everything is working correctly.
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported."""
    print("[TEST] Testing imports...")
    
    try:
        # Test basic imports
        import requests
        print("[OK] requests imported successfully")
        
        import litellm
        print("[OK] litellm imported successfully")
        
        import crewai
        print("[OK] crewai imported successfully")
        
        from telegram import Bot
        print("[OK] telegram imported successfully")
        
        # Serper is used via HTTP; no Python package import needed
        print("[OK] Serper HTTP usage (no import required)")
        
        # Test project imports
        from utils.helpers import load_environment, validate_api_keys
        print("[OK] utils.helpers imported successfully")
        
        from utils.logger import setup_logger
        print("[OK] utils.logger imported successfully")
        
        from agents import SearchAgent, SummaryAgent, FormattingAgent, TranslationAgent, SendAgent
        print("[OK] agents imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"[ERROR] Import error: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return False

def test_environment():
    """Test environment setup."""
    print("\n[TEST] Testing environment setup...")
    
    try:
        from utils.helpers import load_environment, validate_api_keys
        
        # Load environment
        load_environment()
        print("[OK] Environment loaded successfully")
        
        # Check API keys (will show warnings for missing keys)
        api_validation = validate_api_keys()
        print("[OK] API key validation completed")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Environment test failed: {e}")
        return False

def test_logging():
    """Test logging setup."""
    print("\n[TEST] Testing logging setup...")
    
    try:
        from utils.logger import setup_logger
        
        logger = setup_logger("TestLogger")
        logger.info("Test log message")
        print("[OK] Logging setup successful")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Logging test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("Daily Market Digest - Setup Test")
    print("="*50)
    
    tests = [
        ("Import Test", test_imports),
        ("Environment Test", test_environment),
        ("Logging Test", test_logging)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n[RUN] {test_name}...")
        if test_func():
            passed += 1
            print(f"[OK] {test_name} passed")
        else:
            print(f"[ERROR] {test_name} failed")
    
    print("\n" + "="*50)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("All tests passed! Setup is ready.")
        print("\nNext steps:")
        print("1. Copy env_example.txt to .env")
        print("2. Add your API keys to .env")
        print("3. Run: python daily_market_digest.py")
        return 0
    else:
        print("Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
