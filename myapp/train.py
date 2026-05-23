# import pandas as pd
# import numpy as np
# import matplotlib.pyplot as plt
# import seaborn as sns
# # %matplotlib inline
#
# import re
# import random
# from imblearn.over_sampling import RandomOverSampler
# from scipy.sparse import hstack  # To combine sparse matrices
# from wordcloud import WordCloud
#
# import nltk
# from nltk.tokenize import word_tokenize
# from nltk.stem import PorterStemmer
#
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.model_selection import train_test_split, GridSearchCV
# from sklearn.preprocessing import LabelEncoder
# from sklearn.linear_model import LogisticRegression
# from sklearn.naive_bayes import BernoulliNB
# from sklearn.tree import DecisionTreeClassifier
# from xgboost import XGBClassifier
# from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
#
# import warnings
# warnings.filterwarnings("ignore")
#
# df = pd.read_csv(r'C:\Users\HP\PycharmProjects\suicide\myapp\Combined Data.csv')
# df.head()
# df.describe()
# df.info()
# df.isna().sum()
# df.dropna(inplace = True)
# df.isna().sum()
# df.status.value_counts()
# status_counts = df['status'].value_counts()
#
# # Define colors for each category (7 colors)
# colors = ['#419D78', '#E0A458', '#2D3047', '#FFDBB5', '#C04ABC', '#B3CDE0', '#D0D0D0']
#
# # Create the pie chart
# plt.figure(figsize=(7, 7))
# plt.pie(status_counts, labels=status_counts.index, autopct='%1.1f%%',
#         startangle=140, colors=colors, shadow=True)
#
# plt.title('Distribution of Mental Health Conditions')
# plt.axis('equal')  # Equal aspect ratio ensures that the pie is drawn as a circle.
#
# # Display the chart
# plt.tight_layout()
# plt.show()
# random_statements = df.groupby('status')['statement'].apply(lambda x: x.sample(n=1).iloc[0])
#
# # Print the results
# for status, statement in random_statements.items():
#     print(f"Status: {status}")
#     print(f"Statement: {statement}\n")
#
# df['num_of_characters'] = df['statement'].str.len()
# df['num_of_sentences'] = df['statement'].apply(lambda x: len(nltk.sent_tokenize(x)))
#
# # Generate descriptive statistics
# description = df[['num_of_characters', 'num_of_sentences']].describe()
#
# # Display the descriptive statistics
# print(description)
#
# df[df['num_of_characters'] > 10000]
# df.rename(columns={'statement': 'original_statement'}, inplace=True)
#
# df['statement']=df['original_statement'].str.lower()
# df.head()
#
# def remove_patterns(text):
#     # Remove URLs
#     text = re.sub(r'http[s]?://\S+', '', text)
#     # Remove markdown-style links
#     text = re.sub(r'\[.*?\]\(.*?\)', '', text)
#     # Remove handles (that start with '@')
#     text = re.sub(r'@\w+', '', text)
#     # Remove punctuation and other special characters
#     text = re.sub(r'[^\w\s]', '', text)
#     return text.strip()
#
# # Apply the function to the 'statement' column
# df['statement'] = df['statement'].apply(remove_patterns)
# df.head()
#
# df['tokens'] = df['statement'].apply(word_tokenize)
# df.head()
#
# stemmer = PorterStemmer()
#
# # Function to stem tokens and convert them to strings
# def stem_tokens(tokens):
#     return ' '.join(stemmer.stem(str(token)) for token in tokens)
#
# # Apply the function to the 'tokens' column
# df['tokens_stemmed'] = df['tokens'].apply(stem_tokens)
#
# df.head()
#
# statuses = df['status'].unique()
#
#
# # Define a color function
# def color_func(word, font_size, position, orientation, random_state=101, **kwargs):
#     return random.choice(colors)
#
#
# # Generate and plot the WordCloud for each category
# for status in statuses:
#     # Filter the tokens data for the current status
#     tokens_data = ' '.join(df[df['status'] == status]['tokens'].dropna().apply(lambda x: ' '.join(x)).tolist())
#
#     # Generate the WordCloud
#     wordcloud = WordCloud(width=800, height=400, background_color='white', color_func=color_func).generate(tokens_data)
#
#     # Plot the WordCloud
#     plt.figure(figsize=(10, 5))
#     plt.imshow(wordcloud, interpolation='bilinear')
#     plt.axis('off')  # Turn off axis
#     plt.title(f'WordCloud for Status: {status}')
#     plt.show()
#
# X = df[['tokens_stemmed', 'num_of_characters', 'num_of_sentences']]
# y = df['status']
# lbl_enc = LabelEncoder()
# y = lbl_enc.fit_transform(y.values)
# X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=101)
#
# vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=50000)
# X_train_tfidf = vectorizer.fit_transform(X_train['tokens_stemmed'])
# X_test_tfidf = vectorizer.transform(X_test['tokens_stemmed'])
#
# # 2. Extract numerical features
# X_train_num = X_train[['num_of_characters', 'num_of_sentences']].values
# X_test_num = X_test[['num_of_characters', 'num_of_sentences']].values
#
# # 3. Combine TF-IDF features with numerical features
# X_train_combined = hstack([X_train_tfidf, X_train_num])
# X_test_combined = hstack([X_test_tfidf, X_test_num])
#
# print('Number of feature words: ', len(vectorizer.get_feature_names_out()))
#
# X_train_combined.shape
# ros = RandomOverSampler(random_state=101)
# X_train_resampled, y_train_resampled = ros.fit_resample(X_train_combined, y_train)
# X_train_resampled.shape
# classifiers = {
#     'Bernoulli Naive Bayes': BernoulliNB(alpha=0.1, binarize=0.0),
#     'Decision Tree': DecisionTreeClassifier(max_depth=9, min_samples_split=5, random_state=101),
#     'Logistic Regression': LogisticRegression(solver='liblinear', penalty='l1', C=10, random_state=101),
#     'XGB': XGBClassifier(learning_rate=0.2, max_depth=7, n_estimators=500, random_state=101, tree_method='gpu_hist')
# }
#
# accuracy_scores = []
#
# # Iterate over each classifier and its name in the classifiers dictionary
# for name, clf in classifiers.items():
#     clf.fit(X_train_resampled, y_train_resampled)
#     y_pred = clf.predict(X_test_combined)
#     accuracy = accuracy_score(y_test, y_pred)
#
#     print("\n")
#     print("For", name)
#     print("Accuracy:", accuracy)
#
#     # Compute the confusion matrix for the predictions
#     # 'lbl_enc.classes_' provides the class labels for the confusion matrix and classification report
#     labels = lbl_enc.classes_
#     conf_matrix = confusion_matrix(y_test, y_pred)
#     print(classification_report(y_test, y_pred, target_names=labels))
#
#     # Plot the confusion matrix using a heatmap
#     # Annotate each cell with the numeric value of the confusion matrix
#     sns.heatmap(conf_matrix, annot=True, fmt='d', cmap='Greens', xticklabels=labels, yticklabels=labels)
#     plt.xlabel('Predicted')  # Label for x-axis
#     plt.ylabel('Actual')  # Label for y-axis
#     plt.title(f'Confusion Matrix for {name}')  # Title for the heatmap
#     plt.show()  # Display the heatmap
#
#     # Append the accuracy score to the list
#     accuracy_scores.append(accuracy)
#
#
# accuracies_df = pd.DataFrame({'Classifier': classifiers.keys(), 'Accuracy': accuracy_scores}).sort_values('Accuracy', ascending=False)
#
# plt.figure(figsize=(12, 8))
# palette = dict(zip(accuracies_df['Classifier'], colors[:4]))
#
# # Create a bar plot to visualize the accuracy of each classifier
# sns.barplot(x='Classifier', y='Accuracy', data=accuracies_df, palette=palette)
#
# plt.title("Classifier Accuracy Comparison")
# plt.ylim(0, 1)
#
# plt.tight_layout()
# plt.show()


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re
import random
import nltk
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
from imblearn.over_sampling import RandomOverSampler
from scipy.sparse import hstack
from wordcloud import WordCloud

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import BernoulliNB
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

