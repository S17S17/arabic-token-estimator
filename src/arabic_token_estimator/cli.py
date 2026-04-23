#!/usr/bin/env python3
"""
Arabic Token Estimator CLI

Usage:
    ateTokens "مرحبا بالعالم"
    ateTokens "مرحبا" --model claude --cost
    ateTokens --file input.txt --budget 1000
    ateTokens --compare "النص العربي"
"""

import argparse
import sys
import math
from .estimator import ArabicTokenEstimator

ESTIMATOR = ArabicTokenEstimator()


def main():
    parser = argparse.ArgumentParser(
        prog="ateTokens",
        description="Estimate tokens for Arabic text across LLM APIs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    ateTokens "مرحبا بالعالم"
    ateTokens "مرحبا" --model claude --cost
    ateTokens --file input.txt --budget 1000
    ateTokens --compare "النص العربي"
        """,
    )

    parser.add_argument("text", nargs="?", help="Arabic text to estimate")
    parser.add_argument("--file", "-f", help="Read text from file")
    parser.add_argument("--model", "-m", default="gpt",
                        choices=["gpt", "claude", "llama", "gemini", "all"],
                        help="Model family (default: gpt)")
    parser.add_argument("--cost", "-c", action="store_true",
                        help="Show cost estimate")
    parser.add_argument("--budget", "-b", type=int,
                        help="Budget in tokens — shows truncated text")
    parser.add_argument("--compare", action="store_true",
                        help="Compare across all model families")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Show detailed breakdown")

    args = parser.parse_args()

    # Get text from file or argument
    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.text:
        text = args.text
    else:
        # Read from stdin
        text = sys.stdin.read()

    if not text.strip():
        print("Error: No text provided", file=sys.stderr)
        sys.exit(1)

    # Budget mode
    if args.budget:
        family = args.model if args.model != "all" else "gpt"
        truncated = ESTIMATOR.budget_text(text, args.budget, model=family)
        print(f"Budget: {args.budget} tokens ({family})")
        print(f"Original: {len(text)} chars | Truncated: {len(truncated)} chars")
        print(f"Original tokens: ~{ESTIMATOR.estimate(text, model=family)}")
        print(f"Truncated tokens: ~{ESTIMATOR.estimate(truncated, model=family)}")
        print()
        print("--- TRUNCATED TEXT ---")
        print(truncated)
        return

    # Compare mode
    if args.compare:
        result = ESTIMATOR.comparison(text)
        print(f"Text length: {result['text_length']} chars")
        print(f"Arabic chars: {result['arabic_chars']}")
        print()
        print("TOKENS BY MODEL FAMILY:")
        for family, count in result["families"].items():
            print(f"  {family:8s}: ~{count:,} tokens ({result['text_length'] / count:.1f} chars/token)")
        print()
        print("TOKENS + COST BY SPECIFIC MODEL:")
        print(f"  {'Model':25s} {'Tokens':>8}  {'$/1M':>7}  {'Cost':>10}")
        print(f"  {'-'*25}  {'-'*8}  {'-'*7}  {'-'*10}")
        for model, data in result["models"].items():
            cost = data["tokens"] * data["cost_per_million"] / 1_000_000
            print(f"  {model:25s}  {data['tokens']:>8,}  ${data['cost_per_million']:>6.2f}  ${cost:>9.5f}")
        print()
        print(f"Cheapest: {result['cheapest']}")
        return

    # Single model estimate
    if args.model == "all":
        families = ["gpt", "claude", "llama", "gemini"]
    else:
        families = [args.model]

    for family in families:
        tokens = ESTIMATOR.estimate(text, model=family)
        print(f"{family.upper()} ({family}): ~{tokens:,} tokens")

        if args.cost:
            cost = ESTIMATOR.estimate_cost(text, model=family)
            print(f"  Estimated cost: ${cost:.5f}")

        if args.verbose:
            arabic = ESTIMATOR._count_arabic_chars(text)
            total = len(text)
            print(f"  Arabic chars: {arabic}/{total}")
            print(f"  Rate: {total / tokens:.1f} chars/token")

        if args.cost or args.verbose:
            print()


if __name__ == "__main__":
    main()
