from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text):
    """
    Returns a brief analysis dictionary with label 'positive', 'negative' or 'neutral'.
    """
    if not text:
        return {'score': 0, 'label': 'neutral'}
        
    scores = analyzer.polarity_scores(text)
    compound = scores['compound']
    
    # We lower the negative threshold slightly to catch more subtle negativity
    if compound >= 0.05:
        label = 'positive'
    elif compound <= -0.05:
        label = 'negative'
    else:
        label = 'neutral'
        
    return {
        'score': compound,
        'label': label,
        'details': scores
    }
