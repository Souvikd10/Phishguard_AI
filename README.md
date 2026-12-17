# PhishGuard AI — Intelligent Phishing & Suspicious Message Detection System

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-TF--IDF%20%2B%20ML-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dark%20Glassmorphism-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-32D6A0.svg)](LICENSE)

> **Academic Project Context:** Developed as part of a **Google AI/ML Virtual Internship** submission by a Computer Science and Engineering student. This is an independent academic application and is not officially developed, endorsed, or certified by Google.

---

## 1. Project Overview

**PhishGuard AI** is an end-to-end Natural Language Processing (NLP) and supervised Machine Learning web application that classifies pasted email, SMS, or text messages into:

1. **PHISHING / SUSPICIOUS**
2. **LEGITIMATE**

Built with a **Dark Glassmorphism + Neon Cybersecurity** Streamlit interface, PhishGuard AI pairs a real scikit-learn TF-IDF classification pipeline with transparent probability reporting, rule-based textual indicator highlighting, and interactive model evaluation analytics.

---

## 2. Problem Statement

Phishing and social-engineering messages exploit urgency, credential requests, fake security alerts, and prize lures to deceive users into disclosing sensitive information. Traditional static blocklists struggle with subtle phrasing variations. PhishGuard AI addresses this by combining statistical n-gram text classification (TF-IDF + supervised ML) with interpretable pattern indicators to help users inspect suspicious communications before acting on them.

---

## 3. Features

- **Message Intelligence Scanner:** Paste any email or SMS message (5–15,000 characters) to get a real-time ML classification, exact class probabilities, and safety guidance.
- **Synthetic Sample Presets:** Five one-click demonstration messages (bank alert, prize scam, account verification request, personal message, business email) clearly labeled as synthetic examples.
- **Dual-Layer Explainability:**
  - *Model Feature Signals:* Top positive TF-IDF n-grams from the trained classifier.
  - *Rule-Based Textual Indicators:* Safe HTML-escaped phrase highlighting for urgency, OTP/password harvesting, suspension warnings, payment demands, prize lures, and suspicious links—strictly separated from ML probabilities.
- **Model Analytics Dashboard:** Interactive Plotly visualizations generated directly from real evaluation outputs (`models/model_metadata.json`), including confusion matrix heatmap, Logistic Regression vs. Multinomial Naive Bayes comparison, dataset class distribution, and 5-fold cross-validation TF-IDF experiments.
- **Privacy-First Session History:** Recent activity logs only timestamp, classification, confidence, and character length in `st.session_state` without storing user message content.
- **Security Hardening:** Input length limits, empty/invalid input checks, safe HTML escaping (`html.escape`) preventing XSS, and graceful fallback when model artifacts are absent.

---

## 4. Technology Stack

- **Language:** Python 3.10+ (verified on Python 3.13.5)
- **Machine Learning:** Scikit-learn (`TfidfVectorizer`, `LogisticRegression`, `MultinomialNB`, `Pipeline`)
- **Data Processing:** Pandas, NumPy
- **Visualization:** Plotly, Matplotlib, Seaborn
- **Frontend:** Streamlit with custom Dark Glassmorphism HTML/CSS (`assets/logo.svg`, `.streamlit/config.toml`)
- **Model Persistence:** Joblib
- **Testing:** Pytest

---

## 5. Project Architecture

```text
PhishGuard-AI/
│
├── app.py                     # Streamlit multi-page UI and navigation controller
├── config.py                  # Paths, constants, validation bounds, rules, and sample messages
├── preprocess.py              # Text normalization, input validation, and dataset cleaning
├── train_model.py             # Dataset download helper, TF-IDF CV experiments, training & export
├── evaluate.py                # Metrics computation, model selection, and JSON metadata persistence
├── predictor.py               # Saved pipeline loading, inference, token weights & safe highlighting
│
├── components/
│   ├── __init__.py
│   └── ui_components.py       # Glassmorphism CSS, SVG icons, stat cards, and result banners
│
├── data/
│   ├── README.md              # Dataset attribution, license, cleaning audit, download guide
│   └── .gitkeep
│
├── models/
│   ├── phishguard_pipeline.joblib
│   ├── model_metadata.json
│   └── .gitkeep
│
├── assets/
│   └── logo.svg
│
├── tests/
│   ├── __init__.py
│   ├── test_preprocessing.py  # Preprocessing, input validation, and cleaning tests
│   └── test_prediction.py     # Inference, probability bounds, missing model, and XSS tests
│
├── .streamlit/
│   └── config.toml            # Dark theme configuration
├── pytest.ini
├── requirements.txt
├── LICENSE
├── .gitignore
└── README.md
```

---

## 6. Machine Learning Methodology

```text
Dataset Collection → Preprocessing & Deduplication → Stratified 80/20 Split
→ 5-Fold Stratified CV (TF-IDF Experiments) → Final Fit on Train Split
→ Held-Out Test Evaluation → Joblib Pipeline Persistence → Real-Time Inference
```

