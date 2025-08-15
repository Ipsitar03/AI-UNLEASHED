from flask import Flask, render_template, request
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

app = Flask(__name__)cd 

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

@app.route('/', methods=['GET', 'POST'])
def index():
    prediction = None
    if request.method == 'POST':
        # Get form inputs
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

    return render_template("index.html", prediction=prediction)
@app.route('/aboutus.html')
def aboutus():
    return render_template('aboutus.html')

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
def emergency():
    return render_template('emergency.html')

@app.route('/admin-login.html')
def admin_login():
    return render_template('admin-login.html')

@app.route('/admin.html')
def admin():
    return render_template('admin.html')

@app.route('/helpdesk.html')
def helpdesk():
    return render_template('helpdesk.html')

@app.route('/prebook.html')
def prebook():
    return render_template('prebook.html')

@app.route('/ambulance.html')
def ambulance():
    return render_template('ambulance.html')



if __name__ == '__main__':
    app.run(debug=True)
