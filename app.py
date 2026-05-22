from flask import Flask, jsonify
from flask_cors import CORS
import os
from datetime import timedelta

# Import routes (we will create these next)
from routes.auth import auth_bp
from routes.students import students_bp
from routes.courses import courses_bp
from routes.attendance import attendance_bp
from routes.exams import exams_bp
from routes.public import public_bp

app = Flask(__name__)
CORS(app) # Enable CORS for all routes

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-123')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(students_bp, url_prefix='/api/students')
app.register_blueprint(courses_bp, url_prefix='/api/courses')
app.register_blueprint(attendance_bp, url_prefix='/api/attendance')
app.register_blueprint(exams_bp, url_prefix='/api/exams')
app.register_blueprint(public_bp, url_prefix='/api/public')

@app.route('/')
def index():
    return jsonify({"message": "Teacher-Driven SMS API is running."})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
