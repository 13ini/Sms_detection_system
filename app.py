"""
app.py
------
AI-Based Multilingual SMS Scam Detection System
Streamlit Web Application

Run with:  streamlit run app.py
"""

import os
import sys
import pickle
import streamlit as st

# ── Project root on path ───────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from utils.preprocessing import preprocess
from utils.explain import find_suspicious_keywords, highlight_keywords, build_explanation

# ─── Page Configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="SMS Scam Detector – Nepal",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── Global reset ── */
html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }

/* ── Background ── */
.stApp { background: #0f1117; color: #e8eaf0; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #161b27;
    border-right: 1px solid #2a2f3d;
}

/* ── Header card ── */
.header-card {
    background: linear-gradient(135deg, #1a2035 0%, #0d1526 100%);
    border: 1px solid #2a3a5c;
    border-radius: 16px;
    padding: 28px 36px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.header-card::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, #3b82f620 0%, transparent 70%);
    border-radius: 50%;
}
.header-title {
    font-size: 2rem; font-weight: 700;
    background: linear-gradient(90deg, #60a5fa, #a78bfa);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin: 0 0 6px;
}
.header-sub {
    font-size: 0.95rem; color: #94a3b8; margin: 0;
}

/* ── Result card base ── */
.result-card {
    border-radius: 14px;
    padding: 22px 26px;
    margin: 12px 0;
    border: 1px solid;
}
.scam-card {
    background: linear-gradient(135deg, #2d1515, #1a0d0d);
    border-color: #ef4444;
    box-shadow: 0 0 20px #ef444420;
}
.legit-card {
    background: linear-gradient(135deg, #0f2d1a, #091a10);
    border-color: #22c55e;
    box-shadow: 0 0 20px #22c55e20;
}
.result-label {
    font-size: 1.8rem; font-weight: 700; margin: 0 0 4px;
}
.scam-label  { color: #ef4444; }
.legit-label { color: #22c55e; }

/* ── Metric chip ── */
.metric-row { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 14px; }
.chip {
    background: #1e2535;
    border: 1px solid #2a3a5c;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 0.85rem;
    color: #94a3b8;
}
.chip strong { color: #e2e8f0; display: block; font-size: 1rem; }

/* ── Confidence bar ── */
.conf-bar-bg {
    background: #1e2535;
    border-radius: 99px;
    height: 10px;
    margin-top: 6px;
    overflow: hidden;
}
.conf-bar-fill {
    height: 100%;
    border-radius: 99px;
    transition: width 0.6s ease;
}

/* ── Explanation box ── */
.explain-box {
    background: #161b27;
    border: 1px solid #2a3a5c;
    border-radius: 12px;
    padding: 20px 24px;
    margin-top: 16px;
}
.explain-reason {
    background: #1e2535;
    border-left: 3px solid #f59e0b;
    border-radius: 6px;
    padding: 10px 14px;
    margin: 8px 0;
    font-size: 0.9rem;
    color: #cbd5e1;
}
.advice-box {
    background: #1a2540;
    border: 1px solid #3b82f6;
    border-radius: 10px;
    padding: 14px 18px;
    margin-top: 12px;
    font-size: 0.9rem;
    color: #93c5fd;
}

/* ── Highlighted text box ── */
.sms-preview {
    background: #1e2535;
    border: 1px solid #2a3a5c;
    border-radius: 10px;
    padding: 16px 18px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.88rem;
    line-height: 1.7;
    color: #cbd5e1;
    word-break: break-word;
}

/* ── Pattern badge ── */
.badge {
    display: inline-block;
    border-radius: 99px;
    padding: 3px 10px;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 2px;
}
.badge-urgency      { background: #7c3aed30; color: #a78bfa; border: 1px solid #7c3aed; }
.badge-financial    { background: #0369a130; color: #38bdf8; border: 1px solid #0369a1; }
.badge-reward       { background: #b4530030; color: #fb923c; border: 1px solid #b45309; }
.badge-personal_info{ background: #b9183130; color: #f87171; border: 1px solid #b91832; }

/* ── Stat card in sidebar ── */
.stat-card {
    background: #1e2535;
    border-radius: 10px;
    padding: 14px;
    margin: 8px 0;
    border: 1px solid #2a3a5c;
    text-align: center;
}
.stat-num { font-size: 1.6rem; font-weight: 700; color: #60a5fa; }
.stat-lbl { font-size: 0.78rem; color: #64748b; }

/* ── Button ── */
div.stButton > button {
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 32px;
    font-size: 1rem;
    font-weight: 600;
    width: 100%;
    cursor: pointer;
    transition: opacity 0.2s;
}
div.stButton > button:hover { opacity: 0.88; }

/* ── Textarea ── */
textarea {
    background: #1e2535 !important;
    color: #e2e8f0 !important;
    border: 1px solid #2a3a5c !important;
    border-radius: 10px !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

/* ── Expander ── */
details { border: 1px solid #2a3a5c !important; border-radius: 10px !important; }
summary { color: #94a3b8 !important; }

/* ── Risk colours ── */
.risk-high   { color: #ef4444; }
.risk-medium { color: #f59e0b; }
.risk-low    { color: #22c55e; }
</style>
""", unsafe_allow_html=True)


# ─── Load Models ──────────────────────────────────────────────────────────────

MODEL_DIR = os.path.join(ROOT, 'model')

@st.cache_resource(show_spinner="Loading AI models …")
def load_models():
    """Load all trained model artifacts from disk."""
    def _load(fname):
        path = os.path.join(MODEL_DIR, fname)
        if not os.path.exists(path):
            return None
        with open(path, 'rb') as f:
            return pickle.load(f)

    return {
        'model':           _load('model.pkl'),
        'vectorizer':      _load('vectorizer.pkl'),
        'scam_type_model': _load('scam_type_model.pkl'),
        'scam_type_vec':   _load('scam_type_vec.pkl'),
        'risk_model':      _load('risk_model.pkl'),
        'risk_vec':        _load('risk_vec.pkl'),
        'le_label':        _load('le_label.pkl'),
        'le_scam_type':    _load('le_scam_type.pkl'),
        'le_risk':         _load('le_risk.pkl'),
    }


def models_ready(m: dict) -> bool:
    return all(v is not None for v in m.values())


# ─── Prediction Logic ─────────────────────────────────────────────────────────

def predict(text: str, m: dict) -> dict:
    """
    Run the full prediction pipeline on a raw SMS string.

    Returns dict with: label, scam_type, risk_level, confidence, proba
    """
    processed = preprocess(text)

    # Scam / Legit
    vec      = m['vectorizer'].transform([processed])
    proba    = m['model'].predict_proba(vec)[0]
    pred_idx = proba.argmax()
    label    = m['le_label'].inverse_transform([pred_idx])[0]
    confidence = float(proba[pred_idx])

    # Scam Type
    vec_st       = m['scam_type_vec'].transform([processed])
    st_idx       = m['scam_type_model'].predict(vec_st)[0]
    scam_type    = m['le_scam_type'].inverse_transform([st_idx])[0]

    # Risk Level
    vec_r      = m['risk_vec'].transform([processed])
    r_idx      = m['risk_model'].predict(vec_r)[0]
    risk_level = m['le_risk'].inverse_transform([r_idx])[0]

    # Override: if legit → scam_type = None, risk = Low
    if label == 'Legit':
        scam_type  = 'None'
        risk_level = 'Low'

    return {
        'label':      label,
        'scam_type':  scam_type,
        'risk_level': risk_level,
        'confidence': confidence,
        'proba':      proba,
    }


# ─── UI Helpers ───────────────────────────────────────────────────────────────

RISK_EMOJI = {'High': '🔴', 'Medium': '🟡', 'Low': '🟢'}
RISK_CLASS = {'High': 'risk-high', 'Medium': 'risk-medium', 'Low': 'risk-low'}

SCAM_TYPE_EMOJI = {
    'Banking': '🏦', 'OTP': '🔐', 'Lottery': '🎰',
    'Loan': '💸', 'Promotion': '🎁', 'None': '✅',
}

BADGE_LABELS = {
    'urgency':      ('⏰ Urgency',       'badge-urgency'),
    'financial':    ('💳 Financial',     'badge-financial'),
    'reward':       ('🎁 Reward',        'badge-reward'),
    'personal_info':('🔑 Personal Info', 'badge-personal_info'),
}

EXAMPLES = {
    "Banking Scam (English)":
        "URGENT: Your bank account will be blocked. Verify your details immediately at http://fake-link.com",
    "Lottery Scam (Roman Nepali)":
        "tapai le lottery jitnu bhayo Rs. 10 lakh! aile nai call garnus 9800000001.",
    "OTP Scam (Nepali)":
        "तपाईंको OTP अरूलाई दिनुहोस् नत्र खाता बन्द हुनेछ। 9800098765 मा call गर्नुहोस्।",
    "Loan Scam (English)":
        "Get a personal loan of Rs. 5 lakh instantly. No documents needed. Call now!",
    "Legitimate Message":
        "Your OTP for login is 482910. Do not share this with anyone.",
    "Legitimate (Nepali)":
        "तपाईंको पार्सल dispatch भयो। 3-5 दिनमा पुग्नेछ।",
}


def render_confidence_bar(confidence: float, is_scam: bool):
    color = '#ef4444' if is_scam else '#22c55e'
    pct   = int(confidence * 100)
    st.markdown(f"""
    <div style="margin-top:4px;">
        <span style="font-size:0.82rem;color:#64748b;">Confidence</span>
        <span style="float:right;font-size:0.82rem;color:#e2e8f0;font-weight:600;">{pct}%</span>
        <div class="conf-bar-bg">
            <div class="conf-bar-fill" style="width:{pct}%;background:{color};"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:16px 0 8px;">
        <div style="font-size:2.5rem;">🛡️</div>
        <div style="font-size:1.1rem;font-weight:700;color:#60a5fa;">SMS Scam Detector</div>
        <div style="font-size:0.75rem;color:#475569;">Nepal | Thesis Project</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### 📋 Example Messages")
    st.caption("Click to load a sample SMS:")
    selected_example = st.selectbox(
        "Select example", list(EXAMPLES.keys()), label_visibility='collapsed')

    st.divider()

    st.markdown("### 🌍 Supported Languages")
    for lang, flag in [("English", "🇬🇧"), ("Nepali Unicode", "🇳🇵"), ("Roman Nepali", "📝")]:
        st.markdown(f"{flag} **{lang}**")

    st.divider()

    st.markdown("### ⚠️ Scam Types Detected")
    for t, e in SCAM_TYPE_EMOJI.items():
        if t != 'None':
            st.markdown(f"{e} {t}")

    st.divider()
    st.markdown("""
    <div style="font-size:0.73rem;color:#475569;line-height:1.6;">
    <strong style="color:#64748b;">Thesis Project</strong><br>
    AI-Based Multilingual SMS Scam Detection System for Nepal<br><br>
    Uses TF-IDF + ML classifiers (Naive Bayes / Logistic Regression)
    with Explainable AI pattern analysis.
    </div>
    """, unsafe_allow_html=True)


# ─── Main Content ─────────────────────────────────────────────────────────────

st.markdown("""
<div class="header-card">
    <p class="header-title">🛡️ AI-Based Multilingual SMS Scam Detector</p>
    <p class="header-sub">
        Detects SMS scams in <strong>English</strong>, <strong>Nepali</strong>, and <strong>Roman Nepali</strong> &nbsp;|&nbsp;
        Classifies scam type &amp; risk level &nbsp;|&nbsp; Provides explainable AI insights
    </p>
</div>
""", unsafe_allow_html=True)

# ── Load models (with helpful error if not trained) ───────────────────────────
models = load_models()

if not models_ready(models):
    st.error(
        "⚠️ Trained models not found. Please run the training script first:\n\n"
        "```bash\ncd sms-scam-detector\npython model/train_model.py\n```",
        icon="🚨"
    )
    st.stop()

# ── Input Section ─────────────────────────────────────────────────────────────

col_input, col_info = st.columns([3, 1], gap="large")

with col_input:
    st.markdown("#### 📱 Enter SMS Message")

    # Pre-fill from sidebar example
    default_text = EXAMPLES.get(selected_example, "")
    user_input = st.text_area(
        "SMS text",
        value=default_text,
        height=130,
        placeholder="Type or paste an SMS here — English, Nepali, or Roman Nepali …",
        label_visibility='collapsed',
    )

    detect_btn = st.button("🔍 Analyse Message", use_container_width=True)

with col_info:
    st.markdown("#### 📊 Dataset Stats")
    st.markdown("""
    <div class="stat-card"><div class="stat-num">100</div><div class="stat-lbl">Training Samples</div></div>
    <div class="stat-card"><div class="stat-num">3</div><div class="stat-lbl">Languages</div></div>
    <div class="stat-card"><div class="stat-num">6</div><div class="stat-lbl">Scam Categories</div></div>
    <div class="stat-card"><div class="stat-num">2</div><div class="stat-lbl">ML Models Compared</div></div>
    """, unsafe_allow_html=True)

# ─── Analysis Output ──────────────────────────────────────────────────────────

if detect_btn:
    text = (user_input or "").strip()
    if not text:
        st.warning("⚠️ Please enter an SMS message to analyse.", icon="✍️")
    else:
        with st.spinner("Analysing message …"):
            result     = predict(text, models)
            suspicious = find_suspicious_keywords(text)
            explanation = build_explanation(
                result['label'], result['scam_type'], result['risk_level'],
                suspicious, result['confidence']
            )
            highlighted = highlight_keywords(text, suspicious)

        st.markdown("---")
        st.markdown("### 🔎 Analysis Result")

        # ── Result card ─────────────────────────────────────────────────────
        is_scam    = result['label'] == 'Scam'
        card_class = 'scam-card' if is_scam else 'legit-card'
        lbl_class  = 'scam-label' if is_scam else 'legit-label'
        label_icon = '⚠️ SCAM DETECTED' if is_scam else '✅ LEGITIMATE'
        risk_cls   = RISK_CLASS.get(result['risk_level'], '')
        scam_emoji = SCAM_TYPE_EMOJI.get(result['scam_type'], '❓')
        risk_emoji = RISK_EMOJI.get(result['risk_level'], '⚪')

        st.markdown(f"""
        <div class="result-card {card_class}">
            <div class="result-label {lbl_class}">{label_icon}</div>
            <div class="metric-row">
                <div class="chip">
                    <strong>{scam_emoji} {result['scam_type']}</strong>
                    Scam Type
                </div>
                <div class="chip">
                    <strong class="{risk_cls}">{risk_emoji} {result['risk_level']}</strong>
                    Risk Level
                </div>
                <div class="chip">
                    <strong>{int(result['confidence']*100)}%</strong>
                    Confidence
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        render_confidence_bar(result['confidence'], is_scam)

        # ── Suspicious keyword badges ────────────────────────────────────────
        any_badges = any(len(v) > 0 for v in suspicious.values())
        if any_badges:
            st.markdown("#### 🏷️ Detected Patterns")
            badges_html = ""
            for cat, (label_text, badge_cls) in BADGE_LABELS.items():
                for kw in suspicious[cat]:
                    badges_html += f'<span class="badge {badge_cls}">{label_text}: {kw}</span> '
            st.markdown(badges_html, unsafe_allow_html=True)

        # ── Highlighted SMS preview ──────────────────────────────────────────
        st.markdown("#### 💬 Message Preview")
        st.markdown(f'<div class="sms-preview">{highlighted}</div>', unsafe_allow_html=True)

        # ── Explanation section ──────────────────────────────────────────────
        with st.expander("🧠 Detailed Explanation (Explainable AI)", expanded=is_scam):
            st.markdown(f'<div class="explain-box">', unsafe_allow_html=True)

            st.markdown(f"**Summary:** {explanation['summary']}")

            if explanation['reasons']:
                st.markdown("**Why this prediction?**")
                for r in explanation['reasons']:
                    st.markdown(f'<div class="explain-reason">• {r}</div>',
                                unsafe_allow_html=True)

            # Pattern count bar chart
            counts = explanation['pattern_counts']
            total  = sum(counts.values())
            if total > 0:
                st.markdown("**Pattern Intensity:**")
                for cat, cnt in counts.items():
                    if cnt > 0:
                        label_text = BADGE_LABELS[cat][0]
                        pct = int(cnt / max(total, 1) * 100)
                        st.markdown(
                            f'<small style="color:#64748b;">{label_text}</small>'
                            f'<div class="conf-bar-bg" style="margin:3px 0 10px;">'
                            f'<div class="conf-bar-fill" style="width:{pct}%;'
                            f'background:#7c3aed;"></div></div>',
                            unsafe_allow_html=True
                        )

            st.markdown(f'<div class="advice-box">{explanation["advice"]}</div>',
                        unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── Raw probability breakdown ────────────────────────────────────────
        with st.expander("📈 Model Probability Breakdown"):
            classes = models['le_label'].classes_
            prob_data = {cls: float(p) for cls, p in zip(classes, result['proba'])}
            for cls, p in prob_data.items():
                color = '#ef4444' if cls == 'Scam' else '#22c55e'
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:12px;margin:6px 0;">'
                    f'<span style="min-width:70px;color:#94a3b8;font-size:0.85rem;">{cls}</span>'
                    f'<div class="conf-bar-bg" style="flex:1;">'
                    f'<div class="conf-bar-fill" style="width:{int(p*100)}%;background:{color};"></div></div>'
                    f'<span style="min-width:44px;text-align:right;color:#e2e8f0;font-size:0.85rem;font-weight:600;">{p:.2%}</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center;font-size:0.8rem;color:#374151;padding:8px 0;">
    🛡️ AI-Based Multilingual SMS Scam Detection System for Nepal &nbsp;|&nbsp;
    Final Year Cybersecurity Thesis Project &nbsp;|&nbsp;
    Built with Python · scikit-learn · Streamlit
</div>
""", unsafe_allow_html=True)
