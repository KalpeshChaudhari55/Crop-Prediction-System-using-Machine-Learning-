import io
import joblib
import numpy as np
import cv2
from flask import Flask, request, redirect, url_for, render_template, session, flash
import random
import base64

app = Flask(__name__)
app.secret_key = 'soil_analysis'

# Load your trained model (adjust the filename as necessary)
model_pipeline = joblib.load('crop_recommendation_model_xgboost.joblib')

# Define a dictionary to map numeric labels to crop names
label_to_crop = {
    0: 'Apple', 1: 'Barley', 2: 'Blueberry', 3: 'Broccoli', 4: 'Cabbage', 5: 'Carrot',
    6: 'Cauliflower', 7: 'Coffee', 8: 'Corn', 9: 'Cucumber', 10: 'Eggplant', 11: 'Lettuce',
    12: 'Orange', 13: 'Pepper', 14: 'Potato', 15: 'Pumpkin', 16: 'Rice', 17: 'Soybean',
    18: 'Spinach', 19: 'Strawberry', 20: 'Tomato', 21: 'Wheat', 22: 'Zucchini'
}

def extract_color_feature(image):
    hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mean_hsv = np.mean(hsv_image, axis=(0, 1))
    return mean_hsv

def extract_texture_feature(image):
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    texture = np.std(gray_image)
    return texture

def extract_structure_feature(image):
    edges = cv2.Canny(image, 100, 200)
    edge_density = np.sum(edges) / (image.shape[0] * image.shape[1])
    return edge_density

@app.route('/analyze_soil', methods=['POST'])
def analyze_soil():
    if 'soil_image' not in request.files:
        flash('No file part')
        return redirect(request.url)
    
    soil_image = request.files['soil_image']
    if soil_image.filename == '':
        flash('No selected file')
        return redirect(request.url)

    # Read the image in memory
    in_memory_file = io.BytesIO()
    soil_image.save(in_memory_file)
    data = np.frombuffer(in_memory_file.getvalue(), dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)

    # Extract features from the image
    color_features = extract_color_feature(image)
    texture_feature = extract_texture_feature(image)
    structure_feature = extract_structure_feature(image)

    # Combine all features into a single feature vector
    features = np.array([np.append(color_features, [texture_feature, structure_feature])])

    # Use the trained pipeline to predict probabilities for all crops
    predicted_probabilities = model_pipeline.predict_proba(features)[0]

    # Get the indices of the top two predicted crops
    top_indices = np.argsort(predicted_probabilities)[::-1][:2]

    # Get the names of the top two recommended crops
    crop1_name = label_to_crop[top_indices[0]].title()
    crop2_name = label_to_crop[top_indices[1]].title()

    # Get the selected crop from the form
    selected_crop = request.form.get('crop')
    if selected_crop is None:
        flash('No crop selected.')
        return redirect(url_for('dashboard'))

    # Check if the selected crop matches either of the top two recommended crops
    if selected_crop.lower() == crop1_name.lower() or selected_crop.lower() == crop2_name.lower():
        message = f"{selected_crop.title()} is suitable for this soil type."
    else:
        message = f"{selected_crop.title()} is not suitable for this soil type. Recommended Crop 1 with Highest Accuracy: {crop1_name} and Crop 2 with Second Highest Accuracy: {crop2_name}"

    # Encode analyzed image to base64 for display
    _, img_encoded = cv2.imencode('.png', image)
    analyzed_image_base64 = base64.b64encode(img_encoded).decode('utf-8')

    # Render the dashboard template with analyzed image and message
    # return render_template('dashboard.html', name=session.get('name', 'Unknown'), analyzed_image=analyzed_image_base64, message=message)
    return render_template('result.html', name=session.get('name', 'Unknown'), analyzed_image=analyzed_image_base64, message=message)

@app.route('/', methods=['GET', 'POST'])
@app.route('/dashboard')
def dashboard():
    name = session.get('name', 'Unknown')  # Default to 'Unknown' if name not found
    analyzed_image_base64 = None  # Default to None if no image
    message = None  # Default to None if no message
    return render_template('dashboard.html', name=name, analyzed_image=analyzed_image_base64, message=message)

if __name__ == '__main__':
    app.run(debug=True)
