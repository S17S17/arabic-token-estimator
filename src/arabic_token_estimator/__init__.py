"""
Arabic Token Estimator — Estimate tokens for Arabic text across LLM APIs.
"""

__version__ = "0.1.0"
__author__ = "RESISTENZA"
__license__ = "MIT"

from .estimator import ArabicTokenEstimator, estimate, estimate_cost, budget_text, comparison

__all__ = ["ArabicTokenEstimator", "estimate", "estimate_cost", "budget_text", "comparison"]
