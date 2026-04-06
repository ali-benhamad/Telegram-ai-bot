# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-04-06

### Added
- **Core Bot Capabilities:** Asynchronous message handling using `python-telegram-bot` v21.
- **AI Integration:** OpenRouter API client connected for multi-model access (Mixtral, Llama 3.1, Gemma 2).
- **Conversation Memory:** Context-aware multi-turn conversations with auto-expiring histories.
- **Rate Limiting:** Sliding window algorithm to prevent spam and protect API quotas.
- **Containerization:** Multi-stage Docker environment with healthchecks and non-root user execution.
- **Logging:** Comprehensive asynchronous error logging setup.
- **Testing:** Initial comprehensive testing suite using `pytest`.
- **CI/CD:** GitHub Actions pipeline configured for automated testing on push.
