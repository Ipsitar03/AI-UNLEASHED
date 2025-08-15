from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from flask_dance.contrib.google import make_google_blueprint, google
from pymongo import MongoClient
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')

# MongoDB setup
client = MongoClient(os.getenv('MONGO_URI', 'mongodb://localhost:27017/blood_donation'))
db = client.get_database()
users = db.users

# Flask-Login setup
login_manager = LoginManager(app)
login_manager.login_view = 'google.login'  # Points to Flask-Dance endpoint 

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.name = user_data.get('name')
        self.email = user_data.get('email')

@login_manager.user_loader
def load_user(user_id):
    user_data = users.find_one({'_id': user_id})
    return User(user_data) if user_data else None

# Google OAuth blueprint
# google_bp = make_google_blueprint(
#     client_id=os.getenv('GOOGLE_CLIENT_ID'),
#     client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
#     scope=["profile", "email"],
#     redirect_to='google_login'
# )
# app.register_blueprint(google_bp, url_prefix="/login")

google_bp = make_google_blueprint(
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    scope=["profile", "email"],
    redirect_to="google_login"    # Your route name
)
app.register_blueprint(google_bp, url_prefix="/login")

# Load data and train model
df = pd.read_csv("blood_stock_simulated.csv")
df['day'] = pd.to_datetime(df['date']).dt.day
df['month'] = pd.to_datetime(df['date']).dt.month
df = df.drop(columns='date')

X = df[['blood_group', 'donation_event', 'season', 'prev_day_stock', 'day', 'month']]
y = df['units_available']

categorical = ['blood_group', 'season']
preprocessor = ColumnTransformer([
    ('cat', OneHotEncoder(handle_unknown='ignore'), categorical)
], remainder='passthrough')

model = Pipeline([
    ('preprocessor', preprocessor),
    ('regressor', LinearRegression())
])

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model.fit(X_train, y_train)

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/predict', methods=['POST'])
def predict():
    if request.method == 'POST':
        blood_group = request.form['blood_group']
        donation_event = int(request.form['donation_event'])
        season = request.form['season']
        prev_day_stock = float(request.form['prev_day_stock'])
        day = int(request.form['day'])
        month = int(request.form['month'])

        input_df = pd.DataFrame([{
            'blood_group': blood_group,
            'donation_event': donation_event,
            'season': season,
            'prev_day_stock': prev_day_stock,
            'day': day,
            'month': month
        }])

        prediction = model.predict(input_df)[0]
        prediction = round(prediction, 2)
        
        return jsonify({'prediction': prediction})
    return jsonify({'error': 'Invalid request'})

# @app.route("/login/google/authorized")
# def google_login():
#     if not google.authorized:
#         return redirect(url_for("google.login"))
    
#     resp = google.get("/oauth2/v2/userinfo")
#     if not resp.ok:
#         return "Google login failed", 400
    
#     user_info = resp.json()
#     # Handle user creation/login here
#     return redirect(url_for("index"))


@app.route('/login/google')
def google_login():
    if not google.authorized:
        return redirect(url_for('google.login'))
    
    resp = google.get("/oauth2/v2/userinfo")
    if not resp.ok:
        return "Failed to fetch user info", 400
    
    user_info = resp.json()
    user_data = {
        'google_id': user_info['id'],
        'name': user_info['name'],
        'email': user_info['email'],
        'picture': user_info.get('picture'),
    }
    
    # Find or create user
    user = users.find_one({'google_id': user_info['id']})
    if not user:
        user_id = users.insert_one(user_data).inserted_id
        user = users.find_one({'_id': user_id})
    
    login_user(User(user))
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/auth/status')
def auth_status():
    return jsonify({
        'authenticated': current_user.is_authenticated,
        'user': {
            'name': current_user.name,
            'email': current_user.email,
            'role': current_user.role
        } if current_user.is_authenticated else None
    })

# All your existing routes
@app.route('/aboutus.html')
def aboutus():
    return render_template('aboutus.html')

@app.route('/registration.html')
# @login_required
def registration():
    return render_template('registration.html')

@app.route('/contact.html')
def contact():
    return render_template('contact.html')

@app.route('/whydonateblood.html')
def whydonateblood():
    return render_template('whydonateblood.html')

@app.route('/canyoudonate.html')
def canyoudonate():
    return render_template('canyoudonate.html')

@app.route('/emergency.html')
@login_required
def emergency():
    return render_template('emergency.html')

@app.route('/admin-login.html')
def admin_login():
    return render_template('admin-login.html')

@app.route('/admin.html')
@login_required
def admin():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    return render_template('admin.html')

@app.route('/helpdesk.html')
def helpdesk():
    return render_template('helpdesk.html')

@app.route('/prebook.html')
@login_required
def prebook():
    return render_template('prebook.html')

@app.route('/ambulance.html')
@login_required
def ambulance():
    return render_template('ambulance.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)