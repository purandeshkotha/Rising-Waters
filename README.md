# 🌊 Machine Learning Based Flood Prediction System

A production-quality web application that predicts flood likelihood from historical weather data using multiple ML algorithms, served through a responsive Flask interface.

## 🎥 Demo

▶️ [Watch Demo Video](https://drive.google.com/file/d/1gDkJT2GVzapV9IEyDIlLZA3xKZXDm2DA/view?usp=sharing)

---

## 📋 Project Overview

This system trains and compares four machine learning models on weather data, automatically selects the best-performing model, and exposes it through a Flask web application with a modern Bootstrap 5 UI, analytics dashboard, and prediction history.

---

## 🚀 Quick Start

```bash
# 1. Clone / navigate to project
cd FloodPredictionSystem

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate dataset
python generate_dataset.py

# 5. Train models (saves best model + scaler + charts)
python train_model.py

# 6. Run Flask app
python app.py
```

Open **http://localhost:5000** in your browser.

---

## 📁 Folder Structure

```
FloodPredictionSystem/
│
├── app.py                  # Flask application & routes
├── train_model.py          # Model training pipeline
├── predict.py              # Prediction helper
├── generate_dataset.py     # Synthetic dataset generator
├── config.py               # Centralised configuration
├── requirements.txt
├── README.md
│
├── dataset/
│   └── flood_dataset.csv   # 1500-row weather dataset
│
├── models/
│   ├── best_model.pkl      # Saved best ML model
│   └── scaler.pkl          # Saved StandardScaler
│
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── images/             # Generated charts
│
├── templates/
│   ├── layout.html         # Base template
│   ├── index.html          # Home page
│   ├── prediction.html     # Prediction form + result
│   ├── dashboard.html      # Analytics dashboard
│   └── about.html          # About page
│
├── utils/
│   ├── __init__.py
│   ├── preprocessing.py    # Data cleaning & scaling
│   └── evaluation.py       # Model metrics & comparison
│
└── notebooks/
    └── FloodPrediction.ipynb
```

---

## 📊 Dataset Features

| Feature | Description |
|---|---|
| AnnualRainfall | Total yearly precipitation (mm) |
| CloudVisibility | Fractional cloud cover (0–1) |
| JuneRainfall | June monthly rainfall (mm) |
| JulyRainfall | July monthly rainfall (mm) |
| AugustRainfall | August monthly rainfall (mm) |
| SeptemberRainfall | September monthly rainfall (mm) |
| Temperature | Ambient temperature (°C) |
| Humidity | Relative humidity (%) |
| **Flood** | **Target: 1 = Flood, 0 = No Flood** |

---

## 🤖 Algorithms Used

| Model | Description |
|---|---|
| Decision Tree | Fast, interpretable tree-based classifier |
| Random Forest | Ensemble of 100 trees (bagging) |
| KNN | K=5 nearest-neighbour classifier |
| XGBoost | Gradient boosting — typically best accuracy |

All models are evaluated on Accuracy, Precision, Recall, F1-Score, and ROC-AUC. The best model is automatically saved.

---

## 🌐 Application Pages

| Route | Description |
|---|---|
| `/` | Home — hero, stats, feature cards |
| `/prediction` | Input form + flood prediction result |
| `/dashboard` | KPI cards, charts, prediction history |
| `/about` | Project info, tech stack, workflow |
| `/api/predict` | JSON prediction API (POST) |
| `/api/history` | Last 50 predictions (GET) |
| `/api/stats` | Aggregate stats (GET) |
| `/api/download_report` | CSV download (GET) |

---

## 📸 Screenshots

### 🏠 Home
![Home Page 1](Screenshot/home1.png)
![Home Page 2](Screenshot/home2.png)

### 🔮 Prediction
![Predict](Screenshot/predict.png)

### 📊 Dashboard
![Dashboard 1](Screenshot/dashboard1.png)
![Dashboard 2](Screenshot/dashboard2.png)

### ℹ️ About
![About 1](Screenshot/about1.png)
![About 2](Screenshot/about2.png)

---

## 🔮 Future Scope

- Real-time weather API integration (OpenWeatherMap)
- LSTM / Deep Learning time-series model
- Geospatial flood risk mapping with Folium
- SMS / Email alert notifications
- Automated model retraining pipeline
- Docker containerisation

---

## 🛠 Tech Stack

Python · Flask · Scikit-learn · XGBoost · Pandas · NumPy · Matplotlib · Seaborn · Bootstrap 5 · Chart.js · SQLite · SQLAlchemy
