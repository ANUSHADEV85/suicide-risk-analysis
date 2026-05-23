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

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import BernoulliNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

warnings.filterwarnings("ignore")
nltk.download('punkt')

# 1. DATA LOADING & PREPROCESSING
df = pd.read_csv(r'C:\Users\HP\PycharmProjects\suicide\myapp\Combined Data.csv')
df.dropna(inplace=True)

df.rename(columns={'statement': 'original_statement'}, inplace=True)
df['statement'] = df['original_statement'].str.lower()


def remove_patterns(text):
    text = re.sub(r'http[s]?://\S+', '', text)
    text = re.sub(r'\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    return text.strip()


df['statement'] = df['statement'].apply(remove_patterns)
stemmer = PorterStemmer()


def preprocess_text(text):
    tokens = word_tokenize(text)
    return ' '.join(stemmer.stem(str(token)) for token in tokens)


df['tokens_stemmed'] = df['statement'].apply(preprocess_text)
df['num_of_characters'] = df['statement'].str.len()
df['num_of_sentences'] = df['statement'].apply(lambda x: len(nltk.sent_tokenize(x)))

# 2. FEATURE EXTRACTION
X = df[['tokens_stemmed', 'num_of_characters', 'num_of_sentences']]
y = df['status']

lbl_enc = LabelEncoder()
y = lbl_enc.fit_transform(y)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=101)

vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=50000)
X_train_tfidf = vectorizer.fit_transform(X_train['tokens_stemmed'])
X_test_tfidf = vectorizer.transform(X_test['tokens_stemmed'])

X_train_combined = hstack([X_train_tfidf, X_train[['num_of_characters', 'num_of_sentences']].values])
X_test_combined = hstack([X_test_tfidf, X_test[['num_of_characters', 'num_of_sentences']].values])

# 3. BALANCING & TRAINING
ros = RandomOverSampler(random_state=101)
X_train_resampled, y_train_resampled = ros.fit_resample(X_train_combined, y_train)

classifiers = {
    'Bernoulli_NB': BernoulliNB(alpha=0.1, binarize=0.0),
    'Decision_Tree': DecisionTreeClassifier(max_depth=9, min_samples_split=5, random_state=101),
    'Logistic_Regression': LogisticRegression(solver='liblinear', penalty='l1', C=10, random_state=101),
}

for name, clf in classifiers.items():
    clf.fit(X_train_resampled, y_train_resampled)
    # Save each model immediately after training
    joblib.dump(clf, f'{name}_model.pkl')

# Save Preprocessing Tools
joblib.dump(vectorizer, 'tfidf_vectorizer.pkl')
joblib.dump(lbl_enc, 'label_encoder.pkl')
print("\n--- All models and transformers saved successfully ---")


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
sample_text = "It's only at this hour that I want Nasi Padang. Just walking and eating enough eh... how come"
prediction = predict_statement(sample_text)
print(f"\nSample Text: {sample_text}")
print(f"Predicted Status: {prediction}")