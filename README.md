# Student Performance Analyzer

A beginner-friendly Flask web application that predicts a student's **math score** using the trained Decision Tree Regressor exported from the Google Colab notebook.

## Features

- Responsive dashboard UI.
- Displays the model's saved MAE, RMSE and R² evaluation metrics.
- Student input form for the five categorical features and two previous subject scores.
- Prediction endpoint (`POST /api/predict`) that traverses the exact decision-tree arrays in `model.json`.
- Input validation and performance category label.
- No pickle/joblib model loading.

## Project structure

```text
Student_Performance_Analyzer/
├── app.py
├── model.json
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Requirements

- Python 3.10 or newer recommended.
- Internet connection is only needed initially to install Flask. Google Fonts are optional styling and need internet to load.

## Run on Windows (PowerShell)

Open PowerShell in this project folder and run these commands one by one:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the same terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Install the dependency:

```powershell
python -m pip install -r requirements.txt
```

Start the website:

```powershell
python app.py
```

Open this address in your browser:

```text
http://127.0.0.1:5000
```

Keep the terminal window open while using the website. To stop the server, press `Ctrl + C`.

## Run on macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000`.

## API endpoints

- `GET /api/health` — checks whether the server is running.
- `GET /api/model-info` — returns model metadata and evaluation metrics.
- `POST /api/predict` — accepts JSON input and returns the predicted math score and category.

Example request body:

```json
{
  "gender": "female",
  "race/ethnicity": "group C",
  "parental level of education": "some college",
  "lunch": "standard",
  "test preparation course": "completed",
  "reading score": 75,
  "writing score": 80
}
```

## Model notes

- Target: `math score`
- Model: `DecisionTreeRegressor`
- Inputs: gender, race/ethnicity, parental level of education, lunch, test preparation course, reading score, writing score.
- The backend recreates the same one-hot encoded feature vector using the category names saved in `model.json`, then traverses the exported tree arrays.
- Score bands are project-defined: 0–49 Needs Improvement, 50–69 Average, 70–84 Good, 85–100 Excellent.
- MAE, RMSE and R² are loaded from the evaluation values saved with the exported model.

## Important

Predictions are estimates and should not be treated as guaranteed outcomes. This application does not include the original student CSV dataset, because the uploaded artifact for this build was `model.json`. The application does not fabricate student records or dataset charts.
