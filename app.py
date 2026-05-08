"""
CroPred - Intelligence-First Agriculture Platform
Centralized application logic and routing system.
Author: CroPred Team
Version: 1.0.0
"""
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from markupsafe import Markup
import numpy as np
import pandas as pd
from utils.disease import disease_dic
from utils.fertilizer import fertilizer_dic
from utils.soil_data import get_soil_npk
import requests
import pickle
import io
import os
import torch
from torchvision import transforms
from PIL import Image
from utils.model import ResNet9
from urllib.parse import quote
import matplotlib
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
import warnings
from dotenv import load_dotenv

warnings.filterwarnings('ignore', category=RuntimeWarning, module='matplotlib')
import base64
from weather import fetch_weather_forecast, load_risk_rules, get_crop_advisories
from werkzeug.utils import secure_filename
from utils.smart_advisor import get_ai_advice

load_dotenv()

# Auth Imports
from datetime import datetime # Added for IoT timestamp
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from models_db import db, User, FarmerFeedback, Idea

# App Initialization
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default_secret_key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.context_processor
def inject_api_keys():
    return dict(
        market_api_key=os.getenv("MARKET_DATA_API_KEY", "")
    )

# Upload Config
UPLOAD_FOLDER = 'static/uploads/ideas'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# -----------TRAINED MODELS 

# plant disease classification model

disease_classes = ['Apple___Apple_scab',
                   'Apple___Black_rot',
                   'Apple___Cedar_apple_rust',
                   'Apple___healthy',
                   'Blueberry___healthy',
                   'Cherry_(including_sour)___Powdery_mildew',
                   'Cherry_(including_sour)___healthy',
                   'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
                   'Corn_(maize)___Common_rust_',
                   'Corn_(maize)___Northern_Leaf_Blight',
                   'Corn_(maize)___healthy',
                   'Grape___Black_rot',
                   'Grape___Esca_(Black_Measles)',
                   'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)',
                   'Grape___healthy',
                   'Orange___Haunglongbing_(Citrus_greening)',
                   'Peach___Bacterial_spot',
                   'Peach___healthy',
                   'Pepper,_bell___Bacterial_spot',
                   'Pepper,_bell___healthy',
                   'Potato___Early_blight',
                   'Potato___Late_blight',
                   'Potato___healthy',
                   'Raspberry___healthy',
                   'Soybean___healthy',
                   'Squash___Powdery_mildew',
                   'Strawberry___Leaf_scorch',
                   'Strawberry___healthy',
                   'Tomato___Bacterial_spot',
                   'Tomato___Early_blight',
                   'Tomato___Late_blight',
                   'Tomato___Leaf_Mold',
                   'Tomato___Septoria_leaf_spot',
                   'Tomato___Spider_mites Two-spotted_spider_mite',
                   'Tomato___Target_Spot',
                   'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
                   'Tomato___Tomato_mosaic_virus',
                   'Tomato___healthy']

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
disease_model_path = os.path.join(BASE_DIR, "models", "plant_disease_model.pth")

disease_model = ResNet9(3, len(disease_classes))
disease_model.load_state_dict(torch.load(disease_model_path, map_location=torch.device("cpu")))
disease_model.eval()


# Loading crop recommendation model

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
crop_recommendation_model_path = os.path.join(BASE_DIR, "models", "RandomForest.pkl")

with open(crop_recommendation_model_path, "rb") as f:
    crop_recommendation_model = pickle.load(f)


# =========================================================================================

# Custom functions for calculations

def get_fallback_weather(city_name):
    """
    Fallback weather data when API is unavailable
    Returns realistic Indian weather data based on city name
    """
    city_lower = city_name.lower().strip()
    
    # Mock weather data for common Indian cities
    mock_data = {
        "chennai": (32.0, 70),
        "coimbatore": (28.0, 70),
        "madurai": (31.0, 65),
        "ramanathapuram": (32.0, 68),
        "salem": (29.0, 70),
        "mumbai": (30.0, 75),
        "pune": (27.0, 65),
        "nagpur": (29.0, 60),
        "nashik": (26.0, 65),
        "aurangabad": (28.0, 60),
        "hyderabad": (29.0, 60),
        "vijayawada": (30.0, 65),
        "visakhapatnam": (31.0, 70),
        "guntur": (30.0, 65),
        "tirupati": (28.0, 70),
        "bangalore": (26.0, 65),
        "mysore": (27.0, 70),
        "hubli": (28.0, 65),
        "mangalore": (29.0, 75),
        "belgaum": (26.0, 70),
        "delhi": (28.0, 55),
        "lucknow": (29.0, 60),
        "kanpur": (30.0, 58),
        "agra": (31.0, 50),
        "varanasi": (30.0, 62),
        "prayagraj": (29.0, 60),
        "kolkata": (31.0, 80),
        "howrah": (31.0, 80),
        "durgapur": (30.0, 75),
        "asansol": (29.0, 72),
        "siliguri": (26.0, 78),
        "ahmedabad": (33.0, 50),
        "surat": (32.0, 65),
        "vadodara": (31.0, 60),
        "rajkot": (30.0, 55),
        "gandhinagar": (32.0, 52),
        "jaipur": (30.0, 45),
        "jodhpur": (32.0, 40),
        "udaipur": (29.0, 50),
        "kota": (31.0, 48),
        "ajmer": (30.0, 46),
        "bhopal": (28.0, 58),
        "indore": (27.0, 60),
        "gwalior": (30.0, 55),
        "jabalpur": (29.0, 62),
        "ujjain": (28.0, 58),
        "patna": (30.0, 65),
        "gaya": (29.0, 68),
        "bhagalpur": (30.0, 70),
        "muzaffarpur": (29.0, 66),
        "darbhanga": (28.0, 68),
        "bhubaneswar": (31.0, 75),
        "cuttack": (31.0, 76),
        "rourkela": (29.0, 70),
        "berhampur": (30.0, 72),
        "sambalpur": (30.0, 68),
        "warangal": (29.0, 65),
        "nizamabad": (28.0, 62),
        "karimnagar": (29.0, 64),
        "khammam": (30.0, 66),
        "thiruvananthapuram": (29.0, 80),
        "kochi": (30.0, 78),
        "kozhikode": (29.0, 82),
        "thrissur": (28.0, 80),
        "kollam": (29.0, 79),
        "guwahati": (27.0, 75),
        "silchar": (28.0, 78),
        "dibrugarh": (26.0, 80),
        "jorhat": (27.0, 77),
        "tezpur": (27.0, 76),
        "ludhiana": (28.0, 55),
        "amritsar": (27.0, 58),
        "jalandhar": (27.0, 56),
        "patiala": (28.0, 54),
        "bathinda": (29.0, 52),
        "gurgaon": (29.0, 50),
        "faridabad": (30.0, 52),
        "ambala": (28.0, 54),
        "karnal": (28.0, 53),
        "hisar": (30.0, 48),
    }
    
    # Try exact match first
    if city_lower in mock_data:
        temp, humidity = mock_data[city_lower]
        print(f"Using fallback weather for {city_name}: {temp}°C, {humidity}% humidity")
        return temp, humidity
    
    # Try partial match
    for key, value in mock_data.items():
        if key in city_lower or city_lower in key:
            temp, humidity = value
            print(f"Using fallback weather for {city_name}: {temp}°C, {humidity}% humidity")
            return temp, humidity
    
    # Default fallback (average Indian weather)
    default_temp = 28.0
    default_humidity = 65
    print(f"Using default fallback weather for {city_name}: {default_temp}°C, {default_humidity}% humidity")
    return default_temp, default_humidity

