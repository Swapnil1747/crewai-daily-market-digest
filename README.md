# Daily Market Digest - CrewAI Trading Activity Summaries

An automated CrewAI-based backend system that generates daily financial market summaries after US markets close (01:30 IST).

## 🚀 Features

- **Automated News Collection**: Fetches latest US financial news using Serper API
- **Intelligent Summarization**: Generates concise market summaries (<500 words)
- **Multi-language Support**: Translates summaries to Arabic, Hindi, and Hebrew
- **Telegram Integration**: Automatically posts summaries to Telegram channels
- **Robust Error Handling**: Comprehensive logging and retry mechanisms
- **Modular Architecture**: Clean separation of concerns with dedicated agents

## 📋 Prerequisites

- Python 3.8 or higher
- Virtual environment (recommended)
- API keys for:
  - **Google API key** (for Gemini 2.0 Flash) - [Get it here](https://makersuite.google.com/app/apikey)
  - Serper (for news search) - `https://serper.dev/`
  - Telegram Bot Token - [Get it here](https://core.telegram.org/bots#how-do-i-create-a-bot)

## 🔧 Setup Instructions

> **📖 For detailed Gemini 2.0 Flash setup instructions, see [GEMINI_SETUP.md](GEMINI_SETUP.md)**

### 1. Virtual Environment Setup

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the project root:

```env
# LLM Configuration
LITELLM_MODEL=gemini/gemini-2.0-flash-exp
LITELLM_API_KEY=your_google_api_key

# Search Configuration (Serper.dev)
SERPER_API_KEY=your_serper_api_key

# Telegram Configuration
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHANNEL_ID=@your_channel_username

# Logging Configuration
LOG_LEVEL=INFO
```

### 4. Test the Setup

```bash
python test_setup.py
```

This will verify that all dependencies are installed correctly and the environment is properly configured.

### 5. Run the Application

```bash
python daily_market_digest.py
```

## 🏗️ Project Structure

```
daily_market_digest/
├── daily_market_digest.py      # Main application script
├── test_setup.py               # Setup verification script
├── requirements.txt            # Python dependencies
├── env_example.txt             # Environment variables template
├── README.md                   # This file
├── .env                        # Environment variables (create this)
├── agents/                     # CrewAI agents
│   ├── __init__.py
│   ├── search_agent.py         # News search agent
│   ├── summary_agent.py        # Summary generation agent
│   ├── formatting_agent.py     # Content formatting agent
│   ├── translation_agent.py    # Multi-language translation agent
│   └── send_agent.py           # Telegram sending agent
├── utils/                      # Utility functions
│   ├── __init__.py
│   ├── logger.py               # Logging configuration
│   ├── telegram_client.py      # Telegram bot integration
│   ├── api_clients.py          # API client configurations
│   └── helpers.py              # General helper functions
└── logs/                       # Application logs
    └── .gitkeep
```

## 🔄 Workflow

1. **Search Agent**: Fetches latest US financial news from the past hour
2. **Summary Agent**: Analyzes news and generates a concise market summary
3. **Formatting Agent**: Adds charts/images and formats content for readability
4. **Translation Agent**: Translates summary to Arabic, Hindi, and Hebrew
5. **Send Agent**: Posts the final formatted summary to Telegram

## 📊 Example Output

### English Summary
```
📈 Daily Market Digest - December 15, 2024

🔍 Market Overview:
- S&P 500: +0.8% (4,721.23)
- NASDAQ: +1.2% (14,963.23)
- DOW: +0.5% (37,305.16)

📰 Key Highlights:
• Fed signals potential rate cuts in 2024
• Tech stocks rally on AI breakthrough news
• Oil prices stabilize after OPEC+ decision

💡 Market Sentiment: Bullish
🎯 Key Focus: Federal Reserve policy decisions
```

### Arabic Translation
```
📈 ملخص السوق اليومي - 15 ديسمبر 2024

🔍 نظرة عامة على السوق:
- مؤشر S&P 500: +0.8% (4,721.23)
- مؤشر NASDAQ: +1.2% (14,963.23)
- مؤشر DOW: +0.5% (37,305.16)

📰 النقاط الرئيسية:
• البنك المركزي يشير إلى خفض محتمل للأسعار في 2024
• أسهم التكنولوجيا ترتفع على أخبار اختراق الذكاء الاصطناعي
• أسعار النفط تستقر بعد قرار أوبك+

💡 معنويات السوق: صاعدة
🎯 التركيز الرئيسي: قرارات السياسة النقدية للبنك المركزي
```

## 🛠️ Configuration Options

### LLM Models
The system is configured to use Google Gemini 2.0 Flash by default through LiteLLM:
- **Google Gemini 2.0 Flash** (default) - Fast, efficient model for real-time processing
- OpenAI (GPT-4, GPT-3.5-turbo) - Alternative option
- Anthropic (Claude-3, Claude-2) - Alternative option
- Local models (Ollama, etc.) - For offline processing

### Search Sources
- Serper API (default)
- Custom news APIs

### Translation Languages
Currently supports:
- Hindi (हिंदी)
- Hebrew (עברית)

## 🔍 Troubleshooting

### Common Issues

1. **API Key Errors**: Ensure all API keys are correctly set in `.env`
2. **Network Issues**: Check internet connectivity and API service status
3. **Telegram Bot**: Verify bot token and channel permissions
4. **Rate Limits**: Implement proper rate limiting for API calls

### Logs
Check the `logs/` directory for detailed application logs and error information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the logs in `logs/` directory
2. Review the troubleshooting section
3. Create an issue with detailed error information

---

**Note**: This system is designed for educational and informational purposes. Always verify financial information from official sources before making investment decisions.
