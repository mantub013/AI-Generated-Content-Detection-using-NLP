<div align="center">

# 🤖 AI-Generated Content Detection using NLP

### A Production-Grade Machine Learning Web Application

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.4+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

> Detects whether a document is **AI-Generated** or **Human-Written** with **96.44% accuracy**, powered by the HC3 dataset (85,000+ samples), NLP-based TF-IDF + Logistic Regression, and stylometric feature engineering.

</div>

---

## 📋 Table of Contents

1. [Project Overview](#-project-overview)
2. [Key Features](#-key-features)
3. [Technology Stack](#️-technology-stack)
4. [Project Structure](#-project-structure)
5. [Installation Guide](#-installation-guide)
6. [Model Architecture](#-model-architecture)
7. [API Endpoints](#-api-endpoints)
8. [Deployment](#️-deployment-on-render)
9. [Future Enhancements](#-future-enhancements)
10. [Author](#-author)
11. [License](#-license)

---

## 🎯 Project Overview

The **AI Content Detector** is a full-stack, production-ready ML application designed to analyze uploaded documents and classify each piece of text on a nuanced 4-point scale:

| Verdict | Description |
|---|---|
| ✅ **Human-like** | Natural, varied writing with human imperfections |
| 🔵 **Mixed / Likely Human** | Polished writing with strong human markers |
| 🟡 **Likely AI** | Structured, consistent, low-variance writing |
| 🔴 **Strong AI Pattern** | Highly formal, robotic sentence pacing |

The system goes far beyond simple keyword matching by measuring **Stylometric features** — the "fingerprint" of how text is written, not just what it says.

---

## ✨ Key Features

### 🧠 Intelligence
- **HC3 Dataset Training** — Trained on 85,000+ real-world Human vs ChatGPT samples
- **Stylometric Analysis** — Measures burstiness, capitalization randomness, typo frequency, and informality markers
- **Dynamic Contextual Bias** — Sentence-level thresholds adapt based on the document-level verdict, eliminating contradictory results
- **Nuanced 4-Level Output** — Avoids misleading binary classification

### 📁 File Support
- **PDF** — Extracts text from multi-page PDFs via `pdfplumber`
- **DOCX** — Processes Word documents via `python-docx`
- **TXT** — Handles plain text with automatic encoding detection

### 📊 Results Dashboard
- AI % and Human % with animated ring charts
- Interactive Sentence-Level analysis (Red = AI, Green = Human)
- Risk gauge meter with confidence level
- Text statistics (word count, sentence count, lexical diversity, burstiness score)

### 🎨 UI/UX
- Dark futuristic **glass-morphism** design
- Animated background with floating orbs
- Drag-and-drop file upload with live preview
- Step-by-step loading overlay

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Backend** | Python 3.11, Flask 3.0 | Web server & routing |
| **ML Core** | Scikit-learn (Pipeline, FeatureUnion) | Model training & prediction |
| **Vectoriser** | TF-IDF (10k features, bigrams) | Text feature extraction |
| **Classifier** | Logistic Regression (C=1.0) | Binary classification |
| **Stylometrics** | Custom `StylometricExtractor` | Burstiness, informality, caps ratio |
| **Preprocessing** | NLTK Snowball Stemmer | Root-form tokenisation |
| **Dataset** | Hello-SimpleAI/HC3 (HuggingFace) | 85,431 labeled samples |
| **File Parsing** | pdfplumber, python-docx | Multi-format text extraction |
| **Frontend** | Bootstrap 5, Chart.js 4, ES6+ | UI components & data charts |
| **Deployment** | Render.com, Gunicorn | Production serving |

---

## 📁 Project Structure

```
ai-content-detector/
│
├── app.py                      # Flask application — routes, upload handler, API
│
├── model/
│   ├── predictor.py            # Document & sentence-level prediction logic
│   ├── train_model.py          # Advanced training pipeline (TF-IDF + Stylometrics)
│   ├── model.pkl               # Trained unified pipeline (96.44% accuracy)
│   └── metrics.json            # Live evaluation metrics
│
├── utils/
│   ├── preprocess.py           # TextCleaner, StylometricExtractor, NLTK stemming
│   ├── pdf_reader.py           # PDF text extraction
│   ├── docx_reader.py          # DOCX text extraction
│   └── txt_reader.py           # TXT reading with encoding detection
│
├── templates/
│   ├── index.html              # Upload page (drag-and-drop)
│   └── result.html             # Results dashboard
│
├── static/
│   ├── css/
│   │   ├── style.css           # Glass-morphism design system
│   │   └── result.css          # Results dashboard styles & animations
│   └── js/
│       ├── upload.js           # Drag-drop, preview, upload progress
│       └── result.js           # Chart.js, gauge meter, sentence highlights
│
├── dataset/
│   ├── download_hc3.py         # HC3 dataset downloader (HuggingFace)
│   └── add_messy_data.py       # Informal/human text injector
│
├── requirements.txt
├── runtime.txt                 # python-3.11.9
├── Procfile                    # gunicorn app:app
└── render.yaml                 # Render.com deployment configuration
```

---

## 🚀 Installation Guide

### Prerequisites
- Python 3.9 or newer
- pip package manager
- Git

### Step 1 — Clone the Repository
```bash
git clone https://github.com/mantub013/AI-Generated-Content-Detection-using-NLP.git
cd AI-Generated-Content-Detection-using-NLP
```

### Step 2 — Create a Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Run the Application
The trained model (`model.pkl`) is included in the repository. Simply start the server:
```bash
python app.py
```
Open **[http://localhost:5000](http://localhost:5000)** in your browser.

### (Optional) Retrain the Model on HC3
```bash
# Download the HC3 dataset (~85k samples)
python dataset/download_hc3.py

# Retrain with stylometric features
python model/train_model.py --data dataset/dataset_hc3.csv
```

---

## 🧠 Model Architecture

The model uses a **Scikit-learn Pipeline with FeatureUnion** that combines two parallel feature streams:

```
Raw Text Input
      │
      ├─── [Stream 1] TextCleaner → TF-IDF Vectorizer (10k features, bigrams)
      │
      └─── [Stream 2] StylometricExtractor → 5 numerical features:
                        ├── Burstiness (sentence length std dev)
                        ├── Caps Ratio (capitalization consistency)
                        ├── Informality Score (emojis, slang: bro/lol/btw)
                        ├── Typo Count (repeated chars, spacing errors)
                        └── Lexical Diversity (unique word ratio)
      │
      └─── Logistic Regression Classifier
```

### Dataset — Hello-SimpleAI/HC3
| Split | Samples | Label |
|---|---|---|
| Train | 68,361 | Human: 0 / AI: 1 |
| Test  | 17,091 | Human: 0 / AI: 1 |

### Evaluation Metrics (Actual)
| Metric | Human (Class 0) | AI (Class 1) | Overall |
|---|---|---|---|
| **Precision** | 0.97 | 0.96 | — |
| **Recall** | 0.98 | 0.93 | — |
| **F1-Score** | 0.97 | 0.94 | — |
| **Accuracy** | — | — | **96.44%** |

### Why Stylometric Features?
Standard TF-IDF detectors suffer from **"Formality Bias"** — they flag clean, polished writing as AI even when it's human-written. Stylometric features fix this:

- **High Burstiness** → Strong human indicator (humans mix short & long sentences)
- **Informality Markers** (emojis, slang) → Strong human indicator
- **Low Caps Ratio** + **Typos** → Strong human indicator
- **Zero Burstiness + Perfect Caps** → Strong AI indicator

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Upload page |
| `POST` | `/upload` | File upload → full results page |
| `GET` | `/api/status` | Model readiness check |
| `GET` | `/api/metrics` | Live training metrics (accuracy, sample counts) |

### `/api/status` — Example Response
```json
{
  "status": "ready",
  "model_loaded": true
}
```

### `/api/metrics` — Example Response
```json
{
  "accuracy": 0.9644,
  "train_samples": 68361,
  "test_samples": 17091
}
```

---

## ☁️ Deployment on Render

1. Push the project to a GitHub repository
2. Go to [render.com](https://render.com) → **New Web Service**
3. Connect your GitHub repository
4. Render auto-detects `render.yaml` — no manual configuration required
5. Click **Deploy** — the build installs all dependencies automatically

The live app will be at: `https://your-service-name.onrender.com`

> **Note:** The trained `model.pkl` is committed to the repository, so no retraining is needed on the server.

---

## 🔮 Future Enhancements

| Enhancement | Priority | Description |
|---|---|---|
| 🤗 **Transformer Model** | High | Fine-tune DistilBERT/RoBERTa for deeper semantic understanding |
| 🌐 **Browser Extension** | Medium | Chrome/Firefox plugin for real-time detection on any webpage |
| ⚡ **Real-Time Streaming** | Medium | WebSocket-based live analysis as the user types |
| 📡 **Public REST API** | Medium | Rate-limited API with JWT auth for third-party integrations |
| 🔍 **Perplexity Scoring** | High | Use GPT-2 perplexity as an additional feature layer |
| 👤 **Admin Dashboard** | Low | Usage analytics and model performance monitoring |
| 🌍 **Multi-language Support** | Low | Extend to French, Spanish, German |
| 📱 **Mobile App** | Low | React Native wrapper for iOS/Android |

---

## 👨‍💻 Author

<div align="center">

### Mahantesh Bubanale

**BSc / BTech Computer Science — Major Project**

This project demonstrates end-to-end ML engineering:
**Data Acquisition → Preprocessing → Feature Engineering → Model Training → Evaluation → Full-Stack Deployment**

*Built with Flask, Scikit-learn, and the HC3 Dataset from HuggingFace.*

</div>

---

## 📄 License

```
MIT License

Copyright (c) 2024 Mahantesh Bubanale

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<div align="center">
  <sub>AI-Generated Content Detection using NLP · Built with Flask + Scikit-learn · Developed by Mahantesh Bubanale</sub>
</div>
