import pandas as pd
import re
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

df = pd.read_csv(DATA_RAW_DIR / "ng4_all_dlc_reviews_crossmatched_with_base.csv")

# Clean the data yay

STOPWORDS = set("""
the a an and or but if then this that it its to of in on for with as at by from
is was were be been are have has had i you he she they we them his her our their
very really just not do does did about into than too so because can could would
should there here what when where why how who
""".split())

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    words = text.split()
    words = [w for w in words if w not in STOPWORDS and len(w) > 2]
    return words

def extract_words(series):
    words = []
    for review in series.dropna():
        words.extend(clean_text(review))
    return Counter(words).most_common(30)

def extract_bigrams(series):
    bigrams = []
    for review in series.dropna():
        words = clean_text(review)
        for i in range(len(words)-1):
            bigrams.append(words[i] + " " + words[i+1])
    return Counter(bigrams).most_common(20)


# negative revs

neg_dlc = df[df["dlc_recommended"] == False]

print("\n=== Most Common Words in NEGATIVE dlc Reviews ===")
for word, count in extract_words(neg_dlc["dlc_review_text"]):
    print(word, count)

print("\n=== Common Complaint Phrases (NEGATIVE dlc) ===")
for phrase, count in extract_bigrams(neg_dlc["dlc_review_text"]):
    print(phrase, count)


# pos dlc revs

pos_dlc = df[df["dlc_recommended"] == True]

print("\n=== Most Common Words in POSITIVE dlc Reviews ===")
for word, count in extract_words(pos_dlc["dlc_review_text"]):
    print(word, count)

print("\n=== Common Praise Phrases (POSITIVE dlc) ===")
for phrase, count in extract_bigrams(pos_dlc["dlc_review_text"]):
    print(phrase, count)


# pos base revs

pos_base = df[df["base_recommended"] == True]

print("\n=== Most Common Words in POSITIVE BASE GAME Reviews ===")
for word, count in extract_words(pos_base["base_review_text"]):
    print(word, count)

print("\n=== Common Praise Phrases (POSITIVE BASE GAME) ===")
for phrase, count in extract_bigrams(pos_base["base_review_text"]):
    print(phrase, count)