from transformers import pipeline

class ShieldV4:
    def __init__(self):
        self.nlp = pipeline("sentiment-analysis", model="ProsusAI/finbert")
        self.emergency_stop = False

    def validate_news(self, news_text):
        """Scans for 'Black Swan' events instantly"""
        if not news_text: return True
        sentiment = self.nlp(news_text)[0]
        # If news is negative with high confidence, trigger safety
        if sentiment['label'] == 'negative' and sentiment['score'] > 0.95:
            self.emergency_stop = True
            return False
        return True
