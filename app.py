"""PhishGuard AI — Streamlit application entrypoint."""

from __future__ import annotations

import html
from datetime import datetime
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.ui_components import (
    ICONS,
    inject_custom_css,
    load_logo_svg,
    render_prediction_result,
    render_sidebar_brand,
    render_sidebar_footer,
    render_stat_card,
    render_top_bar,
)
from config import (
    APP_NAME,
    APP_TAGLINE,
    MAX_MESSAGE_LENGTH,
    METADATA_PATH,
    MODEL_PATH,
    SAMPLE_MESSAGES,
)
from evaluate import load_evaluation_metadata
from predictor import ModelNotAvailableError, load_trained_pipeline, predict_message


st.set_page_config(
    page_title=f"{APP_NAME} — {APP_TAGLINE}",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_ITEMS = [
    ("Dashboard", "Overview, live model metrics, and recent scan activity"),
    ("Message Scanner", "Analyze suspicious emails and SMS messages with machine learning"),
    ("Model Analytics", "Real evaluation metrics, confusion matrix, and model comparison"),
    ("About Project", "Architecture, methodology, dataset attribution, and limitations"),
]


@st.cache_resource(show_spinner=False)
def get_cached_pipeline():
    """Load and cache the trained Joblib pipeline if available."""
    if not MODEL_PATH.exists():
        return None
    return load_trained_pipeline(MODEL_PATH)


def init_session_state() -> None:
    """Initialize Streamlit session state keys safely."""
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Dashboard"
    if "persisted_scanner_text" not in st.session_state:
        st.session_state["persisted_scanner_text"] = ""
    if "scanner_nonce" not in st.session_state:
        st.session_state["scanner_nonce"] = 0
    if "last_result" not in st.session_state:
        st.session_state["last_result"] = None
    if "last_sample_note" not in st.session_state:
        st.session_state["last_sample_note"] = None
    if "scan_history" not in st.session_state:
        # Stores only timestamp, length, label, and confidence (never raw message text)
        st.session_state["scan_history"] = []


def navigate_to(page_name: str) -> None:
    """Switch active navigation page."""
    st.session_state["active_page"] = page_name


def _set_sample_message(sample: dict[str, str]) -> None:
    st.session_state["persisted_scanner_text"] = sample["text"]
    st.session_state["scanner_nonce"] += 1
    st.session_state["last_sample_note"] = f"{sample['title']} ({sample['category']})"
    st.session_state["last_result"] = None


def _clear_scanner() -> None:
    st.session_state["persisted_scanner_text"] = ""
    st.session_state["scanner_nonce"] += 1
    st.session_state["last_sample_note"] = None
    st.session_state["last_result"] = None


def render_sidebar(model_ready: bool, metadata: dict[str, Any] | None) -> str:
    """Render sidebar navigation and model status footer."""
    render_sidebar_brand()

    st.sidebar.markdown(
        '<div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;'
        'letter-spacing:0.08em;color:#929DB7;margin:0 0 0.55rem 0.25rem;">Navigation</div>',
        unsafe_allow_html=True,
    )

    active = st.session_state["active_page"]
    for page_name, _ in NAV_ITEMS:
        btn_type = "primary" if active == page_name else "secondary"
        if st.sidebar.button(page_name, key=f"nav_{page_name}", type=btn_type, use_container_width=True):
            if active != page_name:
                st.session_state["active_page"] = page_name
                st.rerun()

    selected_name = None
    if metadata and isinstance(metadata.get("selected_model"), dict):
        selected_name = metadata["selected_model"].get("model_name")

    render_sidebar_footer(model_ready=model_ready, selected_model_name=selected_name)
    return st.session_state["active_page"]


def render_missing_model_callout() -> None:
    """Display actionable guidance when the trained model or metadata file is missing."""
    st.markdown(
        """
        <div class="pg-glass" style="border-color:rgba(255,85,119,0.42);">
            <h3 style="margin:0 0 0.45rem 0;color:#FF5577;">Trained Model Artifact Not Found</h3>
            <p style="margin:0 0 0.6rem 0;color:#DCE3F8;font-size:0.92rem;line-height:1.55;">
                PhishGuard AI requires the trained scikit-learn TF-IDF pipeline and evaluation metadata.
                Run the following command in the <code>PhishGuard-AI</code> directory to train and save the model:
            </p>
            <pre style="background:rgba(7,11,24,0.85);padding:0.75rem 1rem;border-radius:12px;
                        border:1px solid rgba(255,255,255,0.1);color:#00D4FF;margin:0;">python train_model.py --download</pre>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard_page(model_ready: bool, metadata: dict[str, Any] | None) -> None:
    """Render the main overview dashboard."""
    logo_svg = load_logo_svg()
    st.markdown(
        f"""
        <div class="pg-hero">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:2rem;flex-wrap:wrap;">
                <div style="flex:1;min-width:260px;">
                    <div class="pg-eyebrow">NLP Threat Intelligence • Supervised ML</div>
                    <h1 class="pg-hero-title">
                        Stay Ahead of <span class="pg-gradient-text">Digital Threats.</span>
                    </h1>
                    <p class="pg-hero-sub">Intelligent message analysis powered by Machine Learning.</p>
                    <p class="pg-hero-body">
                        Detect suspicious communication patterns before they become a threat.
                        PhishGuard AI evaluates emails and text messages using TF-IDF feature extraction,
                        calibrated supervised classifiers, and transparent pattern explainability.
                    </p>
                </div>
                <div style="width:128px;height:128px;flex-shrink:0;display:flex;align-items:center;
                            justify-content:center;border-radius:28px;
                            background:rgba(7,11,24,0.55);border:1px solid rgba(0,212,255,0.28);
                            box-shadow:0 16px 38px rgba(0,212,255,0.14);">
                    <div style="width:92px;height:92px;">{logo_svg}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta_col1, cta_col2, _ = st.columns([1.2, 1.2, 2.6])
    with cta_col1:
        if st.button("Analyze a Message", type="primary", use_container_width=True, key="hero_cta_scan"):
            navigate_to("Message Scanner")
            st.rerun()
    with cta_col2:
        if st.button("Explore Analytics", type="secondary", use_container_width=True, key="hero_cta_analytics"):
            navigate_to("Model Analytics")
            st.rerun()

    st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)

    # Real statistics cards from model_metadata.json
    if metadata and "dataset" in metadata and "selected_model" in metadata:
        stats = metadata["dataset"]["stats"]
        metrics = metadata["selected_model"]["metrics"]
        selected_name = metadata["selected_model"]["model_name"]

        total_samples_val = f"{stats['cleaned_rows']:,}"
        total_samples_foot = f"{stats['raw_rows']:,} raw records cleaned"
        acc_val = f"{metrics['accuracy'] * 100:.2f}%"
        prec_val = f"{metrics['precision'] * 100:.2f}%"
        rec_val = f"{metrics['recall'] * 100:.2f}%"
        model_foot = f"Selected: {selected_name}"
    else:
        total_samples_val = "N/A"
        total_samples_foot = "Run train_model.py to populate"
        acc_val = "N/A"
        prec_val = "N/A"
        rec_val = "N/A"
        model_foot = "Model not yet trained"

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        render_stat_card("Total Dataset Samples", total_samples_val, total_samples_foot, "database")
    with c2:
        render_stat_card("Model Accuracy", acc_val, model_foot, "target")
    with c3:
        render_stat_card("Precision", prec_val, "Positive predictive accuracy", "check_circle")
    with c4:
        render_stat_card("Recall", rec_val, "Suspicious capture rate", "radar")

    st.markdown("<div style='height:1.25rem;'></div>", unsafe_allow_html=True)

    left_col, right_col = st.columns([1.45, 1.0], gap="large")
    with left_col:
        with st.container(border=True):
            st.markdown(
                '<h3 class="pg-section-title">Recent Session Activity</h3>'
                '<p class="pg-muted" style="margin-bottom:0.65rem;">'
                "Metadata-only session log (no message text is stored or persisted).</p>",
                unsafe_allow_html=True,
            )
            history = st.session_state.get("scan_history", [])
            if history:
                history_df = pd.DataFrame(history)
                st.dataframe(history_df, use_container_width=True, hide_index=True)
            else:
                st.info("No messages analyzed in this session yet. Open **Message Scanner** to test a message.")

    with right_col:
        st.markdown(
            """
            <div class="pg-glass">
                <h3 class="pg-section-title">Operational Scope & Limitations</h3>
                <p class="pg-muted" style="line-height:1.6;margin-bottom:0.75rem;">
                    PhishGuard AI performs supervised text classification on email and SMS bodies.
                    It estimates statistical similarity to historical phishing/spam and legitimate patterns.
                </p>
                <ul style="color:#C7D0E8;font-size:0.86rem;line-height:1.65;padding-left:1.1rem;margin:0;">
                    <li>Does <strong>not</strong> verify sender domains, SPF/DKIM, or email headers.</li>
                    <li>Does <strong>not</strong> inspect file attachments or execute live URL lookups.</li>
                    <li>Predictions are probabilistic estimates, never guarantees of safety.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if not model_ready:
        st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)
        render_missing_model_callout()


def render_scanner_page(pipeline, model_ready: bool) -> None:
    """Render the Message Intelligence Scanner workspace."""
    st.markdown(
        """
        <div class="pg-glass" style="margin-bottom:1.15rem;">
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:0.75rem;">
                <div>
                    <h2 style="font-family:'Manrope',sans-serif;font-size:1.45rem;font-weight:800;margin:0;">
                        Message Intelligence Scanner
                    </h2>
                    <p class="pg-muted" style="margin:0.2rem 0 0 0;">
                        Analyze suspicious emails and SMS messages with machine learning.
                    </p>
                </div>
                <span class="pg-pill" style="color:#00D4FF;border-color:rgba(0,212,255,0.32);">
                    Max Input: 15,000 chars
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not model_ready:
        render_missing_model_callout()
        st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)

    # Sample message buttons clearly labeled as synthetic examples
    st.markdown(
        '<div style="font-size:0.82rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;'
        'color:#929DB7;margin-bottom:0.55rem;">Sample Messages '
        '<span style="color:#A78BFA;text-transform:none;font-weight:500;">'
        '(Synthetic demonstration examples — not verified real-world threats)</span></div>',
        unsafe_allow_html=True,
    )
    row1_cols = st.columns(3, gap="small")
    for col, sample in zip(row1_cols, SAMPLE_MESSAGES[:3]):
        with col:
            if st.button(
                sample["title"],
                key=f"sample_{sample['id']}",
                type="secondary",
                use_container_width=True,
                help=f"{sample['category']}: loads an illustrative example into the scanner.",
            ):
                _set_sample_message(sample)
                st.rerun()

    row2_cols = st.columns(3, gap="small")
    for col, sample in zip(row2_cols[:2], SAMPLE_MESSAGES[3:]):
        with col:
            if st.button(
                sample["title"],
                key=f"sample_{sample['id']}",
                type="secondary",
                use_container_width=True,
                help=f"{sample['category']}: loads an illustrative example into the scanner.",
            ):
                _set_sample_message(sample)
                st.rerun()

    if st.session_state.get("last_sample_note"):
        st.caption(f"Loaded sample: {st.session_state['last_sample_note']}")

    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)

    # Input Glass Card
    with st.container(border=True):
        message_text = st.text_area(
            "Paste your message",
            value=st.session_state["persisted_scanner_text"],
            key=f"scanner_text_{st.session_state['scanner_nonce']}",
            height=195,
            max_chars=MAX_MESSAGE_LENGTH,
            placeholder=(
                "Paste an email body, SMS alert, or suspicious text message here to evaluate "
                "its linguistic risk profile..."
            ),
        )
        st.session_state["persisted_scanner_text"] = message_text

        char_count = len(message_text)
        word_count = len(message_text.split()) if message_text.strip() else 0

        meta_col, btn_clear_col, btn_scan_col = st.columns([2.4, 0.8, 1.1], gap="small")
        with meta_col:
            st.markdown(
                f'<div style="padding-top:0.55rem;font-size:0.84rem;color:#929DB7;">'
                f'<strong style="color:#F4F6FF;">{char_count:,}</strong> / {MAX_MESSAGE_LENGTH:,} characters '
                f'&bull; <strong style="color:#F4F6FF;">{word_count:,}</strong> words</div>',
                unsafe_allow_html=True,
            )
        with btn_clear_col:
            st.button("Clear", type="secondary", use_container_width=True, on_click=_clear_scanner)
        with btn_scan_col:
            analyze_clicked = st.button(
                "Analyze Message",
                type="primary",
                use_container_width=True,
                disabled=not model_ready,
            )

    if analyze_clicked:
        scan_placeholder = st.empty()
        scan_placeholder.markdown(
            """
            <div class="pg-glass" style="margin-top:1rem;">
                <div style="font-size:0.88rem;font-weight:600;color:#00D4FF;">
                    Running preprocessing, TF-IDF vectorization, and pattern inspection...
                </div>
                <div class="pg-scan-bar"><div class="pg-scan-beam"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        try:
            result = predict_message(message_text, pipeline=pipeline)
            st.session_state["last_result"] = result
            st.session_state["scan_history"].insert(
                0,
                {
                    "Time": datetime.now().strftime("%H:%M:%S"),
                    "Classification": result["predicted_label"],
                    "Confidence": f"{result['confidence'] * 100:.1f}%",
                    "Length": f"{result['char_count']} chars",
                    "Rule Indicators": len(result["indicators"]),
                },
            )
            st.session_state["scan_history"] = st.session_state["scan_history"][:15]
        except ValueError as err:
            st.session_state["last_result"] = None
            st.warning(str(err))
        except ModelNotAvailableError as err:
            st.session_state["last_result"] = None
            st.error(str(err))
        except Exception as err:
            st.session_state["last_result"] = None
            st.error(f"Unexpected analysis error: {err}")
        finally:
            scan_placeholder.empty()

    result = st.session_state.get("last_result")
    if result:
        st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)
        render_prediction_result(result)

        st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)
        exp_left, exp_right = st.columns([1.25, 1.0], gap="large")

        with exp_left:
            with st.container(border=True):
                st.markdown(
                    '<h3 class="pg-section-title">Rule-Based Textual Indicators</h3>'
                    '<p class="pg-muted" style="margin-bottom:0.65rem;">'
                    "Heuristic phrase highlighting is separate from the ML classifier and is not standalone proof of phishing."
                    "</p>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="pg-highlight-box">{result["highlighted_html"]}</div>',
                    unsafe_allow_html=True,
                )
                if result["indicators"]:
                    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
                    for ind in result["indicators"]:
                        sev_color = "#FF5577" if ind["severity"] == "high" else "#F59E0B"
                        phrases_str = ", ".join(html.escape(p) for p in ind["matched_phrases"][:5])
                        st.markdown(
                            f"""
                            <div style="padding:0.65rem 0.85rem;border-radius:12px;margin-bottom:0.45rem;
                                        background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.09);">
                                <div style="font-size:0.85rem;font-weight:700;color:{sev_color};">
                                    {html.escape(ind['category'])}
                                </div>
                                <div style="font-size:0.8rem;color:#929DB7;margin:0.15rem 0;">
                                    {html.escape(ind['description'])}
                                </div>
                                <div style="font-size:0.8rem;color:#F4F6FF;">
                                    Matched: <code>{phrases_str}</code>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                else:
                    st.markdown(
                        '<p class="pg-muted" style="margin-top:0.65rem;">'
                        "No rule-based urgency, credential-harvesting, or suspicious link patterns matched.</p>",
                        unsafe_allow_html=True,
                    )

        with exp_right:
            with st.container(border=True):
                st.markdown(
                    '<h3 class="pg-section-title">ML Model Feature Signals</h3>'
                    '<p class="pg-muted" style="margin-bottom:0.65rem;">'
                    "Top TF-IDF n-grams in your message contributing positively toward the suspicious class."
                    "</p>",
                    unsafe_allow_html=True,
                )
                tokens = result.get("top_model_tokens", [])
                if tokens:
                    chips_html = "".join(
                        f'<span class="pg-chip">{html.escape(t["token"])} '
                        f'<span style="color:#00D4FF;">+{t["contribution"]:.3f}</span></span>'
                        for t in tokens
                    )
                    st.markdown(f"<div>{chips_html}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(
                        '<p class="pg-muted">No strong suspicious TF-IDF n-grams detected in this message.</p>',
                        unsafe_allow_html=True,
                    )

                st.markdown(
                    f"""
                    <div style="margin-top:1rem;padding-top:0.85rem;border-top:1px solid rgba(255,255,255,0.09);">
                        <div style="font-size:0.82rem;font-weight:700;color:#F4F6FF;margin-bottom:0.45rem;">
                            Class Probability Breakdown
                        </div>
                        <div style="display:flex;justify-content:space-between;font-size:0.85rem;color:#C7D0E8;margin-bottom:0.25rem;">
                            <span>Phishing / Suspicious</span>
                            <strong style="color:#FF5577;">{result['phishing_probability'] * 100:.2f}%</strong>
                        </div>
                        <div style="display:flex;justify-content:space-between;font-size:0.85rem;color:#C7D0E8;">
                            <span>Legitimate</span>
                            <strong style="color:#32D6A0;">{result['legitimate_probability'] * 100:.2f}%</strong>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def _plotly_dark_layout(fig: go.Figure, height: int = 360) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(7,11,24,0.45)",
        font=dict(family="Inter, Manrope, sans-serif", color="#DCE3F8", size=12),
        margin=dict(l=20, r=20, t=38, b=24),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#DCE3F8")),
    )
    return fig


def render_analytics_page(metadata: dict[str, Any] | None) -> None:
    """Render the Model Analytics dashboard from real evaluation metadata."""
    if not metadata:
        render_missing_model_callout()
        return

    selected = metadata["selected_model"]
    metrics = selected["metrics"]
    comparison = metadata["model_comparison"]
    dataset_info = metadata["dataset"]
    stats = dataset_info["stats"]

    # A. Model Performance Cards
    p1, p2, p3, p4 = st.columns(4, gap="medium")
    with p1:
        render_stat_card("Accuracy", f"{metrics['accuracy'] * 100:.2f}%", selected["model_name"], "target")
    with p2:
        render_stat_card("Precision", f"{metrics['precision'] * 100:.2f}%", "Phishing class precision", "check_circle")
    with p3:
        render_stat_card("Recall", f"{metrics['recall'] * 100:.2f}%", "Phishing class recall", "radar")
    with p4:
        render_stat_card(
            "F1-Score",
            f"{metrics['f1_score'] * 100:.2f}%",
            f"ROC-AUC: {metrics.get('roc_auc', 0) * 100:.2f}%",
            "database",
        )

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # B. Confusion Matrix & C. Model Comparison
    col_cm, col_cmp = st.columns([1.0, 1.25], gap="large")

    with col_cm:
        with st.container(border=True):
            st.markdown(
                '<h3 class="pg-section-title">Confusion Matrix (Test Split)</h3>'
                '<p class="pg-muted">Actual vs. predicted counts on held-out evaluation records.</p>',
                unsafe_allow_html=True,
            )
            cm = metrics["confusion_matrix"]
            labels = ["Safe (0)", "Phishing (1)"]
            fig_cm = go.Figure(
                data=go.Heatmap(
                    z=cm,
                    x=labels,
                    y=labels,
                    colorscale=[[0, "#0D1426"], [0.5, "#5B21B6"], [1, "#00D4FF"]],
                    text=[[f"{val:,}" for val in row] for row in cm],
                    texttemplate="%{text}",
                    textfont={"size": 17, "color": "#F4F6FF"},
                    hovertemplate="Actual: %{y}<br>Predicted: %{x}<br>Count: %{z:,}<extra></extra>",
                    showscale=False,
                )
            )
            fig_cm.update_xaxes(title_text="Predicted Label", tickangle=0)
            fig_cm.update_yaxes(title_text="Actual Label", autorange="reversed")
            _plotly_dark_layout(fig_cm, height=340)
            fig_cm.update_layout(margin=dict(l=88, r=20, t=20, b=52))
            st.plotly_chart(fig_cm, use_container_width=True)

    with col_cmp:
        with st.container(border=True):
            st.markdown(
                '<h3 class="pg-section-title">Model Comparison</h3>'
                '<p class="pg-muted">Held-out test performance: Logistic Regression vs. Multinomial Naive Bayes.</p>',
                unsafe_allow_html=True,
            )
            metric_keys = ["accuracy", "precision", "recall", "f1_score"]
            metric_labels = ["Accuracy", "Precision", "Recall", "F1-Score"]
            colors = ["#8B5CF6", "#00D4FF"]

            fig_cmp = go.Figure()
            for idx, entry in enumerate(comparison):
                vals = [entry["metrics"][k] * 100 for k in metric_keys]
                fig_cmp.add_trace(
                    go.Bar(
                        name=entry["model_name"],
                        x=metric_labels,
                        y=vals,
                        marker_color=colors[idx % len(colors)],
                        text=[f"{v:.2f}%" for v in vals],
                        textposition="outside",
                        textfont=dict(size=11, color="#DCE3F8"),
                    )
                )
            fig_cmp.update_layout(barmode="group")
            fig_cmp.update_xaxes(tickangle=0)
            fig_cmp.update_yaxes(range=[85, 102], title_text="Score (%)")
            _plotly_dark_layout(fig_cmp, height=340)
            fig_cmp.update_layout(
                margin=dict(l=48, r=16, t=46, b=36),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            )
            st.plotly_chart(fig_cmp, use_container_width=True)

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # D. Dataset Distribution & E. Training Information
    col_dist, col_info = st.columns([1.0, 1.25], gap="large")

    with col_dist:
        with st.container(border=True):
            st.markdown(
                '<h3 class="pg-section-title">Dataset Class Distribution</h3>'
                '<p class="pg-muted">Cleaned unique records by original dataset label.</p>',
                unsafe_allow_html=True,
            )
            dist_labels = ["Safe Email (Legitimate)", "Phishing Email (Suspicious)"]
            dist_values = [stats["legitimate_count"], stats["phishing_count"]]
            fig_dist = go.Figure(
                data=[
                    go.Pie(
                        labels=dist_labels,
                        values=dist_values,
                        hole=0.58,
                        marker=dict(colors=["#32D6A0", "#FF5577"], line=dict(color="#070B18", width=2)),
                        textinfo="percent",
                        textfont=dict(size=14, color="#F4F6FF"),
                        hovertemplate="%{label}<br>Count: %{value:,}<br>Share: %{percent}<extra></extra>",
                    )
                ]
            )
            _plotly_dark_layout(fig_dist, height=330)
            fig_dist.update_layout(
                margin=dict(l=16, r=16, t=16, b=52),
                legend=dict(orientation="h", yanchor="top", y=-0.04, xanchor="center", x=0.5),
            )
            st.plotly_chart(fig_dist, use_container_width=True)

    with col_info:
        with st.container(border=True):
            st.markdown(
                '<h3 class="pg-section-title">Training & Pipeline Metadata</h3>'
                '<p class="pg-muted" style="margin-bottom:0.65rem;">'
                "Verified dataset provenance, split sizes, and selected TF-IDF configuration.</p>",
                unsafe_allow_html=True,
            )
            tfidf_cfg = selected["tfidf_config"]
            rows = [
                ("Dataset", dataset_info["name"]),
                ("License", dataset_info["license"]),
                ("Raw Records", f"{stats['raw_rows']:,}"),
                ("Cleaned Unique Records", f"{stats['cleaned_rows']:,}"),
                ("Training Split (80%)", f"{dataset_info['train_samples']:,} samples"),
                ("Test Split (20%)", f"{dataset_info['test_samples']:,} samples"),
                ("Selected Classifier", selected["model_name"]),
                ("Feature Extraction", f"TF-IDF ({tfidf_cfg['config_name']})"),
                ("Fitted Vocabulary Size", f"{tfidf_cfg['vocabulary_size']:,} terms"),
                ("Random Seed", str(metadata["random_state"])),
            ]
            meta_rows_html = "".join(
                f'<div style="display:flex;justify-content:space-between;gap:1rem;'
                f'padding:0.44rem 0.2rem;border-bottom:1px solid rgba(255,255,255,0.07);'
                f'font-size:0.84rem;">'
                f'<span style="color:#929DB7;flex-shrink:0;">{html.escape(k)}</span>'
                f'<span style="color:#F4F6FF;font-weight:600;text-align:right;">{html.escape(v)}</span>'
                f'</div>'
                for k, v in rows
            )
            st.markdown(f"<div>{meta_rows_html}</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Full Model Comparison + TF-IDF CV Experiment Table
    with st.container(border=True):
        st.markdown(
            '<h3 class="pg-section-title">TF-IDF Feature Experiments (5-Fold Stratified CV on Training Set)</h3>'
            '<p class="pg-muted" style="margin-bottom:0.65rem;">'
            "Unigram vs. unigram+bigram experiments used to select the TF-IDF configuration without test-set leakage.</p>",
            unsafe_allow_html=True,
        )
        exp_df = pd.DataFrame(metadata["tfidf_experiments"])
        exp_df = exp_df[
            ["model_name", "config_name", "cv_accuracy", "cv_precision", "cv_recall", "cv_f1"]
        ].rename(
            columns={
                "model_name": "Model",
                "config_name": "TF-IDF Configuration",
                "cv_accuracy": "CV Accuracy",
                "cv_precision": "CV Precision",
                "cv_recall": "CV Recall",
                "cv_f1": "CV F1",
            }
        )
        st.dataframe(exp_df, use_container_width=True, hide_index=True)


def render_about_page(metadata: dict[str, Any] | None) -> None:
    """Render the About Project informational page."""
    st.markdown(
        """
        <div class="pg-glass" style="margin-bottom:1.15rem;">
            <div class="pg-eyebrow">Academic & Internship Submission</div>
            <h2 style="font-family:'Manrope',sans-serif;font-size:1.55rem;font-weight:800;margin:0 0 0.5rem 0;">
                PhishGuard AI – AI-Powered Phishing Detection System
            </h2>
            <p style="color:#DCE3F8;font-size:0.95rem;line-height:1.65;margin:0;">
                <strong>Project Objective:</strong> To demonstrate the application of Natural Language Processing (NLP)
                and supervised Machine Learning in identifying potentially suspicious or phishing digital communications
                through an interactive, production-style web application.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown(
            """
            <div class="pg-glass" style="height:100%;">
                <h3 class="pg-section-title">End-to-End Methodology</h3>
                <p style="color:#00D4FF;font-weight:600;font-size:0.9rem;margin:0.4rem 0 0.85rem 0;">
                    Dataset Collection &rarr; Preprocessing &rarr; TF-IDF &rarr; Model Training &rarr; Evaluation &rarr; Prediction
                </p>
                <ul style="color:#C7D0E8;font-size:0.88rem;line-height:1.68;padding-left:1.15rem;margin:0;">
                    <li><strong>TF-IDF Vectorization:</strong> Converts normalized text into weighted unigram and bigram
                    scores using term frequency balanced by inverse document frequency, highlighting discriminative
                    security-relevant phrases while down-weighting common words.</li>
                    <li><strong>Supervised Classification:</strong> Compares Logistic Regression and Multinomial Naive Bayes
                    on stratified splits and persists the winning scikit-learn Pipeline via Joblib.</li>
                    <li><strong>Explainability Layer:</strong> Separates statistical classifier probabilities from
                    deterministic rule-based keyword/URL indicators for transparent user interpretation.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_b:
        st.markdown(
            """
            <div class="pg-glass" style="height:100%;">
                <h3 class="pg-section-title">Technology Stack & Architecture</h3>
                <div style="margin:0.6rem 0 0.9rem 0;">
                    <span class="pg-chip">Python 3.10+</span>
                    <span class="pg-chip">Scikit-learn</span>
                    <span class="pg-chip">TF-IDF</span>
                    <span class="pg-chip">Logistic Regression</span>
                    <span class="pg-chip">Multinomial Naive Bayes</span>
                    <span class="pg-chip">Pandas & NumPy</span>
                    <span class="pg-chip">Plotly & Matplotlib</span>
                    <span class="pg-chip">Streamlit</span>
                    <span class="pg-chip">Joblib</span>
                    <span class="pg-chip">Pytest</span>
                </div>
                <p style="color:#C7D0E8;font-size:0.88rem;line-height:1.65;margin:0;">
                    Machine learning preprocessing, model training, evaluation, and inference modules
                    (<code>preprocess.py</code>, <code>train_model.py</code>, <code>evaluate.py</code>, <code>predictor.py</code>)
                    are cleanly decoupled from Streamlit presentation code (<code>app.py</code>, <code>components/ui_components.py</code>).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)

    col_c, col_d = st.columns(2, gap="large")
    with col_c:
        st.markdown(
            """
            <div class="pg-glass" style="height:100%;">
                <h3 class="pg-section-title">Important Limitations</h3>
                <ul style="color:#C7D0E8;font-size:0.88rem;line-height:1.68;padding-left:1.15rem;margin:0.5rem 0 0 0;">
                    <li>Text-only classification: does not inspect email headers (SPF, DKIM, DMARC) or sender reputation.</li>
                    <li>Does not scan file attachments, QR codes, or perform live URL/domain threat lookups.</li>
                    <li>Model probability reflects statistical confidence on training-like text, not guaranteed real-world safety.</li>
                    <li>Training data includes both phishing lures and general unsolicited spam labeled as suspicious.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_d:
        st.markdown(
            """
            <div class="pg-glass" style="height:100%;">
                <h3 class="pg-section-title">Future Scope & Internship Context</h3>
                <ul style="color:#C7D0E8;font-size:0.88rem;line-height:1.68;padding-left:1.15rem;margin:0.5rem 0 0.85rem 0;">
                    <li>Transformer-based fine-tuning (e.g., DistilBERT) for deeper semantic context.</li>
                    <li>Email header authentication parsing (SPF/DKIM/DMARC) and safe URL sandboxing.</li>
                    <li>Multilingual phishing detection across SMS and messaging platforms.</li>
                </ul>
                <div style="padding:0.75rem 0.9rem;border-radius:12px;background:rgba(139,92,246,0.12);
                            border:1px solid rgba(139,92,246,0.34);font-size:0.83rem;color:#E9D5FF;line-height:1.5;">
                    <strong>Internship Context:</strong> Developed by a Computer Science &amp; Engineering student
                    in connection with the <strong>Google AI/ML Virtual Internship</strong>. This is an independent
                    academic project and is not officially developed, endorsed, or certified by Google.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main() -> None:
    init_session_state()
    inject_custom_css()

    pipeline = get_cached_pipeline()
    metadata = load_evaluation_metadata(METADATA_PATH)
    model_ready = pipeline is not None

    active_page = render_sidebar(model_ready=model_ready, metadata=metadata)
    page_desc = dict(NAV_ITEMS).get(active_page, "")
    scan_count = len(st.session_state.get("scan_history", []))

    render_top_bar(
        title=active_page,
        description=page_desc,
        model_ready=model_ready,
        scan_count=scan_count,
    )

    if active_page == "Dashboard":
        render_dashboard_page(model_ready=model_ready, metadata=metadata)
    elif active_page == "Message Scanner":
        render_scanner_page(pipeline=pipeline, model_ready=model_ready)
    elif active_page == "Model Analytics":
        render_analytics_page(metadata=metadata)
    elif active_page == "About Project":
        render_about_page(metadata=metadata)


if __name__ == "__main__":
    main()