def get_coordinates(city_name):
    """
    Get coordinates for a city using Open-Meteo Geocoding API
    """
    try:
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if "results" in data and len(data["results"]) > 0:
            result = data["results"][0]
            print(f"Coordinates found for {city_name}: {result['latitude']}, {result['longitude']}")
            return result['latitude'], result['longitude']
    except Exception as e:
        print(f"Geocoding error for {city_name}: {e}")
    return None

def fetch_open_meteo_weather(city_name):
    """
    Fetch weather using Open-Meteo (No API Key required)
    """
    try:
        coords = get_coordinates(city_name)
        if not coords:
            return None
            
        lat, lon = coords
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m"
        }
        
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        current = data.get("current", {})
        temp = current.get("temperature_2m")
        humidity = current.get("relative_humidity_2m")
        
        if temp is not None and humidity is not None:
            print(f"Weather fetched from Open-Meteo: {temp}°C, {humidity}%")
            return float(temp), float(humidity)
            
    except Exception as e:
        print(f"Open-Meteo fetch error: {e}")
    return None

def fetch_openweathermap(city_name):
    """
    Fetch weather using OpenWeatherMap (Requires API Key)
    """
    try:
        api_key = os.getenv("WEATHER_API_KEY")
        if not api_key:
            return None
            
        city_name = city_name.strip()
        base_url = "https://api.openweathermap.org/data/2.5/weather?"
        
        # Try formats in order of reliability
        test_formats = [
            f"{city_name},IN",
            f"{city_name}, India",
            city_name
        ]
        
        for test_city in test_formats:
            try:
                encoded_city = quote(test_city)
                complete_url = f"{base_url}appid={api_key}&q={encoded_city}"
                
                response = requests.get(complete_url, timeout=5)
                if response.status_code != 200:
                    continue
                    
                x = response.json()
                y = x.get("main", {})
                
                if "temp" in y and "humidity" in y:
                    temperature = round((y["temp"] - 273.15), 2)
                    humidity = y["humidity"]
                    print(f"Weather fetched from OpenWeatherMap: {temperature}°C, {humidity}%")
                    return temperature, humidity
            except:
                continue
                
    except Exception as e:
        print(f"OpenWeatherMap error: {e}")
    return None

def weather_fetch(city_name):
    """
    Hybrid weather fetcher:
    1. Try Open-Meteo (Free, No Key)
    2. Try OpenWeatherMap (Backup, Needs Key)
    3. Fallback to Static Data
    """
    if not city_name:
        return None
        
    # Attempt 1: Open-Meteo
    print(f"Attempting Open-Meteo for {city_name}...")
    result = fetch_open_meteo_weather(city_name)
    if result:
        return result
        
    # Attempt 2: OpenWeatherMap
    print(f"Open-Meteo failed. Attempting OpenWeatherMap for {city_name}...")
    result = fetch_openweathermap(city_name)
    if result:
        return result
        
    # Attempt 3: Fallback
    print(f"All APIs failed. Using fallback for {city_name}...")
    return get_fallback_weather(city_name)


def predict_image(img, model=disease_model):
    """
    Transforms image to tensor and predicts disease label
    :params: image
    :return: prediction (string)
    """
    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.ToTensor(),
    ])
    image = Image.open(io.BytesIO(img))
    img_t = transform(image)
    img_u = torch.unsqueeze(img_t, 0)

    # Get predictions from model
    yb = model(img_u)
    # Pick index with highest probability
    _, preds = torch.max(yb, dim=1)
    prediction = disease_classes[preds[0].item()]
    # Retrieve the class label
    return prediction

# ===============================================================================================
# ------------------------------------ FLASK APP -------------------------------------------------


# App initialization moved to top
# db.init_app(app) - Moved to top
# bcrypt = Bcrypt(app) - Moved to top
# login_manager = LoginManager(app) - Moved to top
# login_manager.login_view = 'login' - Moved to top
# load_user moved to top

# Create tables before first request
@app.before_request
def create_tables():
    # Only run once
    if not hasattr(app, '_tables_created'):
        db.create_all()
        app._tables_created = True
    try:
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        if 'idea' in inspector.get_table_names():
            cols = [c['name'] for c in inspector.get_columns('idea')]
            
            # List of new columns and their types
            new_cols = {
                'problem': 'TEXT',
                'solution': 'TEXT',
                'components': 'TEXT',
                'specifications': 'TEXT',
                'tags': 'VARCHAR(200)',
                'how_it_works': 'TEXT',
                'youtube_link': 'VARCHAR(200)',
                'image_path': 'VARCHAR(200)',
                'status': "VARCHAR(50) DEFAULT 'pending'"
            }
            
            for col_name, col_type in new_cols.items():
                if col_name not in cols:
                    print(f"Migrating: Adding {col_name} to Idea table")
                    db.engine.execute(f'ALTER TABLE idea ADD COLUMN {col_name} {col_type}')
    except Exception as e:
        print(f"Migration warning: {e}")

    # Create default admin if not exists
    if not User.query.filter_by(role='admin').first():
        hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
        admin = User(username='admin', password_hash=hashed_pw, role='admin')
        db.session.add(admin)
        db.session.commit()
        print("Default admin created: admin / admin123")

    # Create default officer if not exists
    if not User.query.filter_by(role='officer').first():
        hashed_pw = bcrypt.generate_password_hash('officer123').decode('utf-8')
        officer = User(username='officer', password_hash=hashed_pw, role='officer')
        db.session.add(officer)
        db.session.commit()
        print("Default officer created: officer / officer123")

    # Ensure upload directory exists
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Context processor to inject user into all templates
@app.context_processor
def inject_user():
    return dict(user=current_user)

