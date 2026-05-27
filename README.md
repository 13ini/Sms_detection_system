# 🛡️ AI-Based Multilingual SMS Scam Detection System for Nepal

**Final Year Cybersecurity Thesis Project**

A production-ready, thesis-level machine learning system that detects SMS scams in **English**, **Nepali Unicode**, and **Roman Nepali** — complete with scam classification, risk prediction, explainable AI, and a modern web interface.

---

## 📌 Features

| Feature | Details |
|---|---|
| 🌍 **Multilingual** | English, Nepali (Unicode), Roman Nepali |
| 🤖 **ML Models** | Naive Bayes + Logistic Regression (auto-selects best) |
| 🏷️ **Classification** | Scam/Legit · Scam Type (Banking/OTP/Lottery/Loan/Promotion) · Risk Level |
| 📊 **Confidence Score** | Prediction probability displayed in real time |
| 🧠 **Explainable AI** | Keyword highlighting + pattern detection + human-readable explanation |
| 📈 **Model Evaluation** | Accuracy, Precision, Recall, F1-Score, Confusion Matrix |
| 🖥️ **Web App** | Modern dark-theme Streamlit UI |

---

## 📂 Project Structure

```
sms-scam-detector/
│
├── app.py                          # Streamlit web application
│
├── model/
│   ├── train_model.py              # Full training pipeline
│   ├── model.pkl                   # Scam/Legit classifier (auto-generated)
│   ├── vectorizer.pkl              # TF-IDF vectorizer for scam detection
│   ├── scam_type_model.pkl         # Scam type classifier
│   ├── scam_type_vec.pkl           # TF-IDF vectorizer for scam type
│   ├── risk_model.pkl              # Risk level classifier
│   ├── risk_vec.pkl                # TF-IDF vectorizer for risk
│   ├── le_label.pkl                # Label encoder (Scam/Legit)
│   ├── le_scam_type.pkl            # Label encoder (scam types)
│   ├── le_risk.pkl                 # Label encoder (risk levels)
│   └── confusion_matrix_*.png      # Auto-generated confusion matrix plots
│
├── data/
│   └── sms_dataset.csv             # 100-sample multilingual dataset
│
├── utils/
│   ├── preprocessing.py            # Text cleaning, tokenization, stopword removal
│   └── explain.py                  # Keyword detection + explanation generation
│
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Clone / Download the project

```bash
cd sms-scam-detector
```

### 2. (Recommended) Create a virtual environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🚀 Running the System

### Step 1 — Train the models

```bash
python model/train_model.py
```

This will:
- Load and preprocess the multilingual dataset
- Train Naive Bayes and Logistic Regression for 3 tasks
- Select the best model automatically (highest F1-score)
- Print accuracy, precision, recall, F1 for each model
- Save confusion matrix plots in `model/`
- Save all trained models as `.pkl` files

### Step 2 — Launch the web application

```bash
streamlit run app.py
```

Then open your browser at: **http://localhost:8501**

---

## 🧠 System Workflow

```
Raw SMS Input
     │
     ▼
Text Preprocessing
 (clean, lowercase Latin, preserve Nepali Unicode, remove noise)
     │
     ▼
TF-IDF Vectorization  (unigrams + bigrams, 10,000 features)
     │
     ├──► Scam / Legit Classifier    → Label + Confidence %
     ├──► Scam Type Classifier       → Banking / OTP / Lottery / Loan / Promotion
     └──► Risk Level Classifier      → High / Medium / Low
     │
     ▼
Explainable AI Module
 (keyword detection: urgency, financial, reward, personal info)
     │
     ▼
Web UI Output
 (result card, highlighted SMS, pattern badges, explanation, probability chart)
```

---

## 📊 Model Evaluation

The training script prints a detailed comparison for each of the 3 tasks:

```
============================================================
  TRAINING: Scam Detection
============================================================

  Model                    Accuracy          Precision         Recall            F1-Score
  --------------------------------------------------------------------------------------------------------
  Naive Bayes              0.9000            0.8889            0.9412            0.9143
  Logistic Regression      0.9500            0.9375            1.0000            0.9677

  ✅ Best model: Logistic Regression  (F1=0.9677)
```

Confusion matrix images are saved to `model/confusion_matrix_*.png`.

---

## 🌍 Multilingual Design

| Aspect | Approach |
|---|---|
| Nepali Unicode | Characters in `\u0900–\u097F` range preserved exactly |
| Roman Nepali | Treated as Latin; custom stopwords for common Nepali particles |
| English | Lowercased; English stopwords removed |
| TF-IDF | Works on all three scripts simultaneously without separator tricks |

---

## ⚠️ Scam Categories

| Type | Examples |
|---|---|
| **Banking** | Account block, KYC update, suspicious transaction |
| **OTP** | Share OTP to verify, prevent suspension |
| **Lottery** | You won Rs. X lakh, claim your prize |
| **Loan** | Instant loan, no documents required |
| **Promotion** | Earn daily, double your money, free gift |
| **None** | Legitimate messages |

---

## 🔒 Safety Advice

- **Never share OTPs** with anyone, regardless of who asks.
- **Do not click** links from unknown SMS senders.
- **Report scam SMS** to Nepal Telecom or your bank.
- When in doubt, **call your bank directly** using the number on their official website.

---

## 📚 Technologies Used

- **Python 3.8+**
- **scikit-learn** — TF-IDF, Naive Bayes, Logistic Regression
- **pandas / numpy** — Data handling
- **Streamlit** — Web application framework
- **matplotlib** — Confusion matrix visualisation

---

## 👨‍💻 Author

*Final Year Cybersecurity Student — Thesis Project*
*AI-Based Multilingual SMS Scam Detection System for Nepal*
