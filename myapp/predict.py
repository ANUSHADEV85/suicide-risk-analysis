import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re
import nltk
import joblib
import warnings
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
from imblearn.over_sampling import RandomOverSampler
from scipy.sparse import hstack


def remove_patterns(text):
    text = re.sub(r'http[s]?://\S+', '', text)
    text = re.sub(r'\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    return text.strip()


def preprocess_text(text):
    tokens = word_tokenize(text)
    return ' '.join(stemmer.stem(str(token)) for token in tokens)
stemmer = PorterStemmer()
# 4. LOAD AND PREDICT FUNCTION
def predict_statement(text, model_type='Logistic_Regression'):
    """
    Loads saved assets and predicts the status of a given text string.
    model_type options: 'Bernoulli_NB', 'Decision_Tree', 'Logistic_Regression'
    """
    # Load assets
    model = joblib.load(f'{model_type}_model.pkl')
    tfidf = joblib.load('tfidf_vectorizer.pkl')
    le = joblib.load('label_encoder.pkl')

    # Preprocess
    clean_text = remove_patterns(text.lower())
    stemmed = preprocess_text(clean_text)

    # Manual Feature Engineering
    char_count = len(clean_text)
    sent_count = len(nltk.sent_tokenize(text))

    # Transform
    text_vector = tfidf.transform([stemmed])
    final_features = hstack([text_vector, np.array([[char_count, sent_count]])])

    # Predict
    prediction = model.predict(final_features)
    result_label = le.inverse_transform(prediction)

    return result_label[0]


# --- TEST THE PREDICTION ---
sample_text = "why today's heart doesn't feel good..jealous?.anxious?.disappointed?.feeling failed?"
prediction = predict_statement(sample_text)
print(f"\nSample Text: {sample_text}")
print(f"Predicted Status: {prediction}")