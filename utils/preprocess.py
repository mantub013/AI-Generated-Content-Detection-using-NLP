import re
import string
from nltk.stem import SnowballStemmer
from sklearn.base import BaseEstimator, TransformerMixin
import numpy as np

# ─── Pre-compiled Patterns for Efficiency ───────────────────────────────────
URL_PATTERN = re.compile(r"http\S+|www\S+|https\S+")
PUNCT_TABLE = str.maketrans("", "", string.punctuation)
STEMMER = SnowballStemmer("english")


# ─── Custom Transformers for Pipeline ───────────────────────────────────────
class TextCleaner(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None): return self
    def transform(self, X): 
        return [clean_text(t) for t in X]

class StylometricExtractor(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None): return self
    def transform(self, X):
        feats = []
        for text in X:
            f = extract_features(text)
            feats.append([
                f['burstiness'],
                f['caps_ratio'],
                f['informality_score'],
                f['typo_count'],
                f['lexical_diversity']
            ])
        return np.array(feats)

# Minimal English stopwords
STOPWORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "yourselves", "he", "him", "his", "himself", "she",
    "her", "hers", "herself", "it", "its", "itself", "they", "them", "their",
    "theirs", "themselves", "what", "which", "who", "whom", "this", "that",
    "these", "those", "am", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an",
    "the", "and", "but", "if", "or", "because", "as", "until", "while", "of",
    "at", "by", "for", "with", "about", "against", "between", "into", "through",
    "during", "before", "after", "above", "below", "to", "from", "up", "down",
    "in", "out", "on", "off", "over", "under", "again", "further", "then",
    "once", "here", "there", "when", "where", "why", "how", "all", "any",
    "both", "each", "few", "more", "most", "other", "some", "such", "no",
    "nor", "not", "only", "own", "same", "so", "than", "too", "very", "s",
    "t", "can", "will", "just", "don", "should", "now", "d", "ll", "m", "o",
    "re", "ve", "y", "ain", "aren", "couldn", "didn", "doesn", "hadn",
    "hasn", "haven", "isn", "ma", "mightn", "mustn", "needn", "shan",
    "shouldn", "wasn", "weren", "won", "wouldn",
}

def clean_text(text: str) -> str:
    """Basic text cleaning for NLP tasks."""
    if not text: return ""
    text = text.lower()
    text = URL_PATTERN.sub("", text)
    text = text.translate(PUNCT_TABLE)
    words = text.split()
    clean_tokens = [
        STEMMER.stem(w) for w in words 
        if w not in STOPWORDS and len(w) > 2
    ]
    return " ".join(clean_tokens)

def split_sentences(text: str) -> list:
    """Split text into sentences using regex."""
    if not text: return []
    sentences = re.split(r"(?:(?<=[.!?])\s+|\n+)", text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 5]

def extract_features(text: str) -> dict:
    """Extract stylometric features from text."""
    sentences = split_sentences(text)
    words = text.split()
    unique_words = set(w.lower() for w in words)
    sentence_word_counts = [len(s.split()) for s in sentences] if sentences else [0]
    
    if len(sentence_word_counts) > 1:
        mean_len = sum(sentence_word_counts) / len(sentence_word_counts)
        variance = sum((x - mean_len) ** 2 for x in sentence_word_counts) / len(sentence_word_counts)
        burstiness = variance ** 0.5
    else:
        burstiness = 0

    num_caps = sum(1 for c in text if c.isupper())
    caps_ratio = num_caps / len(text) if text else 0
    informal_markers = len(re.findall(r"[\u263a-\U0001f64f]|bro|lol|btw|idk|smh", text.lower()))
    typo_markers = len(re.findall(r"([a-z])\1{2,}|,\S", text))
    lexical_diversity = len(unique_words) / len(words) if words else 0

    return {
        "num_sentences": len(sentences),
        "num_words": len(words),
        "unique_words": len(unique_words),
        "avg_sentence_length": round(sum(sentence_word_counts)/len(sentences), 2) if sentences else 0,
        "lexical_diversity": round(lexical_diversity, 4),
        "burstiness": round(burstiness, 4),
        "caps_ratio": round(caps_ratio, 4),
        "informality_score": informal_markers,
        "typo_count": typo_markers
    }
