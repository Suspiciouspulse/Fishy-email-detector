# Spam Checker

A machine-learning spam filter trained on about 160,000 emails, with a web demo and an Outlook integration.

**Live demo:** https://fishyemaildetector.streamlit.app/

Paste an email into the demo and it shows the spam probability, plus the words that pushed the decision toward spam or toward not spam.

## How it works

1. **Text only.** The model reads only the subject and body. Sender, date and source were left out because they predict the label without reading the email (a shortcut that wouldn't work on new mail).
2. **TF-IDF.** Each email is turned into scores for single words and word pairs. Words count more when frequent in that email and less when common everywhere. Numbers and IDs are ignored.
3. **Logistic regression.** The model learns a weight for each word (for example *viagra* and *click here* toward spam, *thanks* and *attached* toward not spam), adds them up and turns the total into a probability.
4. **Threshold.** An email counts as spam above 89%. The threshold is set so only about 1% of real email gets flagged.

## Data

162,413 labelled emails (46% spam) from 7 public collections: SpamAssassin, CEAS-08, Enron, Ling, TREC-05, TREC-06 and TREC-07. About 970 duplicates were removed before training.

## Results

| Test | PR-AUC | Spam caught | Real email flagged |
|---|---|---|---|
| Random 80/20 split (same sources as training) | 0.998 | 98.3% | 2.1% |
| Source never seen in training (threshold 0.5) | 0.960 | 90.4% | 6.6% |
| Source never seen in training (threshold 0.89) | 0.960 | 63.5% | 1.0% |

The "never seen" rows are the honest numbers. For each of the 7 sources, the model was trained on the other 6 and tested on the missing one ("leave one corpus out"). That is closer to how a filter performs on a new inbox than a random split.

## Limitations

- The training emails are mostly from 2000–2008, so the model has never seen modern topics or phishing styles.
- The source collections disagree on whether newsletters and promotions count as spam, so promotional email often lands in a grey zone (60–89%).
- It is a class project, not a replacement for a real email provider's spam filter.

## Files

| File | What it is |
|---|---|
| `demo_app.py` | Streamlit web demo |
| `spam_model.joblib` | Trained model and threshold |
| `spam_model_colab.ipynb` | Notebook that cleans the data, trains, evaluates and saves the model |
| `outlook_spam.py` | Scores your newest Outlook emails and can tag spam with a red category (Windows, classic Outlook) |
| `requirements.txt` | Packages needed by the web demo |

## Run it yourself

```
pip install -r requirements.txt
python -m streamlit run demo_app.py
```

Outlook script (Windows with classic Outlook; also needs `pip install pywin32`):

```
python outlook_spam.py          # dry run: only prints scores
python outlook_spam.py --tag    # adds a red "Spam (model)" tag to spam
```

To retrain, put `train.parquet` next to the notebook and run it top to bottom. If you retrain with a different scikit-learn version, update `requirements.txt` to match.
