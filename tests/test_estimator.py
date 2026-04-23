"""
Tests for ArabicTokenEstimator
"""

import math
import pytest
from arabic_token_estimator import ArabicTokenEstimator, estimate, estimate_cost


class TestBasicEstimation:
    """Test basic token estimation."""

    def test_pure_arabic_gpt(self):
        est = ArabicTokenEstimator()
        text = "مرحبا بالعالم"
        tokens = est.estimate(text, model="gpt")
        # 14 Arabic chars / 1.8 = 7.78 → ceil = 8
        assert tokens == 8

    def test_pure_arabic_claude(self):
        est = ArabicTokenEstimator()
        text = "مرحبا"
        tokens = est.estimate(text, model="claude")
        # 5 Arabic chars / 1.6 = 3.125 → ceil = 4
        assert tokens == 4

    def test_empty_text(self):
        est = ArabicTokenEstimator()
        assert est.estimate("", model="gpt") == 0
        assert est.estimate("   ", model="gpt") == 0

    def test_english_text(self):
        est = ArabicTokenEstimator()
        text = "hello world"
        tokens = est.estimate(text, model="gpt")
        # 11 chars / 4 = 2.75 → ceil = 3
        assert tokens == 3

    def test_mixed_text(self):
        est = ArabicTokenEstimator()
        text = "Hello مرحبا World"
        # 11 non-Arabic + 5 Arabic = 16 total
        # Arabic: 5/1.8 = 2.78 → ceil = 3
        # English: 11/4 = 2.75 → ceil = 3
        # Total: 6
        tokens = est.estimate(text, model="gpt")
        assert tokens >= 5  # approximate


class TestCostEstimation:
    """Test cost estimation."""

    def test_gpt4o_cost(self):
        est = ArabicTokenEstimator()
        text = "مرحبا"  # 5 Arabic chars
        tokens = est.estimate(text, model="gpt")
        cost = est.estimate_cost(text, model="gpt-4o")
        expected = (tokens / 1_000_000) * 5.00
        assert abs(cost - expected) < 0.0001

    def test_custom_price(self):
        est = ArabicTokenEstimator()
        text = "test"  # 4 chars → 1 token
        cost = est.estimate_cost(text, price_per_million=10.0)
        # 1 token / 1M * $10 = $0.00001
        assert abs(cost - 0.00001) < 0.000001


class TestBudgetText:
    """Test token budgeting."""

    def test_budget_returns_full_if_under(self):
        est = ArabicTokenEstimator()
        text = "مر"
        budgeted = est.budget_text(text, max_tokens=10, model="gpt")
        assert budgeted == text


class TestComparison:
    """Test multi-model comparison."""

    def test_comparison_keys(self):
        est = ArabicTokenEstimator()
        text = "مرحبا"
        result = est.comparison(text)
        assert "text_length" in result
        assert "arabic_chars" in result
        assert "families" in result
        assert "models" in result
        assert "cheapest" in result

    def test_cheapest_is_in_models(self):
        est = ArabicTokenEstimator()
        text = "مرحبا"
        result = est.comparison(text)
        assert result["cheapest"] in result["models"]


class TestArabicCharDetection:
    """Test Arabic character detection."""

    def test_standard_arabic(self):
        est = ArabicTokenEstimator()
        assert est._count_arabic_chars("مرحبا") == 5

    def test_english_only(self):
        est = ArabicTokenEstimator()
        assert est._count_arabic_chars("hello") == 0
        assert est._count_arabic_chars("12345") == 0


class TestModuleFunctions:
    """Test module-level convenience functions."""

    def test_estimate_function(self):
        # 5 Arabic chars / 1.8 = 2.78 → ceil = 3
        assert estimate("مرحبا", model="gpt") == 3
        # 14 Arabic chars / 1.8 = 7.78 → ceil = 8
        assert estimate("مرحبا بالعالم", model="gpt") == 8

    def test_estimate_cost_function(self):
        cost = estimate_cost("test", model="gpt-4o")
        assert isinstance(cost, float)
        assert cost >= 0


class TestVersion:
    """Test version info."""

    def test_version_exists(self):
        from arabic_token_estimator import __version__
        assert __version__ == "0.1.0"