# =========================== AUTH ROUTES ===========================

from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

def officer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'officer':
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# =========================== AUTH ROUTES ===========================

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif current_user.role == 'officer':
        return redirect(url_for('officer_dashboard'))
    else:
        # Farmers stay on Home
        return redirect(url_for('home'))

@app.route('/admin-dashboard')
@login_required
@admin_required
def admin_dashboard():
    # Show all users except admins
    users = User.query.filter(User.role != 'admin').all()
    feedbacks = FarmerFeedback.query.order_by(FarmerFeedback.created_at.desc()).all()
    
    # Admin sees PENDING ideas to approve
    pending_ideas = Idea.query.filter_by(status='pending').order_by(Idea.created_at.desc()).all()
    # Admin history (Approved by them, now with officer)
    approved_ideas = Idea.query.filter(Idea.status != 'pending').order_by(Idea.created_at.desc()).all()
    
    # Serialize for JS
    all_ideas_data = [i.to_dict() for i in pending_ideas + approved_ideas]
    import json
    ideas_json = json.dumps(all_ideas_data)
    
    return render_template('admin_dashboard.html', users=users, feedbacks=feedbacks, ideas=pending_ideas, history=approved_ideas, ideas_json=ideas_json)

@app.route('/officer-dashboard')
@login_required
@officer_required
def officer_dashboard():
    # Officers see ADMIN_APPROVED ideas to give final approval
    ideas = Idea.query.filter_by(status='admin_approved').order_by(Idea.created_at.desc()).all()
    # Officer history (Final Approved)
    history_ideas = Idea.query.filter_by(status='final_approved').order_by(Idea.created_at.desc()).all()
    
    # Serialize for JS
    all_ideas_data = [i.to_dict() for i in ideas + history_ideas]
    import json
    ideas_json = json.dumps(all_ideas_data)
    
    return render_template('admin_dashboard.html', ideas=ideas, history=history_ideas, is_officer=True, ideas_json=ideas_json) 

@app.route('/admin/idea/approve/<int:idea_id>')
@login_required
@admin_required
def admin_approve_idea(idea_id):
    idea = Idea.query.get_or_404(idea_id)
    idea.status = 'admin_approved'
    db.session.commit()
    flash('Idea approved! It is now sent to Officers for review.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/officer/idea/approve/<int:idea_id>')
@login_required
@officer_required
def officer_approve_idea(idea_id):
    idea = Idea.query.get_or_404(idea_id)
    idea.status = 'final_approved'
    db.session.commit()
    flash('Idea fully approved! It is now live on Open Ideas.', 'success')
    return redirect(url_for('officer_dashboard'))

@app.route('/admin/create-officer', methods=['POST'])
@login_required
@admin_required
def create_officer():
    username = request.form.get('username')
    password = request.form.get('password')
    
    if not username or not password:
        flash('Username and password are required', 'danger')
        return redirect(url_for('admin_dashboard'))
        
    if User.query.filter_by(username=username).first():
        flash('Username already exists', 'danger')
        return redirect(url_for('admin_dashboard'))
        
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    # Force role to 'officer'
    new_officer = User(username=username, password_hash=hashed_password, role='officer')
    db.session.add(new_officer)
    db.session.commit()
    
    flash(f'Officer "{username}" created successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/delete/<int:user_id>')
@login_required
@admin_required
def delete_user(user_id):
    if user_id == current_user.id:
        flash('You cannot delete yourself!', 'warning')
        return redirect(url_for('admin_dashboard'))
        
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/feedback/submit', methods=['POST'])
@login_required
def submit_feedback():
    if current_user.role != 'farmer':
        return jsonify({'status': 'error', 'message': 'Only farmers can submit feedback'}), 403
        
    subject = request.form.get('subject')
    message = request.form.get('message')
    
    if subject and message:
        feedback = FarmerFeedback(farmer_id=current_user.id, subject=subject, message=message)
        db.session.add(feedback)
        db.session.commit()
        return jsonify({'status': 'success', 'message': 'Feedback submitted successfully!'})
    return jsonify({'status': 'error', 'message': 'Missing fields'}), 400

@app.route('/feedback/my-history')
@login_required
def my_feedback_history():
    feedbacks = FarmerFeedback.query.filter_by(farmer_id=current_user.id).order_by(FarmerFeedback.created_at.desc()).all()
    feedback_list = []
    for f in feedbacks:
        feedback_list.append({
            'subject': f.subject,
            'message': f.message,
            'response': f.admin_response,
            'date': f.created_at.strftime('%Y-%m-%d'),
            'status': 'Responded' if f.admin_response else 'Pending'
        })
    return jsonify(feedback_list)

