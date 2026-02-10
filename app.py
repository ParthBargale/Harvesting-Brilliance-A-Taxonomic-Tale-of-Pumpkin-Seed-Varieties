from flask import Flask, render_template, request
import pickle
import numpy as np
import re

app = Flask(__name__)

# load model
with open('model.pkl', 'rb') as file:
    model = pickle.load(file)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    # expected form fields in order
    field_names = [
        'area', 'perimeter', 'major_axis_length', 'minor_axis_length',
        'convex_area', 'equiv_diameter', 'eccentricity', 'solidity',
        'extent', 'roundness', 'aspect_ration', 'compactness'
    ]

    features = []
    for name in field_names:
        raw = request.form.get(name, '')
        if raw is None:
            return render_template('predict.html', prediction=f"Missing input: {name}")
        raw = raw.strip()
        # normalize common issues: backticks, commas as decimal separators
        raw = raw.replace('`', '')
        raw = raw.replace(',', '.')

        # find first float-like substring (supports scientific notation)
        m = re.search(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", raw)
        if not m:
            return render_template('predict.html', prediction=f"Invalid input for {name}: {raw}")
        try:
            val = float(m.group(0))
        except ValueError:
            return render_template('predict.html', prediction=f"Invalid input for {name}: {raw}")
        features.append(val)

    final_features = np.array([features])
    try:
        prediction = model.predict(final_features)[0]
    except Exception as e:
        return render_template('predict.html', prediction=f"Prediction error: {e}")

    return render_template('predict.html', prediction=prediction)

if __name__ == '__main__':
    app.run(debug=True)
