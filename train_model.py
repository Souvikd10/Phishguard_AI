"""Training pipeline for PhishGuard AI: TF-IDF experiments, model comparison, and persistence."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import joblib
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

from config import (
    DATASET_DOWNLOAD_URL,
    DATASET_LICENSE,
    DATASET_MIRROR_URL,
    DATASET_NAME,
    DATASET_PATH,
    DATASET_SOURCE_URL,
    METADATA_PATH,
    MODEL_PATH,
    RANDOM_STATE,
    TEST_SIZE,
)
from evaluate import (
    compute_classification_metrics,
    save_evaluation_metadata,
    select_best_model,
)
from preprocess import clean_text_series, load_and_clean_dataset


TFIDF_EXPERIMENTS = [
    {
        "config_name": "Unigrams (1,1) | max=10k | min_df=2",
        "ngram_range": (1, 1),
        "max_features": 10000,
        "min_df": 2,
    },
    {
        "config_name": "Unigrams + Bigrams (1,2) | max=15k | min_df=2",
        "ngram_range": (1, 2),
        "max_features": 15000,
        "min_df": 2,
    },
    {
        "config_name": "Unigrams + Bigrams (1,2) | max=25k | min_df=3",
        "ngram_range": (1, 2),
        "max_features": 25000,
        "min_df": 3,
    },
]


def download_dataset(target_path: Path = DATASET_PATH, url: str = DATASET_DOWNLOAD_URL) -> Path:
    """Download the Phishing_Email.csv dataset if not already present."""
    target_path = Path(target_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading dataset from {url} ...")
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    target_path.write_bytes(response.content)
    print(f"Dataset saved to {target_path} ({target_path.stat().st_size / (1024 * 1024):.2f} MB)")
    return target_path


def build_pipeline(
    classifier,
    ngram_range: tuple[int, int],
    max_features: int,
    min_df: int,
) -> Pipeline:
    """Construct a leak-free preprocessing + TF-IDF + classifier pipeline."""
    return Pipeline(
        steps=[
            ("cleaner", FunctionTransformer(clean_text_series, validate=False)),
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=ngram_range,
                    max_features=max_features,
                    min_df=min_df,
                    sublinear_tf=True,
                    stop_words="english",
                    strip_accents="unicode",
                ),
            ),
            ("classifier", classifier),
        ]
    )


def _make_classifier(model_key: str):
    if model_key == "logistic_regression":
        return LogisticRegression(
            C=2.0,
            max_iter=1000,
            solver="lbfgs",
            random_state=RANDOM_STATE,
        )
    if model_key == "multinomial_nb":
        return MultinomialNB(alpha=0.5)
    raise ValueError(f"Unsupported model key: {model_key}")


def train_and_evaluate(
    dataset_path: Path = DATASET_PATH,
    model_path: Path = MODEL_PATH,
    metadata_path: Path = METADATA_PATH,
) -> dict:
    """Run full training workflow: cleaning, stratified split, TF-IDF CV, test eval, and export."""
    cleaned_df, dataset_stats = load_and_clean_dataset(dataset_path)

    X = cleaned_df["text"].tolist()
    X_clean = cleaned_df["cleaned_text"].tolist()
    y = cleaned_df["label"].to_numpy()

    X_train, X_test, X_train_clean, _X_test_clean, y_train, y_test = train_test_split(
        X,
        X_clean,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    tfidf_experiments_log: list[dict] = []

    model_specs = [
        ("logistic_regression", "Logistic Regression"),
        ("multinomial_nb", "Multinomial Naive Bayes"),
    ]

    best_cv_by_model: dict[str, dict] = {}

    print("Running 5-fold Stratified CV on training split for TF-IDF feature configurations...")
    for model_key, model_label in model_specs:
        best_score = -1.0
        for exp in TFIDF_EXPERIMENTS:
            cv_pipe = Pipeline(
                steps=[
                    (
                        "tfidf",
                        TfidfVectorizer(
                            ngram_range=exp["ngram_range"],
                            max_features=exp["max_features"],
                            min_df=exp["min_df"],
                            sublinear_tf=True,
                            stop_words="english",
                            strip_accents="unicode",
                        ),
                    ),
                    ("classifier", _make_classifier(model_key)),
                ]
            )
            cv_scores = cross_validate(
                cv_pipe,
                X_train_clean,
                y_train,
                cv=cv,
                scoring=["accuracy", "precision", "recall", "f1"],
                n_jobs=1,
            )
            mean_f1 = round(float(cv_scores["test_f1"].mean()), 4)
            mean_acc = round(float(cv_scores["test_accuracy"].mean()), 4)
            mean_prec = round(float(cv_scores["test_precision"].mean()), 4)
            mean_rec = round(float(cv_scores["test_recall"].mean()), 4)

            entry = {
                "model_key": model_key,
                "model_name": model_label,
                "config_name": exp["config_name"],
                "ngram_range": list(exp["ngram_range"]),
                "max_features": exp["max_features"],
                "min_df": exp["min_df"],
                "cv_accuracy": mean_acc,
                "cv_precision": mean_prec,
                "cv_recall": mean_rec,
                "cv_f1": mean_f1,
            }
            tfidf_experiments_log.append(entry)
            print(
                f"  [{model_label}] {exp['config_name']} -> "
                f"CV F1={mean_f1:.4f}, Acc={mean_acc:.4f}"
            )

            if mean_f1 > best_score:
                best_score = mean_f1
                best_cv_by_model[model_key] = {
                    "model_name": model_label,
                    "experiment": exp,
                    "cv_f1": mean_f1,
                }

    print("\nTraining final candidate pipelines on full training split and evaluating on test set...")
    evaluated_models: list[dict] = []
    fitted_pipelines: dict[str, Pipeline] = {}

    for model_key, model_label in model_specs:
        chosen_exp = best_cv_by_model[model_key]["experiment"]
        pipeline = build_pipeline(
            classifier=_make_classifier(model_key),
            ngram_range=chosen_exp["ngram_range"],
            max_features=chosen_exp["max_features"],
            min_df=chosen_exp["min_df"],
        )
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]
        metrics = compute_classification_metrics(y_test, y_pred, y_prob)

        vocab_size = len(pipeline.named_steps["tfidf"].vocabulary_)
        evaluated_models.append(
            {
                "model_key": model_key,
                "model_name": model_label,
                "tfidf_config": {
                    "config_name": chosen_exp["config_name"],
                    "ngram_range": list(chosen_exp["ngram_range"]),
                    "max_features": chosen_exp["max_features"],
                    "min_df": chosen_exp["min_df"],
                    "vocabulary_size": int(vocab_size),
                },
                "metrics": metrics,
            }
        )
        fitted_pipelines[model_key] = pipeline
        print(
            f"  {model_label}: Acc={metrics['accuracy']:.4f}, "
            f"Prec={metrics['precision']:.4f}, Rec={metrics['recall']:.4f}, "
            f"F1={metrics['f1_score']:.4f}, ROC-AUC={metrics.get('roc_auc', 0):.4f}"
        )

    best_entry = select_best_model(evaluated_models)
    best_key = best_entry["model_key"]
    best_pipeline = fitted_pipelines[best_key]

    model_path = Path(model_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipeline, model_path, compress=3)
    print(f"\nSelected best model: {best_entry['model_name']} -> saved to {model_path}")

    metadata = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "dataset": {
            "name": DATASET_NAME,
            "source_url": DATASET_SOURCE_URL,
            "mirror_url": DATASET_MIRROR_URL,
            "license": DATASET_LICENSE,
            "stats": dataset_stats,
            "train_samples": int(len(X_train)),
            "test_samples": int(len(X_test)),
            "train_label_distribution": {
                "Safe Email": int((y_train == 0).sum()),
                "Phishing Email": int((y_train == 1).sum()),
            },
            "test_label_distribution": {
                "Safe Email": int((y_test == 0).sum()),
                "Phishing Email": int((y_test == 1).sum()),
            },
        },
        "selected_model": best_entry,
        "model_comparison": evaluated_models,
        "tfidf_experiments": tfidf_experiments_log,
    }
    save_evaluation_metadata(metadata, metadata_path)
    print(f"Evaluation metadata saved to {metadata_path}")
    return metadata


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train and evaluate PhishGuard AI models.")
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download Phishing_Email.csv automatically if not present in data/.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.download and not DATASET_PATH.exists():
        download_dataset()
    train_and_evaluate()
