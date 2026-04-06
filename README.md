<div align="center">

# 🤖 Telegram AI Bot

**A production-ready, AI-powered Telegram chatbot with multi-model support, conversation memory, and rate limiting.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Test%20Me%20Here-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Aben_ia_bot)

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Telegram Bot API](https://img.shields.io/badge/Telegram-Bot%20API-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://core.telegram.org/bots/api)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🧠 **Multi-Model AI** | Switch between Mixtral, Llama 3.1, and Gemma 2 on the fly |
| 💬 **Conversation Memory** | Maintains context across messages with auto-expiring history |
| ⚡ **Async Architecture** | Built with `python-telegram-bot` v21 and `httpx` for high performance |
| 🛡️ **Rate Limiting** | Per-user sliding window rate limiter to prevent abuse |
| 🔄 **Auto-Retry** | Exponential backoff retry logic for API resilience |
| 📊 **User Stats** | Track message count and current model per user |
| 🐳 **Docker Ready** | Multi-stage build, non-root user, healthchecks |
| 📝 **Structured Logging** | Rotating file logs with clean console output |
| 🎛️ **Inline Keyboards** | Interactive model selection with Telegram buttons |
| 🔒 **Secure by Default** | Env-based secrets, `.gitignore` protection |

---

## 🏗️ Architecture

```
telegram-ai-bot/
├── bot/
│   ├── main.py              # Application entry point
│   ├── config.py             # Settings & model definitions
│   ├── handlers/
│   │   ├── commands.py       # /start, /help, /model, /clear, /stats
│   │   └── messages.py       # AI message processing pipeline
│   ├── services/
│   │   ├── ai_service.py     # Async OpenRouter client with retry
│   │   └── conversation.py   # Per-user conversation history
│   └── utils/
│       ├── logger.py         # Structured logging config
│       └── rate_limiter.py   # Sliding window rate limiter
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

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
    T-->>U: Display AI reply
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+ or Docker
- A Telegram Bot Token ([get one from @BotFather](https://t.me/BotFather))
- An OpenRouter API Key ([get one here](https://openrouter.ai/keys))

### Option 1: Run Locally

```bash
# Clone the repository
git clone https://github.com/ali-benhamad/Telegram-ai-bot.git
cd telegram-ai-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your tokens

# Run the bot
python -m bot.main
```

### Option 2: Run with Docker

```bash
# Configure environment
cp .env.example .env
# Edit .env with your tokens

# Build and run
docker compose up -d

# View logs
docker compose logs -f
```

---

## ⚙️ Configuration

All settings are configured via environment variables (`.env` file):

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TELEGRAM_TOKEN` | ✅ | — | Bot token from @BotFather |
| `OPENROUTER_API_KEY` | ✅ | — | API key from OpenRouter |
| `SYSTEM_PROMPT` | ❌ | *See config.py* | AI system instructions |
| `DEFAULT_MODEL` | ❌ | `mixtral-8x7b` | Default AI model |
| `MAX_TOKENS` | ❌ | `1024` | Max response length |
| `TEMPERATURE` | ❌ | `0.7` | AI creativity (0.0–2.0) |
| `MAX_HISTORY` | ❌ | `20` | Messages to remember |
| `HISTORY_TTL_MINUTES` | ❌ | `60` | History expiration time |
| `RATE_LIMIT_MESSAGES` | ❌ | `20` | Max messages per window |
| `RATE_LIMIT_WINDOW` | ❌ | `60` | Rate limit window (seconds) |
| `LOG_LEVEL` | ❌ | `INFO` | Logging verbosity |

---

## 🤖 Available Models

| Model | ID | Best For |
|-------|-----|----------|
| ⚡ Mixtral 8x7B | `mistralai/mixtral-8x7b-instruct` | General tasks, fast |
| 🦙 Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct:free` | Reasoning, analysis |
| 💎 Gemma 2 9B | `google/gemma-2-9b-it:free` | Concise, accurate |

Users can switch models at any time using the `/model` command with inline buttons.

---

## 📖 Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message with quick-action buttons |
| `/help` | Show all available commands |
| `/model` | Switch AI model (inline keyboard) |
| `/clear` | Clear conversation history |
| `/stats` | View your usage statistics |

---

## 🔧 Technical Highlights

- **Async/Await**: Fully asynchronous with `python-telegram-bot` v21 and `httpx`
- **Dependency Injection**: Services injected via `bot_data` — no global state
- **Retry with Backoff**: 3 retries with exponential backoff (1s → 2s → 4s)
- **Smart Message Splitting**: Long AI responses split at paragraph/sentence boundaries
- **Markdown Fallback**: Attempts Markdown formatting, gracefully falls back to plain text
- **Sliding Window Rate Limiter**: Memory-efficient per-user rate limiting
- **Conversation TTL**: Auto-clears stale conversations to save memory

---

## 🐳 Docker Details

The Dockerfile uses a **multi-stage build** for a minimal final image:

```
Builder Stage  →  Installs dependencies
Runtime Stage  →  Copies only what's needed
                  Runs as non-root user
                  Includes healthcheck
```

---

<div align="center">

**Built with ❤️ using Python, Telegram Bot API, and OpenRouter**

</div>
