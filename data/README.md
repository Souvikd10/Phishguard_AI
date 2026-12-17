# Dataset Documentation — PhishGuard AI

## 1. Dataset Overview
- **Dataset Name:** Phishing Email Detection (`Phishing_Email.csv`)
- **Original Author / Attribution:** Created by Kaggle contributor *Cyber Cop* (`subhajournal`)
- **Original Source URL:** <https://www.kaggle.com/datasets/subhajournal/phishingemails>
- **Public Mirror URL (Direct CSV Access):** <https://huggingface.co/datasets/zefang-liu/phishing-email-dataset>
- **Direct Download Link:** <https://huggingface.co/datasets/zefang-liu/phishing-email-dataset/resolve/main/Phishing_Email.csv>
- **License:** GNU Lesser General Public License v3.0 (LGPL-3.0)

## 2. Raw Dataset Statistics
- **Total Raw Records:** 18,650 rows
- **Columns:** `Unnamed: 0` (index column), `Email Text` (message text), `Email Type` (class label)
- **Raw Label Distribution:**
  - `Safe Email`: 11,322 records
  - `Phishing Email`: 7,328 records
- **Missing Values:** 16 null entries in `Email Text`; 0 null entries in `Email Type`

> **Dataset Scope Note:** While the dataset uses the binary labels `Safe Email` and `Phishing Email`, manual inspection shows that the `Phishing Email` class encompasses both targeted phishing lures and broader unsolicited spam/fraudulent emails (such as software spam and promotional/financial spam). Accordingly, PhishGuard AI presents positive predictions as **PHISHING / SUSPICIOUS** rather than claiming every flagged text is a verified targeted phishing attack.

## 3. Cleaning & Filtering Decisions
To prevent noisy artifacts and train/test data leakage, `preprocess.py` applies deterministic cleaning before any dataset split:
1. Drop unused CSV index column (`Unnamed: 0`).
2. Drop rows with missing (`NaN`) `Email Text` (16 rows) or `Email Type` (0 rows).
3. Remove whitespace-only records (3 rows) and literal `"empty"` placeholder strings present in upstream extraction (533 rows), leaving 18,098 non-empty rows.
4. Normalize text (cap extreme outlier dumps > 50,000 raw characters, HTML unescape, HTML tag stripping, control-character removal, lowercasing, and whitespace collapsing).
5. Check for conflicting labels across identical normalized texts and remove any ambiguous entries (0 conflicting normalized texts after removing `"empty"` rows).
6. Remove exact normalized text duplicates (585 duplicate rows removed), yielding **17,513 unique cleaned records**:
   - `Safe Email` (label `0`): 10,977 records (62.68%)
   - `Phishing Email` (label `1`): 6,536 records (37.32%)

## 4. Manual Download Instructions
If `data/Phishing_Email.csv` is not present locally (for example, after cloning from GitHub where large CSV files are gitignored):

Option A — Automatic download via the training script:
```bash
python train_model.py --download
```

Option B — Manual download:
1. Download `Phishing_Email.csv` from <https://huggingface.co/datasets/zefang-liu/phishing-email-dataset/resolve/main/Phishing_Email.csv> (or from the original Kaggle dataset page <https://www.kaggle.com/datasets/subhajournal/phishingemails>).
2. Place the file at `PhishGuard-AI/data/Phishing_Email.csv`.
3. Run `python train_model.py`.