import warnings

warnings.filterwarnings("ignore")

# 1. LOAD DATA (Using raw string to fix Unicode error)
df = pd.read_csv(r'C:\Users\HP\PycharmProjects\suicide\myapp\Combined Data.csv')
df.dropna(inplace=True)

# 2. PREPROCESSING
df.rename(columns={'statement': 'original_statement'}, inplace=True)
df['statement'] = df['original_statement'].str.lower()


def remove_patterns(text):
    text = re.sub(r'http[s]?://\S+', '', text)
    text = re.sub(r'\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    return text.strip()


df['statement'] = df['statement'].apply(remove_patterns)
df['tokens'] = df['statement'].apply(word_tokenize)

stemmer = PorterStemmer()
df['tokens_stemmed'] = df['tokens'].apply(lambda x: ' '.join(stemmer.stem(str(token)) for token in x))

df['num_of_characters'] = df['statement'].str.len()
df['num_of_sentences'] = df['statement'].apply(lambda x: len(nltk.sent_tokenize(x)))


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


ros = RandomOverSampler(random_state=101)
X_train_resampled, y_train_resampled = ros.fit_resample(X_train_combined, y_train)


classifiers = {
    'Bernoulli Naive Bayes': BernoulliNB(alpha=0.1, binarize=0.0),
    'Decision Tree': DecisionTreeClassifier(max_depth=9, min_samples_split=5, random_state=101),
    'Logistic Regression': LogisticRegression(solver='liblinear', penalty='l1', C=10, random_state=101),

}


accuracy_scores = []
labels = lbl_enc.classes_
colors = ['#419D78', '#E0A458', '#2D3047']

for name, clf in classifiers.items():
    print(f"\nTraining {name}...")
    clf.fit(X_train_resampled, y_train_resampled)
    y_pred = clf.predict(X_test_combined)

    acc = accuracy_score(y_test, y_pred)
    accuracy_scores.append(acc)

    print(f"Accuracy for {name}: {acc:.4f}")
    print(classification_report(y_test, y_pred, target_names=labels))


    plt.figure(figsize=(8, 6))
    conf_matrix = confusion_matrix(y_test, y_pred)
    sns.heatmap(conf_matrix, annot=True, fmt='d', cmap='Greens', xticklabels=labels, yticklabels=labels)
    plt.title(f'Confusion Matrix for {name}')
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.show()


accuracies_df = pd.DataFrame({
    'Classifier': list(classifiers.keys()),
    'Accuracy': accuracy_scores
}).sort_values('Accuracy', ascending=False)

plt.figure(figsize=(12, 8))
sns.barplot(x='Classifier', y='Accuracy', data=accuracies_df, palette='viridis')
plt.title("Classifier Accuracy Comparison")
plt.ylim(0, 1)
plt.tight_layout()
plt.show()