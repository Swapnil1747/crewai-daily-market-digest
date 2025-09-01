# Gemini 2.0 Flash Setup Guide

This guide will help you configure the Daily Market Digest system to use Google's Gemini 2.0 Flash model.

## 🚀 Why Gemini 2.0 Flash?

- **Speed**: Optimized for fast inference and real-time processing
- **Efficiency**: Cost-effective for high-volume text generation
- **Quality**: Excellent performance for financial analysis and summarization
- **Multilingual**: Strong capabilities for Arabic, Hindi, and Hebrew translations

## 🔑 Getting Your Google API Key

1. **Visit Google AI Studio**: Go to [https://makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)

2. **Sign In**: Use your Google account to sign in

3. **Create API Key**: 
   - Click "Create API Key"
   - Choose "Create API Key" option
   - Copy the generated API key

4. **Enable Gemini API** (if prompted):
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Enable the "Gemini API" for your project

## ⚙️ Configuration

### 1. Environment Setup

Copy the example environment file:
```bash
cp env_example.txt .env
```

### 2. Update .env File

Edit your `.env` file with your API keys:

```env
# LLM Configuration
LITELLM_MODEL=gemini/gemini-2.0-flash-exp
LITELLM_API_KEY=your_google_api_key_here

# Search Configuration
TAVILY_API_KEY=your_tavily_api_key_here

# Telegram Configuration
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHANNEL_ID=@your_channel_username_here

# Logging Configuration
LOG_LEVEL=INFO
```

### 3. Test Configuration

Run the test script to verify everything is working:

```bash
python test_setup.py
```

## 🔧 Model Configuration Details

### Model Name
- **Current**: `gemini/gemini-2.0-flash-exp`
- **Alternative**: `gemini/gemini-2.0-flash` (if available)

### Supported Features
- ✅ Text generation and summarization
- ✅ Multi-language translation (Arabic, Hindi, Hebrew)
- ✅ Financial analysis and formatting
- ✅ Chart placeholder generation

### Performance Characteristics
- **Speed**: ~2-3x faster than GPT-4
- **Cost**: More cost-effective for high-volume usage
- **Context**: Supports up to 1M tokens
- **Quality**: Excellent for financial content

## 🧪 Testing Gemini Integration

### Quick Test Script

Create a simple test to verify Gemini is working:

```python
import os
from dotenv import load_dotenv
from litellm import completion

# Load environment
load_dotenv()

# Test Gemini
response = completion(
    model="gemini/gemini-2.0-flash-exp",
    messages=[{"role": "user", "content": "Summarize the current market trends in one sentence."}],
    api_key=os.getenv('LITELLM_API_KEY')
)

print("Gemini Response:", response.choices[0].message.content)
```

## 🔄 Switching Between Models

If you want to switch to other models, simply change the `LITELLM_MODEL` in your `.env` file:

### OpenAI GPT-4
```env
LITELLM_MODEL=gpt-4
LITELLM_API_KEY=your_openai_api_key
```

### Anthropic Claude
```env
LITELLM_MODEL=claude-3-sonnet-20240229
LITELLM_API_KEY=your_anthropic_api_key
```

### Google Gemini Pro
```env
LITELLM_MODEL=gemini/gemini-pro
LITELLM_API_KEY=your_google_api_key
```

## 🚨 Troubleshooting

### Common Issues

1. **API Key Error**:
   - Ensure your Google API key is valid
   - Check that Gemini API is enabled in Google Cloud Console

2. **Model Not Found**:
   - Verify the model name: `gemini/gemini-2.0-flash-exp`
   - Check if you have access to the experimental models

3. **Rate Limits**:
   - Gemini 2.0 Flash has generous rate limits
   - If you hit limits, consider implementing delays between requests

4. **Translation Issues**:
   - Gemini 2.0 Flash supports RTL languages well
   - Ensure proper text encoding for Arabic/Hebrew

### Error Messages

- `"API key not found"`: Check your `.env` file
- `"Model not available"`: Verify model name and API access
- `"Rate limit exceeded"`: Implement request throttling

## 📊 Performance Monitoring

Monitor your Gemini usage:

1. **Google AI Studio Dashboard**: Track API usage and costs
2. **Application Logs**: Check `logs/` directory for detailed execution logs
3. **Response Times**: Monitor performance in the application output

## 🎯 Best Practices

1. **Batch Processing**: Group related requests to optimize performance
2. **Error Handling**: Implement retry logic for failed requests
3. **Cost Optimization**: Use appropriate model parameters for your use case
4. **Monitoring**: Track usage patterns and optimize accordingly

## 📞 Support

- **Google AI Studio**: [https://makersuite.google.com/](https://makersuite.google.com/)
- **LiteLLM Documentation**: [https://docs.litellm.ai/](https://docs.litellm.ai/)
- **Project Issues**: Check the main README.md for troubleshooting

---

**Note**: Gemini 2.0 Flash is an experimental model. Monitor for any changes in availability or pricing.
