import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

class SentimentEngine:
    def __init__(self):
        # Ensure VADER lexicon is downloaded
        try:
            nltk.data.find('sentiment/vader_lexicon.zip')
        except LookupError:
            nltk.download('vader_lexicon')
        
        self.sid = SentimentIntensityAnalyzer()

    def get_score(self, text):
        """
        Returns the compound sentiment score for a given text.
        Range: -1 (Most Negative) to +1 (Most Positive)
        """
        if not text:
            return 0.0
        scores = self.sid.polarity_scores(text)
        return scores['compound']
