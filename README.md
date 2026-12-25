# InternShield — AI-Powered Internship Scam Detector

InternShield is a machine learning-powered web application that analyzes internship and job offers for potentially fraudulent patterns. It combines TF-IDF-based text classification with an independent rule-based detection engine to identify warning signs and provide actionable safety recommendations.

**Live Demo:** https://internshield-snowy.vercel.app/

**Backend API:** https://internshield-egch.onrender.com

**API Documentation:** https://internshield-egch.onrender.com/docs

---

## Screenshots

### Application Interface

![InternShield landing page](docs/screenshots/internshield-home.png)

### Offer Analysis — High Risk

![InternShield high-risk analysis result](docs/screenshots/internshield-analysis.png)

### REST API — Swagger Documentation

![InternShield Swagger API documentation](docs/screenshots/internshield-api-docs.png)

---

## Overview

Internship and job seekers can encounter fraudulent recruitment offers involving upfront payments, suspicious selection processes, misleading guarantees, and requests for sensitive information.

InternShield provides an additional layer of scrutiny by analyzing submitted offer text and highlighting potential warning signs.

Users receive:

- An overall risk assessment.
- Machine learning fraud probability and classification threshold.
- Detected warning indicators.
- An explanation of the assessment.
- Recommended next steps.

## Features

- **Machine Learning Classification:** TF-IDF text feature extraction with Logistic Regression.
- **Rule-Based Detection:** Regex-based checks for suspicious payment requests, credential requests, urgency, and misleading recruitment claims.
- **Combined Risk Assessment:** Integrates ML predictions and rule-based indicators.
- **Actionable Recommendations:** Provides guidance based on the identified risk category.
- **REST API:** FastAPI backend with input validation and health monitoring.
- **Web Interface:** React-based frontend for submitting and analyzing offers.

## Architecture

The application uses two independent detection paths. Their outputs are combined to produce the final risk assessment.

```text
                    User
                      |
                      v
              React + Vite Frontend
                      |
                      | POST /analyze
                      v
                 FastAPI Backend
                      |
              +-------+-------+
              |               |
              v               v
        ML Detection     Rule-Based Checks
              |               |
              v               v
        TF-IDF + LR     Regex Indicators
              |               |
              +-------+-------+
                      |
                      v
             Combined Risk Assessment
                      |
                      v
          Results and Recommendations
```

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React 19, Vite, JavaScript |
| UI Icons | Lucide React |
| Backend | Python, FastAPI, Pydantic |
| Machine Learning | Scikit-learn, TF-IDF, Logistic Regression |
| Rule Engine | Python Regex |
| Model Persistence | Joblib |
| Deployment | Vercel, Render |

## Machine Learning Approach

### Dataset

The model uses the Kaggle Fake Job Posting Detection dataset.

The supplied training CSV contains 12,000 job postings:

| Class | Records |
|---|---:|
| Genuine | 11,411 |
| Fraudulent | 589 |
| Total | 12,000 |

The model uses five text fields:

- Job title
- Company profile
- Job description
- Requirements
- Benefits

Missing text values are replaced with empty strings, and the fields are concatenated into a single text document.

### Model Pipeline

The selected InternShield V1 pipeline consists of:

**1. TF-IDF Vectorization**

- Maximum features: 100,000
- N-gram range: (1, 2)
- Minimum document frequency: 2
- Sublinear term frequency scaling
- Unicode accent stripping

**2. Logistic Regression**

- Class weighting: balanced
- Solver: liblinear
- Maximum iterations: 1,000
- Random state: 42

### Training and Evaluation

The training dataset is divided into three stratified subsets:

| Split | Percentage | Records |
|---|---:|---:|
| Training | 70% | 8,400 |
| Threshold tuning | 15% | 1,800 |
| Final holdout | 15% | 1,800 |

The classification threshold is selected using the tuning split by maximising the F1-score. Final performance is evaluated separately on the holdout split.

### Holdout Performance

| Metric | Result |
|---|---:|
| Accuracy | 98.39% |
| Fraud Precision | 81.72% |
| Fraud Recall | 86.36% |
| Fraud F1-score | 83.98% |
| Average Precision | 91.75% |
| ROC-AUC | 98.83% |

The selected classification threshold is approximately **52.45%**.

These results describe performance on a held-out portion of the supplied dataset. They should not be interpreted as guaranteed performance on individual internship offers.

## Rule-Based Detection

In addition to machine learning, InternShield uses independent regex-based checks to identify predefined warning signs.

Current checks include:

- Upfront registration, security, processing, or training fees.
- Requests for OTPs, passwords, UPI PINs, or login credentials.
- Requests for financial information.
- Urgent response pressure.
- Selection without an interview.
- Potentially misleading placement or internship guarantees.
- Potentially misleading earnings claims.

### Risk Classification

| Category | Conditions |
|---|---|
| High Risk | Upfront payment or sensitive authentication information detected |
| Suspicious | Suspicious recruitment indicators or ML classification flag |
| Needs Verification | No configured high-risk or suspicious indicators detected |

