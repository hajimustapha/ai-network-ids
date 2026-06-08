# AI-Based Network Intrusion Detection System

A final-year cybersecurity project that uses a **Random Forest** model trained on the
**NSL-KDD** dataset to classify network connections as **Normal** or **Attack**.

---

## Project Structure

```
ai_ids_project/
├── app.py                   # Flask application entry point
├── evaluate_model.py        # Standalone confusion matrix / evaluation script
├── requirements.txt
├── model/                   # Pre-trained artefacts (not included in repo)
│   ├── ids_model.pkl
│   ├── scaler.pkl
│   ├── encoders.pkl
│   ├── feature_names.pkl
│   └── model_comparison.csv
├── uploads/                 # Temporary CSV uploads (auto-created)
├── evaluation_output/       # evaluate_model.py writes here
├── utils/
│   ├── prediction.py        # IDSPredictor class
│   ├── data_loader.py       # CSV helpers
│   └── demo_samples.py      # Hard-coded NSL-KDD samples for demo
├── templates/               # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   ├── predict.html
│   ├── upload.html
│   ├── result.html
│   └── about.html
└── static/
    ├── css/style.css
    └── js/script.js
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Place model artefacts

Copy your trained artefacts into the `model/` folder:

```
model/ids_model.pkl
model/scaler.pkl
model/encoders.pkl
model/feature_names.pkl
model/model_comparison.csv   (optional, shown on home page)
```

### 3. Run the application

```bash
python app.py
```

Then open **http://localhost:5000** in your browser.

---

## Testing Modes

| Mode | How |
|------|-----|
| **Single record** | Navigate to *Analyse* → fill the form → click *Analyse Connection* |
| **Demo samples**  | Click **Load Normal Sample** or **Load Attack Sample** to auto-fill |
| **CSV batch**     | Navigate to *Batch Upload* → upload a KDDTest+ CSV file |

---

## Evaluation Script

Generate a confusion matrix, ROC curve, and classification report:

```bash
python evaluate_model.py --test_csv path/to/KDDTest+.csv
```

Results are saved to `evaluation_output/`:
- `confusion_matrix.png`
- `roc_curve.png`
- `classification_report.txt`

---

## Dataset

**NSL-KDD** — a refined version of the KDD Cup 1999 dataset.
- 41 features per connection
- Binary labels: `0 = normal`, `1 = attack`
- Attack categories: DoS, Probe, R2L, U2R

---

## Tech Stack

- **Backend**: Python 3 · Flask
- **ML**: scikit-learn (Random Forest)
- **Data**: pandas · NumPy
- **Frontend**: Bootstrap 5 · Chart.js
- **Fonts**: Rajdhani · Share Tech Mono · Inter

---

*Final-Year Cybersecurity Project — NSL-KDD · Random Forest Classifier*
