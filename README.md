<div align="center">

# 🤖 Telegram AI Bot

**A production-oriented, AI-powered Telegram chatbot with multi-model support, conversation memory, and rate limiting.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Test%20Me%20Here-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Aben_ia_bot)
[![CI/CD](https://img.shields.io/github/actions/workflow/status/ali-benhamad/Telegram-ai-bot/ci.yml?branch=main&label=CI&logo=github&style=for-the-badge)](https://github.com/ali-benhamad/Telegram-ai-bot/actions)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

</div>

---

## 🎯 Value Proposition & Use Cases

This project acts as a robust backend foundation for intelligent Telegram interactions. Rather than relying on simple rule-based scripts, this bot handles real-world complexities.

**What problem does it solve?**
Many AI bots fail under standard network loads, forget context instantly, or succumb to API abuse (spam). This bot solves this by implementing *bound conversation memory*, *exponential backoff retries*, and *sliding window rate limiting*.

**Sample Use Cases:**
- 📞 **Customer Support Automation:** Acting as a tier-1 support agent that remembers the user's issue throughout the conversation.
- 💬 **Community Management:** Answering FAQ in groups using advanced logic without spamming the channels.
- 🧠 **Personal Assistant:** Keeping a fast, reliable AI on hand via Telegram.

> *[Place a screenshot or demo GIF of the bot carrying a multi-turn conversation here]*

---

## ✨ Capabilities

| Feature | Description |
|---------|-------------|
| 🧠 **Multi-Model AI** | Switch between Mixtral, Llama 3.1, and Gemma 2 on the fly |
| 💬 **Conversation Memory** | Maintains context across messages with auto-expiring history |
| ⚡ **Async Architecture** | Built with `python-telegram-bot` v21 and `httpx` for high performance |
| 🛡️ **Rate Limiting** | Per-user sliding window rate limiter to prevent abuse |
| 🔄 **Auto-Retry** | Exponential backoff retry logic for API resilience |
| 🐳 **Docker Ready** | Multi-stage build, non-root user, healthchecks |
| 📝 **Structured Logging** | Rotating file logs with clean console output |

---

## 🏗️ Architecture & Decisions

The bot is designed with maintainability and fault tolerance in mind.

### Key Trade-offs & Decisions
1. **OpenRouter over Direct Providers:** Using OpenRouter abstracts the API integration layer. Instead of maintaining separate integrations for Anthropic, OpenAI, and Meta, a generic OpenAI-compatible service interacts with OpenRouter.
2. **In-Memory Bounded Context:** Conversation history is stored in memory (`dict`) with a strict TTL (Time-To-Live). This is a calculated trade-off favoring high speed and low complexity over database persistence, though a Redis store could easily replace this module.
3. **Async IO vs Threads:** We strictly utilize `asyncio` (`httpx` for requests, `python-telegram-bot` async core) to prevent the bot from blocking during slow LLM response times.

### Data Flow

```mermaid
sequenceDiagram
    participant U as 👤 User
    participant T as 📱 Telegram API
    participant H as 🔀 Handlers
    participant R as 🛡️ Rate Limiter
    participant C as 💾 Conversation Store
    participant A as 🧠 AI Service
    participant O as ☁️ OpenRouter API

    U->>T: Send message
    T->>H: Webhook / Polling
    H->>R: Check rate limit
    R-->>H: ✅ Allowed
    H->>C: Get history + Add message
    C-->>H: Conversation context
    H->>A: chat(messages, model)
    A->>O: POST /chat/completions
    O-->>A: AI response
    A-->>H: AIResponse object
    H->>C: Store AI response
    H->>T: reply_text(response)
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+ or Docker
- A Telegram Bot Token ([get one from @BotFather](https://t.me/BotFather))
- An OpenRouter API Key ([get one here](https://openrouter.ai/keys))

### Local Execution

```bash
# Clone the repository
git clone https://github.com/ali-benhamad/Telegram-ai-bot.git
cd Telegram-ai-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Run the bot
python -m bot.main
```

### Docker Execution (Recommended)

```bash
cp .env.example .env
# Edit .env with your tokens

docker compose up -d
docker compose logs -f
```

---

## 🛠️ Deployment Notes

While the `docker-compose` setup uses Telegram's long-polling method for ease of setup, a true enterprise deployment should consider the following:

- **Webhooks:** Replace `application.run_polling()` with `application.run_webhook()` behind an NGINX reverse proxy equipped with SSL.
- **Secrets Management:** In a cloud environment (e.g., AWS ECS, Azure Container Apps), `.env` files should be discarded in favor of Native Secret Managers injection.
- **Scaling:** If deploying multiple replicas, the in-memory `ConversationService` and `RateLimiter` must be refactored to use a centralized Redis cache to maintain state across workers.

---

## 🤖 Available Models

| Model | ID | Best For |
|-------|-----|----------|
| ⚡ Mixtral 8x7B | `mistralai/mixtral-8x7b-instruct` | General tasks, fast |
| 🦙 Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct:free` | Reasoning, analysis |
| 💎 Gemma 2 9B | `google/gemma-2-9b-it:free` | Concise, accurate |

Users can switch models at any time using the `/model` command with inline buttons.

---

<div align="center">

**Built by [Ali Benhamad](https://github.com/ali-benhamad)**

</div>
