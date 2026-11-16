from transformers import pipeline

class RiskShield:
    def __init__(self):
        # AI Logic for News Sentiment
        self.nlp = pipeline("sentiment-analysis", model="ProsusAI/finbert")

    def scan_headlines(self, text_list):
        if not text_list: return True
        results = self.nlp(text_list)
        # Block if sentiment is strongly negative
        score = sum([1 if r['label'] == 'positive' else -1 if r['label'] == 'negative' else 0 for r in results])
        return score >= 0
