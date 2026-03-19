import os
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer


DATA_DIR = os.path.dirname(__file__)
DATA_PATH = os.path.join(DATA_DIR, 'spam.tsv')
MODEL_PATH = os.path.join(DATA_DIR, 'myModel5.pkl')


def build_and_save_model(data_path=DATA_PATH, model_path=MODEL_PATH):
	df = pd.read_csv(data_path, sep="\t")

	hamDf = df[df['label'] == 'ham']
	spamDf = df[df['label'] == 'spam']

	# balance by sampling the smaller class size
	n = min(len(hamDf), len(spamDf))
	ham_sample = hamDf.sample(n)
	spam_sample = spamDf.sample(n)

	finalDF = pd.concat([ham_sample, spam_sample], ignore_index=True)

	x_train, x_test, y_train, y_test = train_test_split(
		finalDF['message'], finalDF['label'], test_size=0.2, random_state=0, shuffle=True, stratify=finalDF['label']
	)

	model = Pipeline([
		('tfidf', TfidfVectorizer()),
		('model', SVC(C=1000, gamma='auto', probability=True))
	])

	model.fit(x_train, y_train)

	y_pred = model.predict(x_test)
	print("accuracy:", accuracy_score(y_test, y_pred))

	joblib.dump(model, model_path)
	print(f"Model saved to {model_path}")


if __name__ == '__main__':
	if not os.path.exists(DATA_PATH):
		raise SystemExit(f"Data file not found: {DATA_PATH}")
	build_and_save_model()