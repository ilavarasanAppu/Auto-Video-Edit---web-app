"""
Antigravity Sentiment Model — Text and visual sentiment analysis with mock mode.
"""

import random
from typing import Dict, Optional
from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.sentiment")


class SentimentAnalyzer:
    """Sentiment analysis using VADER (lightweight) or DistilBERT with mock mode."""

    def __init__(self):
        config = get_config()
        self.mock_mode = config.is_mock_mode
        self.analyzer = None

        if not self.mock_mode:
            self._load_model()
        else:
            logger.info("🔧 Sentiment running in MOCK mode")

    def _load_model(self):
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            self.analyzer = SentimentIntensityAnalyzer()
            logger.info("✓ VADER sentiment analyzer loaded")
        except ImportError:
            logger.warning("⚠ vaderSentiment not installed, falling back to mock")
            self.mock_mode = True

    @timed
    def analyze(self, text: str) -> Dict:
        """
        Analyze sentiment of text.

        Returns:
            Dict with label (positive/negative/neutral), score, and detailed scores
        """
        if self.mock_mode:
            return self._mock_sentiment(text)

        try:
            scores = self.analyzer.polarity_scores(text)
            compound = scores["compound"]

            if compound >= 0.05:
                label = "positive"
            elif compound <= -0.05:
                label = "negative"
            else:
                label = "neutral"

            return {
                "label": label,
                "score": compound,
                "positive": scores["pos"],
                "negative": scores["neg"],
                "neutral": scores["neu"],
            }
        except Exception as e:
            logger.error(f"✗ Sentiment error: {e}")
            return self._mock_sentiment(text)

    def analyze_batch(self, texts: list) -> list:
        """Analyze sentiment for multiple texts."""
        return [self.analyze(t) for t in texts]

    def process(self, text: str, **kwargs) -> Dict:
        """Alias for orchestrator compatibility."""
        return self.analyze(text)

    def _mock_sentiment(self, text: str) -> Dict:
        positive_words = {"great", "amazing", "love", "excellent", "awesome", "fantastic", "wonderful", "exciting"}
        negative_words = {"bad", "terrible", "hate", "awful", "horrible", "boring", "poor", "worst"}

        words = set(text.lower().split())
        pos = len(words & positive_words)
        neg = len(words & negative_words)

        if pos > neg:
            label = "positive"
            score = round(random.uniform(0.3, 0.9), 2)
        elif neg > pos:
            label = "negative"
            score = round(random.uniform(-0.9, -0.3), 2)
        else:
            label = random.choice(["positive", "neutral", "neutral"])
            score = round(random.uniform(-0.2, 0.4), 2)

        return {
            "label": label,
            "score": score,
            "positive": round(random.uniform(0.1, 0.5), 2),
            "negative": round(random.uniform(0.0, 0.2), 2),
            "neutral": round(random.uniform(0.3, 0.6), 2),
        }
