# Backend Setup & Connection Guide

## Overview
Your project now has a complete frontend-to-backend connection for spam detection:

1. **Frontend** (`index.html`, `Js/Main.js`, `output/output.html`)
   - User enters text and selects an algorithm
   - On submit, data is sent to the Flask backend
   - Result is displayed on the output page

2. **Backend** (`backend/app.py`)
   - Flask REST API that loads your trained model (`myModel5.pkl`)
   - Exposes `/api/predict` endpoint for spam/ham classification
   - Returns prediction and confidence score

## Setup Steps

### 1. Train the Model (First Time Only)
```powershell
cd backend
python spam6.py
```
This creates `myModel5.pkl` (the trained SVM model).

### 2. Install Python Dependencies
```powershell
cd backend
pip install -r requirements.txt
```

### 3. Start the Flask Server
```powershell
cd backend
python app.py
```
The server will run on `http://localhost:5000` with debug mode enabled.

You should see:
```
WARNING: This is a development server. Do not use it in production.
Running on http://0.0.0.0:5000
```

### 4. Open the Frontend
- Open `index.html` in your browser (or serve via a local HTTP server)
- Enter spam/ham text
- Select an algorithm (all use the same trained model currently)
- Click "Check"
- You'll be redirected to the output page showing the prediction

## API Endpoints

### POST /api/predict
Sends text for classification.

**Request:**
```json
{
  "text": "Your message here",
  "algorithm": "Algo-1"
}
```

**Response (Success):**
```json
{
  "text": "Your message here",
  "algorithm": "Algo-1",
  "prediction": "ham",
  "confidence": -0.1234,
  "status": "success"
}
```

**Response (Error):**
```json
{
  "error": "Text field is required",
  "status": "error"
}
```

### GET /api/health
Health check to verify the server and model are loaded.

**Response:**
```json
{
  "status": "ok",
  "model_loaded": true
}
```

## Troubleshooting

### Error: "Model not loaded"
- Run `python spam6.py` in the backend folder to train and save the model

### Error: "CORS error" or connection refused
- Ensure Flask server is running on `http://localhost:5000`
- Check firewall settings if running on a different machine

### Error: "Backend error" in browser
- Check the Flask terminal for detailed error messages
- Verify the model file exists at `backend/myModel5.pkl`

## Next Steps (Optional)
- Different algorithms: Modify `app.py` to load different models based on the `algorithm` parameter
- Batch predictions: Add an endpoint that accepts multiple texts
- Deploy: Move to a production WSGI server (Gunicorn, uWSGI) instead of Flask's development server