Rule-based indicators and ML predictions are separate signals. The final risk category combines them according to the application's classification logic.

## API Endpoints

The backend exposes the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend status |
| GET | `/health` | Backend and model health check |
| POST | `/analyze` | Analyze submitted offer text |

### Example Request

```json
{
  "offer_text": "Your internship offer details go here..."
}
```

### Example Production Response

The following example comes from a successful request to the deployed API using a test offer containing an upfront payment request, urgency, and selection without an interview.

```json
{
  "risk_category": "high_risk",
  "model_status": "Active",
  "ml_prediction": 0,
  "model_confidence_percent": 80.37,
  "ml_fraud_probability_percent": 19.63,
  "ml_threshold_percent": 52.45,
  "ml_flagged": false,
  "indicators": [
    "Upfront payment requested",
    "Urgent response pressure",
    "Selection without an interview"
  ],
  "explanation": "Serious warning signs detected by rule-based checks. The offer requests upfront payment or sensitive authentication information. Do not proceed until independently verified.",
  "next_steps": [
    "Do not pay any upfront internship fee.",
    "Never share OTPs, passwords or UPI PINs.",
    "Verify the recruiter through official company channels.",
    "Contact your college placement cell."
  ],
  "disclaimer": "InternShield is a prototype trained on a job-posting dataset and uses heuristic rule-based checks. It was evaluated on a held-out portion of the dataset, but individual internship offer results may differ. The risk category is not proof of fraud or legitimacy. Always verify independently."
}
```

**Understanding this result:** The ML model predicted the genuine class (`ml_prediction: 0`) and did not flag the offer because its fraud probability was below the selected threshold. However, the independent rule engine detected an upfront payment request and other warning signs. The combined assessment therefore classified the offer as `high_risk`.

Interactive API documentation is available at `/docs` on the deployed backend.

## Project Structure

```text
internshield/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── detector.py
│   ├── rules.py
│   ├── train_model.py
│   ├── train_model_v2_experiment.py
│   ├── check_model.py
│   └── internshield_model.joblib
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── .env.example
│   ├── package.json
│   └── vite.config.js
│
├── docs/
│   └── screenshots/
│       ├── internshield-home.png
│       ├── internshield-analysis.png
│       └── internshield-api-docs.png
│
├── requirements.txt
├── requirements-training.txt
├── .gitignore
└── README.md
```

The training dataset is not included in the repository.

## Running Locally

### Prerequisites

- Python with support for the pinned project dependencies.
- Node.js and npm.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/sambit139/internshield.git
cd internshield
```

### 2. Set up the Python environment

```powershell
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Start the backend

From the repository root:

```powershell
uvicorn backend.main:app --reload
```

The backend will be available at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 4. Configure the frontend

Open a second terminal and navigate to the frontend directory:

```powershell
cd frontend
```

Create a local environment file using the example:

```powershell
Copy-Item .env.example .env
```

Install dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

The frontend will be available at:

`http://localhost:5173`

The local environment configuration points the frontend to the local FastAPI backend.

### 5. Build the frontend

```powershell
npm run build
```

## Training the Model

The training dataset is excluded from Git because of its size.

Place the supplied training CSV at:

`data/job_postings_train.csv`

Install the training dependencies:

```powershell
pip install -r requirements-training.txt
```

From the repository root, run:

```powershell
python -m backend.train_model
```

The training script:

1. Loads and preprocesses the job-posting dataset.
2. Creates stratified training, tuning, and holdout splits.
3. Trains the TF-IDF and Logistic Regression pipeline.
4. Selects a classification threshold using the tuning split.
5. Evaluates the model on the separate holdout split.
6. Saves the model and selected threshold to `backend/internshield_model.joblib`.

## Deployment

InternShield uses separate frontend and backend deployments.

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render |

The frontend uses the `VITE_API_BASE_URL` environment variable to identify the backend API.

For production deployment, configure it to point to the deployed backend URL.

The backend CORS configuration allows the deployed frontend origin and local development origins.

## Limitations

- The model is trained on job-posting data, not a dedicated dataset of individual internship offer messages.
- Real-world internship messages may differ significantly from the training data.
- Rule-based checks rely on predefined text patterns and may miss unfamiliar scam techniques.
- Legitimate offers can contain unusual wording, while fraudulent offers may avoid known warning signs.
- The risk classification is advisory and is not proof that an opportunity is fraudulent or legitimate.
- Independent verification remains necessary.

## Future Improvements

- Expand training data with representative internship-specific offers.
- Improve rule coverage and reduce false positives.
- Evaluate performance on an independent real-world dataset.
- Add automated testing for API endpoints and detection rules.
- Improve monitoring and model evaluation after deployment.

## Disclaimer

InternShield is an educational prototype intended to help users identify potentially suspicious recruitment offers. It does not guarantee fraud detection or replace independent verification.

Never pay an unverified recruiter or share OTPs, passwords, UPI PINs, or other sensitive authentication information.

---

**Developed by [Sambit Sarkar](https://github.com/sambit139)**

*Computer Engineering Student | Machine Learning & Full-Stack Development*