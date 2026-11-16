from transformers import pipeline
import datetime

class RiskShield:
    def __init__(self):
        # FinBERT is the cutting edge for financial news sentiment
        self.sentiment_ai = pipeline("sentiment-analysis", model="ProsusAI/finbert")
        self.blacklist = {}

    def analyze_news(self, headlines):
        """Blocks trading if sentiment is panic-level"""
        if not headlines: return 0.5 # Neutral
        results = self.sentiment_ai(headlines)
        score = np.mean([1 if r['label'] == 'positive' else -1 if r['label'] == 'negative' else 0 for r in results])
        return score

    def update_blacklist(self, symbol, score):
        if score < -0.4: # Panic threshold
            self.blacklist[symbol] = datetime.datetime.now()
            return True
        return False
