# GlucoCare — Diabetes Prediction Website

This is a browser-based local website for the diabetes prediction project. It uses the saved Logistic Regression pipeline from the supplied project ZIP.

## Run on Windows

1. Extract the complete ZIP folder.
2. Install Python 3.11 or newer. During installation, enable **Add Python to PATH**.
3. Double-click `run_website.bat`.
4. The first launch creates a virtual environment and installs the packages. An internet connection is needed for this first installation.
5. Your browser opens at `http://127.0.0.1:5000`.
6. Keep the black command window open while using the website. Press `CTRL+C` in that window to stop it.

## Website features

- Dashboard with dataset summary and the notebook's recorded test accuracy.
- Single-patient prediction form.
- Editable multi-patient table.
- CSV upload for bulk predictions.
- Downloadable CSV prediction results.
- Dataset preview.
- Responsive layout for desktop, tablet and mobile.

## Model and data

The website loads:

- `model_files/Diabetes_Prediction_Model.joblib`
- `model_files/diabetes.csv`

The saved model is a scikit-learn Pipeline containing StandardScaler and LogisticRegression. The pipeline performs scaling itself, so the website passes the eight features in the original training order.

The test accuracy shown on the dashboard (70.78%) is the result recorded in the supplied Jupyter Notebook. It is not a guarantee of performance on new patients.

## CSV columns for bulk predictions

The CSV must contain these exact column names:

`Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age`

Extra columns are ignored. Missing values are not automatically filled in the website; provide complete numeric values for all eight features.

## Important limitation

This is an educational project demonstration, not a medical device or a diagnostic service. Predictions may be wrong and must not be used for treatment decisions. Any real-world or commercial deployment needs appropriate clinical validation, privacy/security safeguards, and regulatory review.

## Privacy

By default, the server binds to `127.0.0.1`, so the website is accessible only from this computer. Patient data submitted through the website is processed locally and is not sent to a hosted service by this application. Do not expose the server publicly without adding authentication, HTTPS, secure storage, and a privacy review.
