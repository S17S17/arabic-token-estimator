# Arabic Token Estimator 🤖✨

**Estimate tokens for Arabic text across GPT, Claude, Llama, Gemini, and more.**

Arabic text costs MORE per token than English in most LLM APIs. This library helps you budget, plan, and optimize Arabic text for LLM applications.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Why

Most tokenizers were designed for English. Arabic script (Arabic, Persian, Urdu) has **higher token density** — meaning fewer characters per token, meaning **Arabic text costs more** to process.

| Language | Chars/Token (approx) | Cost per 1M chars |
|----------|---------------------|-------------------|
| English  | ~4                  | ~$1.00            |
| Arabic   | ~1.8                | ~$2.22            |

This library gives you accurate estimates so you can:
- Budget API costs before sending text
- Truncate text to fit token limits
- Compare costs across model families
- Make informed decisions about Arabic LLM usage

## Install

```bash
pip install arabic-token-estimator
```

Or from source:
```bash
pip install -e .
```

## Quick Start

### Python

```python
from arabic_token_estimator import estimate, estimate_cost

# Basic estimation
text = "مرحبا بالعالم — أكبر سوق عربي للذكاء الاصطناعي"
tokens = estimate(text, model="gpt")
print(f"~{tokens} tokens")

# Cost estimation
cost = estimate_cost(text, model="gpt-4o")
print(f"${cost:.5f}")

# Compare across all models
from arabic_token_estimator import ArabicTokenEstimator
est = ArabicTokenEstimator()
result = est.comparison(text)
print(f"Cheapest: {result['cheapest']}")

# Budget text to fit token limit
budgeted = est.budget_text(text, max_tokens=500, model="gpt")
```

### CLI

```bash
# Basic estimate
arabic-tokens "مرحبا بالعالم"

# Compare all model families
arabic-tokens "النص العربي" --compare

# Show cost
arabic-tokens "مرحبا" --model claude --cost

# Budget mode — truncate to fit
arabic-tokens --file input.txt --budget 1000

# Pipe input
echo "مرحبا بالعالم" | arabic-tokens
```

## Features

- **Multi-model support**: GPT, Claude, Llama, Gemini, and generic fallback
- **Cost estimation**: Built-in pricing for common APIs
- **Token budgeting**: Truncate text to fit any token limit
- **Comparison mode**: See costs across all models at once
- **Mixed text handling**: Accurately estimates when Arabic and English are mixed
- **Zero dependencies**: stdlib only, no external packages
- **CLI + API**: Use as a Python library or from terminal

## API Reference

### `estimate(text, model="gpt")`

Estimate token count for Arabic text.

```python
from arabic_token_estimator import estimate

tokens = estimate("مرحبا", model="gpt")       # GPT family (cl100k_base)
tokens = estimate("مرحبا", model="claude")   # Claude 3 (200k)
tokens = estimate("مرحبا", model="llama")     # Llama 2/3 (sentencepiece)
tokens = estimate("مرحبا", model="gemini")   # Gemini
```

### `estimate_cost(text, model="gpt-4o", price_per_million=None)`

Estimate cost in USD.

```python
from arabic_token_estimator import estimate_cost

cost = estimate_cost("مرحبا", model="gpt-4o")
cost = estimate_cost("مرحبا", model="gpt-4o", price_per_million=5.00)
```

### `budget_text(text, max_tokens, model="gpt")`

Truncate text to fit within token budget.

```python
from arabic_token_estimator import budget_text

shortened = budget_text(long_text, max_tokens=1000, model="gpt")
```

### `comparison(text)`

Get token estimates and costs across all models.

```python
from arabic_token_estimator import ArabicTokenEstimator

est = ArabicTokenEstimator()
result = est.comparison("النص العربي")
# result = {
#   "text_length": 12,
#   "arabic_chars": 12,
#   "families": {"gpt": 7, "claude": 8, ...},
#   "models": {"gpt-4o": {"tokens": 7, "cost_per_million": 5.00}, ...},
#   "cheapest": "gemini-1.5-flash"
# }
```

## How It Works

Arabic token estimation uses character-based approximation calibrated to each model's tokenizer:

| Model Family | Chars/Token | Notes |
|-------------|---------------------|-------|
| GPT (cl100k_base) | 1.8 | Arabic is morphological — more meaning per character |
| Claude 3 (200k) | 1.6 | Slightly more efficient for Arabic |
| Llama (sentencepiece) | 2.0 | BPE-based, middle ground |
| Gemini | 2.2 | Character-heavy tokenizer |

For mixed Arabic/English text, the estimator uses a weighted blend:
- Arabic portion → Arabic rate (chars_per_token)
- English/other portion → English rate (4 chars/token)

## Pricing Data

Built-in prices (USD per million tokens, as of 2024):

| Model | Input $/1M |
|-------|-----------|
| gpt-4o | $5.00 |
| gpt-4o-mini | $0.15 |
| gpt-4-turbo | $10.00 |
| gpt-3.5-turbo | $0.50 |
| claude-3-5-sonnet | $3.00 |
| claude-3-opus | $15.00 |
| claude-3-haiku | $0.25 |
| llama-3-70b | $0.65 |
| llama-3-8b | $0.20 |
| gemini-1.5-pro | $1.25 |
| gemini-1.5-flash | $0.035 |

Prices sourced from OpenAI, Anthropic, Meta, and Google public pricing pages.

## Background

This tool was built by [RESISTENZA](https://github.com/ResistenzaAI) — the Arabic AI agent ecosystem. Arabic AI tooling has near-zero competition on GitHub. This is one of many utilities we're building to fill the gap.

## License

MIT
