import os
import sys
import pandas as pd
import numpy as np
import pickle
import json
import argparse
import warnings
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.base import BaseEstimator, TransformerMixin

# Allow imports from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.preprocess import clean_text, extract_features

warnings.filterwarnings("ignore")

# ─── Paths ────────────────────────────────────────────────────────────────────
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "vectorizer.pkl")
METRICS_PATH = os.path.join(MODEL_DIR, "metrics.json")

# ─── Custom Transformers ──────────────────────────────────────────────────────
# Imported from utils.preprocess for stability across modules
from utils.preprocess import TextCleaner, StylometricExtractor

def train(data_path: str):
    print(f"🚀 Training with stylometric features on: {data_path}")
    df = pd.read_csv(data_path).dropna()
    
    X = df['text']
    y = df['label']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # ── Pipeline with Feature Union ───────────────────────────────────────────
    # Combine TF-IDF of cleaned text with Stylometric features
    pipeline = Pipeline([
        ('features', FeatureUnion([
            ('tfidf', Pipeline([
                ('clean', TextCleaner()),
                ('vect', TfidfVectorizer(ngram_range=(1,2), max_features=10000, min_df=2, sublinear_tf=True))
            ])),
            ('style', StylometricExtractor())
        ])),
        ('clf', LogisticRegression(max_iter=1000, C=1.0))
    ])

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    # ── Metrics ───────────────────────────────────────────────────────────────
    acc = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)
    
    print(f"✅ Accuracy: {acc:.2%}")
    print(classification_report(y_test, y_pred))

    # Save model (the whole pipeline)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(pipeline, f)
    
    with open(METRICS_PATH, "w") as f:
        json.dump({
            "accuracy": acc,
            "train_samples": len(X_train),
            "test_samples": len(X_test)
        }, f, indent=2)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=os.path.join(os.path.dirname(MODEL_DIR), "dataset", "dataset_hc3.csv"))
    args = parser.parse_args()
    train(args.data)
