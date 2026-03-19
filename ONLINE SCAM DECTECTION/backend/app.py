-"""
Flask app to serve spam detection predictions.
Loads the trained model and exposes a REST API.
"""
import os
import joblib
import pandas as pd
import threading
import traceback
import math
from flask import Flask, request, jsonify
try:
    from flask_cors import CORS
except Exception:
    # If flask_cors is not installed, provide a no-op CORS so the file
    # doesn't fail to import in environments without the package.
    def CORS(app, **kwargs):
        print('flask_cors not available; CORS disabled')
        return None

# ML libs for training if model is missing
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC

app = Flask(__name__)
# Apply CORS if available (no-op if flask_cors missing)
CORS(app)

# Ensure the API is reachable from any origin even if flask_cors isn't available,
# and to support being called from file:// or from a different host/port.
@app.after_request
def add_cors_headers(response):
    response.headers.setdefault('Access-Control-Allow-Origin', '*')
    response.headers.setdefault('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.setdefault('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

# Load the trained model
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'myModel5.pkl')
DATA_PATH = os.path.join(os.path.dirname(__file__), 'spam.tsv')


def train_and_save_model():
    """Train a model from `spam.tsv` and save it to MODEL_PATH."""
    if not os.path.exists(DATA_PATH):
        print(f"Data file not found at {DATA_PATH}; cannot train model.")
        return None

    try:
        print('Training model from', DATA_PATH)
        df = pd.read_csv(DATA_PATH, sep='\t')
        hamDf = df[df['label'] == 'ham']
        spamDf = df[df['label'] == 'spam']
        # balance classes if needed
        if len(hamDf) > len(spamDf):
            hamDf = hamDf.sample(spamDf.shape[0])
        elif len(spamDf) > len(hamDf):
            spamDf = spamDf.sample(hamDf.shape[0])

        finalDF = pd.concat([hamDf, spamDf], ignore_index=True)

        # Enable probability estimates so we can return a confidence value
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer()),
            ('model', SVC(C=1000, gamma='auto', probability=True))
        ])

        pipeline.fit(finalDF['message'], finalDF['label'])
        joblib.dump(pipeline, MODEL_PATH)
        print(f'Model trained and saved to {MODEL_PATH}')
        return pipeline
    except Exception as e:
        print('Error training model:')
        traceback.print_exc()
        return None


def load_or_train_model():
    """Attempt to load the model, train if not present."""
    global model
    global model_loading
    model_loading = True
    model = None
    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            print(f"Model loaded from {MODEL_PATH}")
            model_loading = False
            return
        except Exception as e:
            print('Failed to load existing model:')
            traceback.print_exc()

    # Train if loading failed or model does not exist
    model = train_and_save_model()
    if model is None:
        print('Model not available. Predictions will return an error until a model is trained.')
    model_loading = False


# Lock to protect synchronous training attempts
training_lock = threading.Lock()


# initialize model variable and loading flag
model = None
model_loading = False

# Note: model loading/training can be slow and may block server startup if executed
# at import time. We load/train in a background thread when running directly so
# the Flask app can start and return a healthy status while the model initializes.


@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Predict if the given text is spam or ham.
    Expected JSON: { "text": "message content", "algorithm": "Algo-1" }
    """
    # If model not loaded yet, attempt a synchronous train (once) to serve predictions.
    if model is None:
        if not model_loading:
            # try to acquire lock and train synchronously
            acquired = training_lock.acquire(blocking=False)
            if acquired:
                try:
                    print('No model loaded; training synchronously on first request...')
                    m = train_and_save_model()
                    if m is not None:
                        globals()['model'] = m
                finally:
                    training_lock.release()
        # if still no model, fall back to a safe heuristic
    if model is None:
        try:
            data = request.get_json()
        except Exception:
            data = {}
        text = (data.get('text') if isinstance(data, dict) else '') or ''
        text = text.strip()
        if not text:
            return jsonify({'error': 'Text field is required'}), 400

        # Simple keyword-based heuristic fallback when model unavailable
        heuristics = ['win', 'prize', 'free', 'click', 'urgent', 'claim', 'congratulations', 'call now', 'winner']
        lowered = text.lower()
        unsafe = any(k in lowered for k in heuristics)
        return jsonify({
            'text': text,
            'algorithm': 'heuristic',
            'prediction': 'unsafe' if unsafe else 'safe',
            'label': 'spam' if unsafe else 'ham',
            'confidence': 0.55 if unsafe else 0.45,
            'status': 'fallback'
        }), 200
    
    data = request.get_json()
    text = data.get('text', '').strip()
    algorithm = data.get('algorithm', 'Algo-1')

    if not text:
        return jsonify({'error': 'Text field is required'}), 400

    # Make prediction
    raw_pred = model.predict([text])[0]

    # Normalize prediction to 'safe'/'unsafe' while keeping original label
    label = raw_pred
    if isinstance(label, bytes):
        label = label.decode('utf-8')
    pred_label = 'unsafe' if str(label).lower() == 'spam' else 'safe'

    # Compute confidence between 0 and 1
    confidence = None
    if hasattr(model, 'predict_proba'):
        try:
            probs = model.predict_proba([text])[0]
            # find index of predicted class
            classes = list(model.classes_)
            idx = classes.index(raw_pred) if raw_pred in classes else None
            if idx is not None:
                confidence = float(probs[idx])
        except Exception:
            confidence = None
    elif hasattr(model, 'decision_function'):
        try:
            score = float(model.decision_function([text])[0])
            # Convert signed distance to 0-1 via sigmoid
            confidence = 1.0 / (1.0 + math.exp(-abs(score)))
        except Exception:
            confidence = None

    return jsonify({
        'text': text,
        'algorithm': algorithm,
        'prediction': pred_label,
        'label': label,
        'confidence': round(confidence, 4) if confidence is not None else None,
        'status': 'success'
    }), 200

    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        algorithm = data.get('algorithm', 'Algo-1')

        if not text:
            return jsonify({'error': 'Text field is required'}), 400

        # Make prediction
        prediction = model.predict([text])[0]
        probability = model.decision_function([text])[0] if hasattr(model, 'decision_function') else None

        return jsonify({
            'text': text,
            'algorithm': algorithm,
            'prediction': prediction,
            'confidence': float(probability) if probability is not None else None,
            'status': 'success'
        }), 200

    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    status = 'ok'
    return jsonify({'status': status, 'model_loaded': model is not None, 'model_loading': model_loading}), 200


@app.route('/api/demo', methods=['GET'])
def demo():
    """Return a canned demo prediction so frontend can test connectivity even without a trained model."""
    sample = "Congratulations! You won a free prize"  # intentionally spammy example
    # simple heuristic fallback if model not loaded
    if model is None:
        return jsonify({'text': sample, 'algorithm': 'demo', 'prediction': 'spam', 'confidence': 0.5, 'status': 'demo'}), 200

    try:
        pred = model.predict([sample])[0]
        confidence = None
        if hasattr(model, 'decision_function'):
            confidence = float(model.decision_function([sample])[0])
        return jsonify({'text': sample, 'algorithm': 'demo', 'prediction': pred, 'confidence': confidence, 'status': 'success'}), 200
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'}), 500


if __name__ == '__main__':
    # Start model loading/training in background so server startup is quick.
    loader = threading.Thread(target=load_or_train_model, daemon=True)
    loader.start()

    # Run on localhost:5000
    app.run(debug=True, host='0.0.0.0', port=5000)