@app.route('/admin/feedback/reply', methods=['POST'])
@login_required
@admin_required
def reply_feedback():
    feedback_id = request.form.get('feedback_id')
    response_text = request.form.get('response')
    
    feedback = FarmerFeedback.query.get_or_404(feedback_id)
    feedback.admin_response = response_text
    feedback.is_read = True
    db.session.commit()
    
    flash('Reply sent successfully', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/idea/edit/<int:idea_id>', methods=['POST'])
@login_required
def edit_idea(idea_id):
    idea = Idea.query.get_or_404(idea_id)
    
    # Permission Check: Admin, Officer, or Author
    if current_user.role not in ['admin', 'officer'] and current_user.id != idea.author_id:
        flash('Permission denied', 'danger')
        return redirect(url_for('open_ideas'))
        
    new_title = request.form.get('title')
    new_content = request.form.get('content')
    
    if new_title and new_content:
        idea.title = new_title
        idea.content = new_content
        db.session.commit()
        flash('Idea updated successfully!', 'success')
    else:
        flash('Cannot leave fields empty', 'warning')
        
    return redirect(url_for('open_ideas'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = 'farmer' # Default role, users cannot self-assign others
        
        # Simple validation
        if not username or not password:
            flash('Please fill all fields', 'danger')
            return redirect(url_for('register'))
            
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
            
        # Create user
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(username=username, password_hash=hashed_password, role=role)
        db.session.add(user)
        db.session.commit()
        
        flash('Account created! You can now login', 'success')
        return redirect(url_for('login'))
        
    return render_template('auth/register.html', title='Register - CroPred')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Login Unsuccessful. Please check username and password', 'danger')
            
    return render_template('auth/login.html', title='Login - CroPred')

@app.route('/logout')
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

# render home page


@ app.route('/')
def home():
    title = 'CroPred - Home'
    # Always allow animation structure to render. 
    # Client-side JS (animation.js) determines whether to play it based on navigation type (Reload/Fresh vs Back/Internal).
    show_anim = True
        
    return render_template('index.html', title=title, show_anim=show_anim)

# render crop recommendation form page


@ app.route('/crop-recommend')
def crop_recommend():
    title = 'CroPred - Crop Recommendation'
    return render_template('crop.html', title=title)

# render fertilizer recommendation form page


@ app.route('/fertilizer')
def fertilizer_recommendation():
    title = 'CroPred - Fertilizer Suggestion'

    return render_template('fertilizer.html', title=title)

# render irrigation planner page   
@ app.route('/irrigation-planner')
def irrigation_planner():
    title = 'CroPred - Irrigation Planner'
   
    # Contextual AI-driven reasoning via AI-Advise
    ai_advice = None
    if session.get('ai_enabled', True):
        try:
            ai_advice = get_ai_advice(
                module_name="irrigation",
                input_data={"context": "General Irrigation Planning", "region": "Global/India"},
                prediction_result="User is accessing the irrigation planner tool.",
                language=session.get('language', 'en')
            )
        except Exception as e:
            print(f"AI Warning in Irrigation: {e}")

    return render_template('irrigation.html', title=title, ai_advice=ai_advice) 

# render open ideas page
@app.route('/open-ideas', methods=['GET', 'POST'])
def open_ideas():
    title = 'CroPred - Open Ideas'
    
    # Handle idea submission (Only for logged in users)
    if request.method == 'POST':
        if not current_user.is_authenticated:
            flash('You must be logged in to share ideas', 'warning')
            return redirect(url_for('login'))
            
        title_text = request.form.get('title')
        problem = request.form.get('problem')
        solution = request.form.get('solution')
        components = request.form.get('components')
        specs = request.form.get('specifications')
        tags = request.form.get('tags')
        how_it_works = request.form.get('how_it_works')
        yt_link = request.form.get('youtube_link')
        
        # Image Upload
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Save unique filename to avoid overwrite
                import uuid
                unique_filename = f"{uuid.uuid4().hex}_{filename}"
                file.save(os.path.join(UPLOAD_FOLDER, unique_filename))
                image_path = f"uploads/ideas/{unique_filename}"
        
        if title_text and problem:
            new_idea = Idea(
                title=title_text, 
                content=problem,  # Fix for IntegrityError: using problem as content
                problem=problem,
                solution=solution,
                components=components,
                specifications=specs,
                tags=tags,
                how_it_works=how_it_works,
                youtube_link=yt_link,
                image_path=image_path,
                author=current_user,
                status='pending'
            )
            db.session.add(new_idea)
            db.session.commit()
            flash('Your idea has been shared! It is waiting for approval.', 'success')
            return redirect(url_for('open_ideas'))
            
    try:
        # Only show Final Approved ideas to public
        db_ideas = Idea.query.filter_by(status='final_approved').order_by(Idea.created_at.desc()).all()
    except:
        db_ideas = []
        
    my_ideas = []
    if current_user.is_authenticated:
        my_ideas = Idea.query.filter_by(author_id=current_user.id).order_by(Idea.created_at.desc()).all()

    return render_template('open_ideas.html', title=title, ideas=db_ideas, my_ideas=my_ideas)

@app.route('/idea/delete/<int:idea_id>')
@login_required
def delete_idea(idea_id):
    idea = Idea.query.get_or_404(idea_id)
    # Allow deletion if Admin, Officer, or Author
    if current_user.role in ['admin', 'officer'] or current_user == idea.author:
        db.session.delete(idea)
        db.session.commit()
        flash('Idea deleted', 'success')
    else:
        flash('You are not authorized to delete this idea', 'danger')
    return redirect(url_for('open_ideas'))

# render game page
@ app.route('/game')
def game():
    title = 'CroPred - Irrigation Game'
    return render_template('game.html', title=title)

# render disease prediction input page




# ===============================================================================================

# RENDER PREDICTION PAGES

# render crop recommendation result page


@ app.route('/crop-predict', methods=['POST'])
def crop_prediction():
    title = 'CroPred - Crop Recommendation'

    try:
        if request.method == 'POST':
            # Validate and get form inputs with error handling
            try:
                input_method = request.form.get('inputMethod', 'manual')
                
                if input_method == 'soil':
                    soil_type = request.form.get('soilType')
                    npk_values = get_soil_npk(soil_type)
                    if not npk_values:
                        return render_template('try_again.html', title=title, error="Invalid soil type selected. Please try again.")
                    N = int(npk_values['N'])
                    P = int(npk_values['P'])
                    K = int(npk_values['K'])
                else:
                    N = int(request.form.get('nitrogen', 0))
                    P = int(request.form.get('phosphorous', 0))
                    K = int(request.form.get('pottasium', 0))
                
                ph = float(request.form.get('ph', 0))
                rainfall = float(request.form.get('rainfall', 0))
            except (ValueError, TypeError) as e:
                print(f"Form input error: {str(e)}")
                return render_template('try_again.html', title=title, error="Invalid input values. Please check your inputs and try again.")

            # Get city name
            city = request.form.get("city")
            if not city:
                return render_template('try_again.html', title=title, error="City is required. Please select a city.")

            # Fetch weather data
            weather_data = weather_fetch(city)
            if weather_data is not None:
                temperature, humidity = weather_data
                
                # Prepare data for prediction
                # Fix: Use DataFrame with feature names to avoid UserWarning
                data = pd.DataFrame([[N, P, K, temperature, humidity, ph, rainfall]], 
                                  columns=['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall'])
                
                # Make prediction
                try:
                    my_prediction = crop_recommendation_model.predict(data)
                    final_prediction = my_prediction[0]
                    
                    # Contextual AI-driven reasoning via AI-Advise
                    ai_advice = None
                    if session.get('ai_enabled', True):
                        ai_advice = get_ai_advice(
                            module_name="crop",
                            input_data={"N": N, "P": P, "K": K, "ph": ph, "rainfall": rainfall, "city": city, "temp": temperature, "humidity": humidity},
                            prediction_result=str(final_prediction),
                            language=session.get('language', 'en')
                        )
                    
                    return render_template('crop-result.html', prediction=final_prediction, ai_advice=ai_advice, title=title)
                except Exception as e:
                    print(f"Model prediction error: {str(e)}")
                    return render_template('try_again.html', title=title, error="Prediction failed. Please try again.")
            else:
                return render_template('try_again.html', title=title, error="Unable to fetch weather data for the selected city. Please try again with a different city.")
    
    except Exception as e:
        print(f"Unexpected error in crop_prediction: {str(e)}")
        import traceback
        traceback.print_exc()
        return render_template('try_again.html', title=title, error="An unexpected error occurred. Please try again.")

# render fertilizer recommendation result page


@ app.route('/fertilizer-predict', methods=['POST'])
def fert_recommend():
    title = 'CroPred - Fertilizer Suggestion'

    try:
        # Validate and get form inputs
        try:
            crop_name = str(request.form.get('cropname', '')).strip()
            input_method = request.form.get('inputMethod', 'manual')
            
            if input_method == 'soil':
                soil_type = request.form.get('soilType')
                npk_values = get_soil_npk(soil_type)
                if not npk_values:
                    return render_template('fertilizer.html', title=title, error="Invalid soil type selected. Please try again.")
                N = int(npk_values['N'])
                P = int(npk_values['P'])
                K = int(npk_values['K'])
            else:
                N = int(request.form.get('nitrogen', 0))
                P = int(request.form.get('phosphorous', 0))
                K = int(request.form.get('pottasium', 0))

        except (ValueError, TypeError) as e:
            print(f"Form input error: {str(e)}")
            return render_template('fertilizer.html', title=title, error="Invalid input values. Please check your inputs and try again.")

        if not crop_name:
            return render_template('fertilizer.html', title=title, error="Crop name is required.")

        # Read CSV file
        try:
            df = pd.read_csv('Data/fertilizer.csv')
        except FileNotFoundError:
            return render_template('fertilizer.html', title=title, error="Fertilizer data file not found.")
        except Exception as e:
            print(f"CSV read error: {str(e)}")
            return render_template('fertilizer.html', title=title, error="Error reading fertilizer data.")

        # Check if crop exists in the dataset
        crop_data = df[df['Crop'] == crop_name]
        if crop_data.empty:
            return render_template('fertilizer.html', title=title, error=f"Crop '{crop_name}' not found in the database. Please select a valid crop.")

        try:
            nr = int(crop_data['N'].iloc[0])
            pr = int(crop_data['P'].iloc[0])
            kr = int(crop_data['K'].iloc[0])
        except (IndexError, KeyError) as e:
            print(f"Data extraction error: {str(e)}")
            return render_template('fertilizer.html', title=title, error="Error processing crop data. Please try again.")

        n = nr - N
        p = pr - P
        k = kr - K
        temp = {abs(n): "N", abs(p): "P", abs(k): "K"}
        max_value = temp[max(temp.keys())]
        if max_value == "N":
            if n < 0:
                key = 'NHigh'
            else:
                key = "Nlow"
        elif max_value == "P":
            if p < 0:
                key = 'PHigh'
            else:
                key = "Plow"
        else:
            if k < 0:
                key = 'KHigh'
            else:
                key = "Klow"

        if key not in fertilizer_dic:
            return render_template('fertilizer.html', title=title, error="Error generating fertilizer recommendation. Please try again.")

        response = Markup(str(fertilizer_dic[key]))
        
        # Contextual AI-driven reasoning via AI-Advise
        ai_advice = None
        if session.get('ai_enabled', True):
            try:
                ai_advice = get_ai_advice(
                    module_name="fertilizer",
                    input_data={"crop": crop_name, "N_soil": N + n, "P_soil": P + p, "K_soil": K + k, "target_N": nr, "target_P": pr, "target_K": kr},
                    prediction_result=str(response),
                    language=session.get('language', 'en')
                )
            except Exception as e:
                print(f"AI Warning: {e}")

        return render_template('fertilizer-result.html', recommendation=response, ai_advice=ai_advice, title=title)
    
    except Exception as e:
        print(f"Unexpected error in fert_recommend: {str(e)}")
        # import traceback
        # traceback.print_exc()
        return render_template('fertilizer.html', title=title, error="An unexpected error occurred. Please try again.")

@app.route('/set-language', methods=['POST'])
def set_language():
    data = request.json
    session['language'] = data.get('language', 'en')
    return jsonify({"status": "success", "language": session['language']})

@app.route('/toggle-ai', methods=['POST'])
def toggle_ai():
    data = request.json
    session['ai_enabled'] = data.get('enabled', True)
    return jsonify({"status": "success", "enabled": session['ai_enabled']})

# render disease prediction result page


@app.route('/disease-predict', methods=['GET', 'POST'])
def disease_prediction():
    title = 'CroPred - Disease Detection'

    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files.get('file')
        if not file:
            return render_template('disease.html', title=title)
        try:
            img = file.read()

            prediction = predict_image(img)

            prediction = Markup(str(disease_dic[prediction]))
            
            # Contextual AI-driven reasoning via AI-Advise
            ai_advice = None
            if session.get('ai_enabled', True):
                ai_advice = get_ai_advice(
                    module_name="disease",
                    input_data={"image_uploaded": True},
                    prediction_result=str(prediction),
                    language=session.get('language', 'en')
                )
            
            return render_template('disease-result.html', prediction=prediction, ai_advice=ai_advice, title=title)
        except Exception as e:
            print(f"Disease Prediction Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return render_template('disease.html', title=title, error="An error occurred during prediction. Please try again.")
    return render_template('disease.html', title=title)


# render weather forecast page
@app.route('/weather')
def weather_forecast():
    title = 'CroPred - Weather Forecast & Advisory'
    
    try:
        # Fetch weather forecast
        forecast_df = fetch_weather_forecast(latitude=9.37, longitude=78.83, days=7)
        
        if forecast_df is None or forecast_df.empty:
            return render_template('weather.html', 
                                 title=title, 
                                 error="Unable to fetch weather data. Please try again later.",
                                 forecast_data=None)
        
        # Load risk rules
        risk_rules_df = load_risk_rules()
        
        # Get advisories for all crops
        crop_advisories = get_crop_advisories(forecast_df, risk_rules_df)
        
        # Prepare forecast data for template
        forecast_data = []
        for idx, row in forecast_df.iterrows():
            forecast_data.append({
                'date': row['date_str'],
                'day_name': row['day_name'],
                'temp_max': round(row['temp_max'], 1),
                'temp_min': round(row['temp_min'], 1),
                'precipitation': round(row['precipitation'], 2),
                'humidity_avg': round(row['humidity_avg'], 1),
                'wind_speed_avg': round(row['wind_speed_avg'], 1),
                'weathercode': row.get('weathercode', 0)
            })
        
        # Prepare crop advisories for template
        advisories_data = {}
        for crop, adv_df in crop_advisories.items():
            if adv_df is not None:
                advisories_data[crop] = []
                for idx, row in adv_df.iterrows():
                    advisories_data[crop].append({
                        'date': row['date_str'],
                        'risk_level': row['risk_level'],
                        'advisory_text': row['advisory_text'],
                        'risk_tags': row['risk_tags']
                    })
        
        # Generate temperature chart
        temp_chart = generate_temperature_chart(forecast_df)
        
        # Generate precipitation chart
        precip_chart = generate_precipitation_chart(forecast_df)
        
        # Get today's weather data (first day of forecast)
        today_data = None
        if not forecast_df.empty:
            today_row = forecast_df.iloc[0]
            weathercode = today_row.get('weathercode', None)
            icon, condition = get_weather_condition(
                today_row['temp_max'], today_row['temp_min'],
                today_row['precipitation'], today_row['humidity_avg'],
                weathercode=weathercode
            )
            today_data = {
                'date': str(today_row['date_str']),
                'day_name': str(today_row['day_name']),
                'temp_max': float(round(today_row['temp_max'], 1)),
                'temp_min': float(round(today_row['temp_min'], 1)),
                'precipitation': float(round(today_row['precipitation'], 2)),
                'humidity_avg': float(round(today_row['humidity_avg'], 1)),
                'wind_speed_avg': float(round(today_row['wind_speed_avg'], 1)),
                'icon': icon,
                'condition': condition
            }
        
        return render_template('weather.html',
                             title=title,
                             forecast_data=forecast_data,
                             advisories_data=advisories_data,
                             temp_chart=temp_chart,
                             precip_chart=precip_chart,
                             today_data=today_data,
                             location="Ramanathapuram, Tamil Nadu",
                             ai_advice=get_ai_advice("weather", {"location": "Ramanathapuram"}, today_data, language=session.get('language', 'en')) if (today_data and session.get('ai_enabled', True)) else None)
    
    except Exception as e:
        print(f"Error in weather_forecast route: {str(e)}")
        import traceback
        traceback.print_exc()
        return render_template('weather.html',
                             title=title,
                             error=f"An error occurred: {str(e)}",
                             forecast_data=None)


def get_weather_icon_from_code(weathercode, for_chart=False):
    """
    Map WMO weather code to weather icon (Open-Meteo uses WMO codes)
    WMO Weather interpretation codes (WW):
    0 = Clear sky
    1,2,3 = Mainly clear, partly cloudy, overcast
    45,48 = Fog
    51,53,55 = Drizzle
    56,57 = Freezing drizzle
    61,63,65 = Rain
    66,67 = Freezing rain
    71,73,75 = Snow
    77 = Snow grains
    80,81,82 = Rain showers
    85,86 = Snow showers
    95 = Thunderstorm
    96,99 = Thunderstorm with hail
    
    Parameters:
    -----------
    for_chart : bool
        If True, returns Unicode symbols compatible with standard fonts
        If False, returns emoji for HTML display
    """
    if for_chart:
        # Use Unicode symbols that work with standard fonts in matplotlib
        icon_map = {
            0: "☀",   # Clear sky (U+2600)
            1: "☼",   # Mainly clear (U+263C)
            2: "☁",   # Partly cloudy (Changed from ⛅ to avoid glyph warning)
            3: "☁",   # Overcast (U+2601)
            45: "≡",  # Fog (U+2261)
            48: "≡",  # Depositing rime fog
            51: "☂",  # Light drizzle (U+2602)
            53: "☂",  # Moderate drizzle
            55: "☂",  # Dense drizzle
            56: "☃",  # Light freezing drizzle (U+2603)
            57: "☃",  # Dense freezing drizzle
            61: "☔",  # Slight rain (U+2614)
            63: "☔",  # Moderate rain
            65: "☔",  # Heavy rain
            66: "☃",  # Light freezing rain
            67: "☃",  # Heavy freezing rain
            71: "❄",  # Slight snow (U+2744)
            73: "❄",  # Moderate snow
            75: "❄",  # Heavy snow
            77: "❄",  # Snow grains
            80: "☂",  # Slight rain showers
            81: "☔",  # Moderate rain showers
            82: "☔",  # Violent rain showers
            85: "☃",  # Slight snow showers
            86: "☃",  # Heavy snow showers
            95: "⚡",  # Thunderstorm (U+26A1)
            96: "⚡",  # Thunderstorm with slight hail
            99: "⚡",  # Thunderstorm with heavy hail
        }
    else:
        # Use emoji for HTML display
        icon_map = {
            0: "☀️",   # Clear sky
            1: "🌤️",   # Mainly clear
            2: "⛅",   # Partly cloudy
            3: "☁️",   # Overcast
            45: "🌫️",  # Fog
            48: "🌫️",  # Depositing rime fog
            51: "🌦️",  # Light drizzle
            53: "🌦️",  # Moderate drizzle
            55: "🌦️",  # Dense drizzle
            56: "🌨️",  # Light freezing drizzle
            57: "🌨️",  # Dense freezing drizzle
            61: "🌧️",  # Slight rain
            63: "🌧️",  # Moderate rain
            65: "🌧️",  # Heavy rain
            66: "🌨️",  # Light freezing rain
            67: "🌨️",  # Heavy freezing rain
            71: "❄️",  # Slight snow
            73: "❄️",  # Moderate snow
            75: "❄️",  # Heavy snow
            77: "❄️",  # Snow grains
            80: "🌦️",  # Slight rain showers
            81: "🌧️",  # Moderate rain showers
            82: "🌧️",  # Violent rain showers
            85: "🌨️",  # Slight snow showers
            86: "🌨️",  # Heavy snow showers
            95: "⛈️",  # Thunderstorm
            96: "⛈️",  # Thunderstorm with slight hail
            99: "⛈️",  # Thunderstorm with heavy hail
        }
    return icon_map.get(weathercode, "☀" if for_chart else "☀️")  # Default


def get_weather_condition(temp_max, temp_min, precipitation, humidity, weathercode=None, for_chart=False):
    """Determine weather condition based on weathercode (preferred) or fallback to other parameters"""
    if weathercode is not None:
        icon = get_weather_icon_from_code(weathercode, for_chart=for_chart)
        # Get condition name based on code
        if weathercode == 0:
            condition = "Clear"
        elif weathercode in [1, 2]:
            condition = "Partly Cloudy"
        elif weathercode == 3:
            condition = "Overcast"
        elif weathercode in [45, 48]:
            condition = "Foggy"
        elif weathercode in [51, 53, 55, 56, 57]:
            condition = "Drizzle"
        elif weathercode in [61, 63, 65, 66, 67]:
            condition = "Rainy"
        elif weathercode in [71, 73, 75, 77, 85, 86]:
            condition = "Snowy"
        elif weathercode in [80, 81, 82]:
            condition = "Rain Showers"
        elif weathercode in [95, 96, 99]:
            condition = "Thunderstorm"
        else:
            condition = "Clear"
        return icon, condition
    
    # Fallback to old logic if weathercode not available
    if precipitation > 5:
        return "☔" if for_chart else "🌧️", "Rainy"
    elif precipitation > 0.5:
        return "☂" if for_chart else "🌦️", "Light Rain"
    elif humidity > 80:
        return "☁" if for_chart else "☁️", "Cloudy"
    elif temp_max > 35:
        return "☀" if for_chart else "☀️", "Sunny"
    elif temp_max > 25:
        return "☼" if for_chart else "🌤️", "Partly Cloudy"
    else:
        return "☁" if for_chart else "🌥️", "Cloudy"


def generate_temperature_chart(forecast_df):
    """Generate modern temperature chart with smooth curves, shaded area, and weather icons"""
    try:
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Convert date strings to numeric positions for smooth plotting
        x_positions = list(range(len(forecast_df)))
        x_labels = forecast_df['date_str'].tolist()
        
        # Create smooth curves using interpolation
        x_smooth = np.linspace(0, len(forecast_df)-1, 300)
        
        try:
            # Try to use scipy for smooth spline interpolation
            from scipy.interpolate import make_interp_spline
            spl_max = make_interp_spline(x_positions, forecast_df['temp_max'].tolist(), k=3)
            spl_min = make_interp_spline(x_positions, forecast_df['temp_min'].tolist(), k=3)
            y_max_smooth = spl_max(x_smooth)
            y_min_smooth = spl_min(x_smooth)
        except ImportError:
            # Fallback to numpy interpolation if scipy not available
            y_max_smooth = np.interp(x_smooth, x_positions, forecast_df['temp_max'].tolist())
            y_min_smooth = np.interp(x_smooth, x_positions, forecast_df['temp_min'].tolist())
        except Exception:
            # Fallback to linear interpolation if spline fails
            y_max_smooth = np.interp(x_smooth, x_positions, forecast_df['temp_max'].tolist())
            y_min_smooth = np.interp(x_smooth, x_positions, forecast_df['temp_min'].tolist())
        
        # Calculate temperature range and icon positioning FIRST
        temp_max_val = forecast_df['temp_max'].max()
        temp_min_val = forecast_df['temp_min'].min()
        temp_range = temp_max_val - temp_min_val
        icon_offset = max(2, temp_range * 0.08)  # Smaller, more controlled offset
        
        # Set y-axis limits to accommodate icons BEFORE any plotting
        y_min = temp_min_val - (temp_range * 0.15)
        y_max = temp_max_val + icon_offset + (temp_range * 0.1)
        ax.set_ylim(y_min, y_max)
        
        # Fill area between min and max with gradient
        ax.fill_between(x_smooth, y_min_smooth, y_max_smooth, 
                        alpha=0.3, color='#ff6b6b', label='Temperature Range')
        
        # Plot smooth curves
        ax.plot(x_smooth, y_max_smooth, linewidth=3, color='#ff6b6b', 
               label='Max Temperature', alpha=0.9)
        ax.plot(x_smooth, y_min_smooth, linewidth=3, color='#4ecdc4', 
               label='Min Temperature', alpha=0.9)
        
        # Add data point markers
        ax.scatter(x_positions, forecast_df['temp_max'].tolist(), 
                  s=80, color='#ff6b6b', zorder=5, edgecolors='white', linewidths=2)
        ax.scatter(x_positions, forecast_df['temp_min'].tolist(), 
                  s=80, color='#4ecdc4', zorder=5, edgecolors='white', linewidths=2)
        
        # Configure font for Unicode symbols in matplotlib
        try:
            # Try to use a font that supports Unicode symbols
            from matplotlib import font_manager
            # Use DejaVu Sans which supports many Unicode symbols
            prop = font_manager.FontProperties(family='DejaVu Sans', size=18)
        except:
            prop = None
        
        for i, (idx, row) in enumerate(forecast_df.iterrows()):
            weathercode = row.get('weathercode', None)
            icon, condition = get_weather_condition(
                row['temp_max'], row['temp_min'], 
                row['precipitation'], row['humidity_avg'],
                weathercode=weathercode,
                for_chart=True  # Use chart-compatible symbols
            )
            # Position icon above max temperature with controlled offset
            icon_y = row['temp_max'] + icon_offset
            if icon_y < y_max:  # Ensure icon is within chart bounds
                if prop:
                    ax.text(i, icon_y, icon, 
                           fontsize=18, ha='center', va='bottom', zorder=6, fontproperties=prop)
                else:
                    ax.text(i, icon_y, icon, 
                           fontsize=18, ha='center', va='bottom', zorder=6)
        
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Temperature (°C)', fontsize=12, fontweight='bold')
        # Title removed to avoid redundancy with HTML header
        ax.set_xticks(x_positions)
        ax.set_xticklabels(x_labels, rotation=45, ha='right')
        ax.legend(loc='best', fontsize=10, framealpha=0.9)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_facecolor('#fafafa')
        fig.patch.set_facecolor('white')
        plt.tight_layout()
        
        # Convert to base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=120, bbox_inches='tight', facecolor='white')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        plt.close()
        
        return img_base64
    except Exception as e:
        print(f"Error generating temperature chart: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def generate_precipitation_chart(forecast_df):
    """Generate precipitation chart with wind overlay and values above bars"""
    try:
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        x_positions = range(len(forecast_df))
        x_labels = forecast_df['date_str'].tolist()
        
        # Create precipitation bars
        bars = ax1.bar(x_positions, forecast_df['precipitation'], 
                      color='#3498db', alpha=0.7, edgecolor='#2980b9', 
                      linewidth=1.5, width=0.6, label='Precipitation')
        
        # Add precipitation values above bars
        max_precip = forecast_df['precipitation'].max()
        value_offset = max(1.0, max_precip * 0.1)  # Dynamic offset based on max precipitation
        
        for i, (idx, row) in enumerate(forecast_df.iterrows()):
            if row['precipitation'] > 0.1:  # Only show if significant precipitation
                ax1.text(i, row['precipitation'] + value_offset, f"{row['precipitation']:.1f}mm",
                        ha='center', va='bottom', fontsize=9, fontweight='bold', color='#2980b9')
        
        ax1.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Precipitation (mm)', fontsize=12, fontweight='bold', color='#2980b9')
        # Add 20% margin to top of y-axis to prevent label clipping
        ax1.margins(y=0.2)
        # Title removed to avoid redundancy with HTML header
        ax1.set_xticks(x_positions)
        ax1.set_xticklabels(x_labels, rotation=45, ha='right')
        ax1.tick_params(axis='y', labelcolor='#2980b9')
        ax1.grid(True, alpha=0.3, axis='y', linestyle='--')
        ax1.set_facecolor('#fafafa')
        
        # Create second y-axis for wind speed
        ax2 = ax1.twinx()
        
        # Plot wind speed as thin white line (outline) then colored line on top
        wind_values = forecast_df['wind_speed_avg'].tolist()
        ax2.plot(x_positions, wind_values, 
                color='white', linewidth=4, zorder=3, alpha=0.8)  # No label for outline
        wind_line = ax2.plot(x_positions, wind_values, 
                color='#e74c3c', linewidth=2, marker='o', markersize=6, 
                label='Wind Speed', zorder=4, markeredgecolor='white', markeredgewidth=1.5)
        
        ax2.set_ylabel('Wind Speed (km/h)', fontsize=12, fontweight='bold', color='#e74c3c')
        ax2.tick_params(axis='y', labelcolor='#e74c3c')
        
        # Combine legends (only show one wind speed entry)
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10, framealpha=0.9)
        
        fig.patch.set_facecolor('white')
        plt.tight_layout(pad=2.0)
        
        # Convert to base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=120, bbox_inches='tight', facecolor='white')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        plt.close()
        
        return img_base64
    except Exception as e:
        print(f"Error generating precipitation chart: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


# ===============================================================================================
# moved app.run to end







@app.route('/api/market-prices')
def api_market_prices():
    """
    Fetches market prices. 
    Uses MARKET_DATA_API_KEY if configured to fetch from external source (e.g. Data.gov.in),
    otherwise returns realistic simulated data for demonstration.
    """
    api_key = os.getenv("MARKET_DATA_API_KEY")
    
    # Real integration with Fallback
    if api_key:
        try:
            # Resource ID for Mandi Data (Daily Price). Note: Resource IDs change periodically.
            # We use a robust try-except to never break the frontend.
            url = f"https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?api-key={api_key}&format=json&limit=10"
            resp = requests.get(url, timeout=3)
            if resp.status_code == 200:
                data = resp.json()
                if 'records' in data:
                    real_pricing = []
                    for item in data['records']:
                        real_pricing.append({
                            "crop": f"{item.get('commodity')} ({item.get('district')})",
                            "price": item.get('modal_price')
                        })
                    if real_pricing:
                        return jsonify({"status": "success", "data": real_pricing})
        except Exception as e:
            print(f"Mandi API Error (Falling back to sim): {e}")

    # High-Fidelity Simulation
    import random
    pricing = [
        {"crop": "Wheat", "price": random.randint(2100, 2300)},
        {"crop": "Rice (Basmati)", "price": random.randint(3500, 4200)},
        {"crop": "Maize", "price": random.randint(1800, 2100)},
        {"crop": "Cotton", "price": random.randint(5500, 6200)},
        {"crop": "Sugarcane", "price": random.randint(280, 320)},
        {"crop": "Soybean", "price": random.randint(3800, 4200)},
        {"crop": "Gram", "price": random.randint(4800, 5200)},
        {"crop": "Mustard", "price": random.randint(4500, 4900)}
    ]
    return jsonify({"status": "success", "data": pricing})



@app.route('/api/satellite-health')
def api_satellite_health():
    from utils.agro_api import fetch_ndvi_data
    api_key = os.getenv("AGRO_MONITORING_API_KEY")
    
    lat = request.args.get('lat', 20.0)
    lon = request.args.get('lon', 80.0)
    
    data = fetch_ndvi_data(lat, lon, api_key)
    return jsonify({"status": "success", "data": data})



# --- GLOBAL INTELLIGENCE MODULE ---
@app.route('/global-command-center')
def global_command_center():
    return render_template('analytics_map.html', title='Global Intelligence Command Center')

@app.route('/api/analyze-region', methods=['POST'])
def api_analyze_region():
    data = request.json
    # Inject current language from session
    data['language'] = session.get('language', 'en')
    
    # Call the Simulated AI Brain
    from utils.smart_advisor import get_simulated_regional_insight
    response = get_simulated_regional_insight(data)
    
    return jsonify(response)


# --- IOT MODULE INTEGRATION ---
from flask_socketio import SocketIO
from iot import iot_bp, init_iot_socket

app.register_blueprint(iot_bp, url_prefix='/iot')

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading') # Threading mode for simple local dev without eventlet issues
init_iot_socket(socketio)

if __name__ == '__main__':
    print("--- DEBUG: Registered Routes ---")
    print(app.url_map)
    print("--------------------------------")
    # Use socketio.run instead of app.run
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True)
