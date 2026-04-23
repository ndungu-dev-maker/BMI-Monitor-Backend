from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Measurement
import matplotlib.pyplot as plt
import io
from flask import send_file
import os


app = Flask(__name__)

CORS(app)

# Database Config

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create database tables

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return "BMI Monitor Backend Running"

# 🚀 REGISTER USER

@app.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    email = data.get("email")
    password = data.get("password")
    height = data.get("height")

    # Check if user exists

    existing_user = User.query.filter_by(
        email=email
    ).first()

    if existing_user:
        return jsonify({
            "message": "User already exists"
        }), 400

    # Hash password

    hashed_password = generate_password_hash(
        password
    )

    # Create new user

    new_user = User(
        email=email,
        password=hashed_password,
        height=height
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "User registered successfully"
    })

# 🚀 LOGIN USER

@app.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    # Find user

    user = User.query.filter_by(
        email=email
    ).first()

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    # Check password

    if not check_password_hash(
        user.password,
        password
    ):
        return jsonify({
            "message": "Invalid password"
        }), 401

    return jsonify({
        "message": "Login successful",
        "user_id": user.id
    })

# 🚀 ADD BMI MEASUREMENT

@app.route("/add-measurement", methods=["POST"])
def add_measurement():

    data = request.get_json()

    user_id = data.get("user_id")
    weight = data.get("weight")
    date = data.get("date")

    # Find user

    user = User.query.get(user_id)

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    if not user.height:
        return jsonify({
            "message": "User height not set"
        }), 400

    # Calculate BMI

    height_m = user.height / 100

    bmi = weight / (height_m ** 2)

    # Determine BMI category

    if bmi < 18.5:
        category = "Underweight"

    elif bmi < 25:
        category = "Normal weight"

    elif bmi < 30:
        category = "Overweight"

    else:
        category = "Obese"

    # Save measurement

    new_measurement = Measurement(
        user_id=user_id,
        weight=weight,
        bmi=bmi,
        date=date
    )

    db.session.add(new_measurement)
    db.session.commit()

    return jsonify({
        "message": "Measurement added successfully",
        "bmi": round(bmi, 2),
        "category": category
    })

# 🚀 GET USER MEASUREMENTS

@app.route("/measurements/<int:user_id>", methods=["GET"])
def get_measurements(user_id):

    measurements = Measurement.query.filter_by(
        user_id=user_id
    ).all()

    result = []

    for m in measurements:

        result.append({
            "weight": m.weight,
            "bmi": round(m.bmi, 2),
            "date": m.date
        })

    return jsonify(result)

# 🚀 GENERATE BMI GRAPH

@app.route("/bmi-graph/<int:user_id>", methods=["GET"])
def bmi_graph(user_id):

    measurements = Measurement.query.filter_by(
        user_id=user_id
    ).all()

    if not measurements:
        return jsonify({
            "message": "No data found"
        }), 404

    dates = []
    bmi_values = []

    for m in measurements:
        dates.append(m.date)
        bmi_values.append(m.bmi)

    # Create plot

    plt.figure()

    plt.plot(
        dates,
        bmi_values,
        marker='o'
    )

    plt.title("BMI Trend Over Time")

    plt.xlabel("Date")

    plt.ylabel("BMI")

    plt.xticks(rotation=45)

    plt.tight_layout()

    # Save image to memory

    img = io.BytesIO()

    plt.savefig(
        img,
        format='png'
    )

    img.seek(0)

    plt.close()

    return send_file(
        img,
        mimetype='image/png'
    )

# 🚀 GENERATE WEIGHT GRAPH

@app.route("/weight-graph/<int:user_id>", methods=["GET"])
def weight_graph(user_id):

    measurements = Measurement.query.filter_by(
        user_id=user_id
    ).all()

    if not measurements:
        return jsonify({
            "message": "No data found"
        }), 404

    dates = []
    weights = []

    for m in measurements:
        dates.append(m.date)
        weights.append(m.weight)

    # Create plot

    plt.figure()

    plt.plot(
        dates,
        weights,
        marker='o'
    )

    plt.title("Weight Trend Over Time")

    plt.xlabel("Date")

    plt.ylabel("Weight (kg)")

    plt.xticks(rotation=45)

    plt.tight_layout()

    # Save image

    img = io.BytesIO()

    plt.savefig(
        img,
        format='png'
    )

    img.seek(0)

    plt.close()

    return send_file(
        img,
        mimetype='image/png'
    )




if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )
