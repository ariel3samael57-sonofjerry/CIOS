from transformers import pipeline
import pandas as pd

class SentimentGuard:
    def __init__(self):
        # FinBERT is the gold standard for financial news
        self.nlp = pipeline("sentiment-analysis", model="ProsusAI/finbert")

    def is_safe(self, news_headlines):
        if not news_headlines: return True
        results = self.nlp(news_headlines)
        sentiment_score = sum([1 if r['label'] == 'positive' else -1 if r['label'] == 'negative' else 0 for r in results])
        return sentiment_score >= 0 # Blocks trading if news is "Crisis" level

class RiskManager:
    def check_kill_switch(self, total_drawdown):
        if total_drawdown < -0.05: # 5% Global Loss limit
            return True
        return False
