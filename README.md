# AP2 + Stripe Integration Project

This project demonstrates the power of **AP2 (Agent Payments Protocol)** through a simple, interactive demo that showcases:

- **🤖 Agent-to-Agent Communication** - Shopping Agent ↔ Merchant Agent
- **💳 Real Payment Processing** - Stripe integration for actual transactions
- **🧠 AI-Powered Shopping** - ChatGPT-4o-mini for natural language understanding
- **⚡ Modern Python Stack** - FastAPI + pyproject.toml for clean, maintainable code
- **📱 Interactive Demo** - Web interface for hands-on experience

**Perfect for DevRel blogs** - Simple enough to understand, impressive enough to showcase AP2's potential!

## Quick Start

```bash
# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync
uv sync --extra dev  # For code formatting tools
uv sync --extra nlp  # For natural language processing

# Set up environment variables
cp env.example .env
# Edit .env with your API keys

# Run the demo
uv run uvicorn src.merchant_agent.main:app --reload --host 0.0.0.0 --port 8000
```

## Project Structure

```
stripe-ap2/
├── pyproject.toml
├── README.md
├── env.example
├── .gitignore
├── src/
│   └── merchant_agent/
│       ├── __init__.py
│       ├── main.py
│       ├── models.py
│       ├── services.py
│       ├── routers.py
│       └── data.py
└── scripts/
    └── shopping_agent.py
```

## Demo Scenario

**What if you could just tell an AI what you want to buy, and it handles everything?**

This demo shows exactly that! Here's what happens:

1. **You say**: "I need a comfortable red shirt for work"
2. **Shopping Agent** (AI) understands your request using ChatGPT-4o-mini
3. **Merchant Agent** (Store AI) searches products using AP2 protocol
4. **Stripe** processes the payment securely
5. **You get** a checkout link to complete your purchase

**The magic**: Two AI agents talking to each other using a standardized protocol (AP2) to make real purchases happen!
