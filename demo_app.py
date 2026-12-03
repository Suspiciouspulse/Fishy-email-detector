"""Spam checker demo page.

Run from this folder:   python -m streamlit run demo_app.py
"""
from pathlib import Path

import joblib
import numpy as np
import streamlit as st

MODEL_FILE = Path(__file__).parent / "spam_model.joblib"


@st.cache_resource  # load the model once, not on every click
def load_model():
    saved = joblib.load(MODEL_FILE)
    return saved["model"], saved["threshold"]


model, threshold = load_model()
vectorizer, classifier = model[0], model[-1]

st.title("Spam checker")
st.write("Paste an email and the model estimates how likely it is to be spam.")

subject = st.text_input("Subject")
body = st.text_area("Body", height=200)

if st.button("Check", type="primary"):
    email = subject + " " + body[:5_000]  # same input format the model was trained on
    p = model.predict_proba([email])[0, 1]

    if p >= threshold:
        st.error(f"SPAM: {p:.0%} spam probability")
    else:
        st.success(f"NOT SPAM: {p:.0%} spam probability")
    st.progress(float(p))
    st.caption(f"Flagged as spam above {threshold:.0%}, set so only about 1% of real email gets flagged.")

    # Why: each word's pull = its TF-IDF value in this email x the weight the model learned for it
    x = vectorizer.transform([email])
    words = vectorizer.get_feature_names_out()[x.indices]
    pull = x.data * classifier.coef_[0][x.indices]
    order = np.argsort(pull)
    to_spam = [i for i in order[::-1] if pull[i] > 0][:8]
    to_ham = [i for i in order if pull[i] < 0][:8]

    left, right = st.columns(2)
    left.subheader("Words pointing to spam")
    left.table({"word": words[to_spam], "pull": [f"{v:+.2f}" for v in pull[to_spam]]})
    right.subheader("Words pointing to not spam")
    right.table({"word": words[to_ham], "pull": [f"{v:+.2f}" for v in pull[to_ham]]})