1. **Preprocessing (`preprocess.py`):** Drops missing/empty rows and literal `"empty"` placeholders, caps extreme outlier payloads (>50,000 raw chars), unescapes HTML, strips HTML tags and control characters, normalizes casing/whitespace, and deduplicates normalized text before splitting to prevent train/test data leakage.
2. **Feature Extraction:** Experiments across unigrams `(1, 1)` and unigrams + bigrams `(1, 2)` with `sublinear_tf=True`, English stop-word removal, `max_features` (`10k`, `15k`, `25k`), and `min_df` (`2`, `3`).
3. **Model Comparison:** Trains and compares **Logistic Regression** (`C=2.0`, `lbfgs`) and **Multinomial Naive Bayes** (`alpha=0.5`) using a `random_state=42` stratified 80/20 split (`14,010` train / `3,503` test).
4. **Selection & Persistence:** Selects the highest-performing model on held-out F1-score (`Logistic Regression`) and persists the full `cleaner → tfidf → classifier` pipeline via `joblib.dump(..., compress=3)`.

---

## 7. Dataset Source and Attribution

- **Dataset:** Phishing Email Detection Dataset (`Phishing_Email.csv`)
- **Original Author:** Kaggle contributor *Cyber Cop* (`subhajournal`) — <https://www.kaggle.com/datasets/subhajournal/phishingemails>
- **Public Mirror (Direct Download):** <https://huggingface.co/datasets/zefang-liu/phishing-email-dataset>
- **License:** GNU Lesser General Public License v3.0 (LGPL-3.0)
- **Records & Labels:**
  - **Raw Records:** 18,650 rows (`Safe Email`: 11,322 | `Phishing Email`: 7,328)
  - **Cleaning Impact:** Removed 16 null-text rows, 3 whitespace-only rows, 533 literal `"empty"` rows, and 585 duplicate normalized texts.
  - **Cleaned Unique Dataset:** **17,513 records** (`Safe Email`: 10,977 [62.68%] | `Phishing Email`: 6,536 [37.32%])
  - **Scope Note:** The `Phishing Email` class contains both targeted phishing lures and general unsolicited spam/fraudulent messages, so predictions are surfaced as **PHISHING / SUSPICIOUS**.

---

## 8. Model Evaluation

Measured on the held-out **3,503-sample stratified test split** (`random_state=42`, TF-IDF Unigrams + Bigrams `(1, 2)`, `max_features=15,000`, `min_df=2`):

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (Selected)** | **98.23%** | **98.29%** | **96.94%** | **97.61%** | **99.79%** |
| Multinomial Naive Bayes | 97.57% | 98.34% | 95.10% | 96.69% | 99.69% |

**Selected Model Confusion Matrix (`Logistic Regression`, Test Split = 3,503):**
- True Negatives (`Safe Email` predicted `Safe`): **2,174**
- False Positives (`Safe Email` predicted `Phishing / Suspicious`): **22**
- False Negatives (`Phishing Email` predicted `Safe`): **40**
- True Positives (`Phishing Email` predicted `Phishing / Suspicious`): **1,267**

---

## 9. Screenshots

*(Run the application locally to capture and attach screenshots of the Dashboard, Message Scanner, Model Analytics, and About Project pages inside `assets/` if desired for your repository.)*

---

## 10. Installation Instructions

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/PhishGuard-AI.git
cd PhishGuard-AI

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 11. How to Train the Model

If `data/Phishing_Email.csv` is not present locally, use `--download` to fetch it automatically from the LGPL-3.0 public Hugging Face mirror:

```bash
python train_model.py --download
```

If `data/Phishing_Email.csv` is already placed inside `data/`:

```bash
python train_model.py
```

This generates `models/phishguard_pipeline.joblib` (~285 KB) and `models/model_metadata.json`.

---

## 12. How to Run the Application

```bash
streamlit run app.py
```

Run the automated test suite with:

```bash
pytest -v
```

---

## 13. Limitations

- **Text-Only Analysis:** Evaluates only pasted message text; does not verify sender identities, email headers (SPF/DKIM/DMARC), or domain registration age.
- **No Attachment or Live URL Inspection:** Does not open attachments, decode QR codes, or query live URL threat intelligence feeds.
- **Probabilistic Output:** Model probability reflects statistical similarity to the training corpus and does not guarantee real-world message safety.
- **Domain Coverage:** Trained primarily on English email data; short SMS messages or non-English messages may exhibit different confidence calibration.

---

## 14. Future Scope

- Fine-tuning compact transformer encoders (e.g., DistilBERT) alongside TF-IDF ensembles.
- Parsing raw `.eml` headers (SPF/DKIM/DMARC alignment) and lexical URL structure features.
- Multilingual phishing detection and feedback-driven active learning.

---

## 15. Author Information

- **Project:** PhishGuard AI — AI-Powered Phishing & Suspicious Message Detection System
- **Track:** Computer Science & Engineering — Google AI/ML Virtual Internship Submission
- **License:** MIT License (code); Dataset under LGPL-3.0
