from flask import Blueprint, request, jsonify, current_app
import bcrypt
import jwt
import datetime
from functools import wraps
from db import get_db_connection

auth_bp = Blueprint('auth', __name__)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(" ")[1]
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            current_teacher = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
        except:
            return jsonify({'message': 'Token is invalid!'}), 401
            
        return f(current_teacher, *args, **kwargs)
    
    return decorated

@auth_bp.route('/register', methods=['POST'])
def register():
    # Helper to create initial teacher if needed
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'message': 'Username and password required'}), 400
        
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    conn = get_db_connection()
    if conn is None:
        return jsonify({'message': 'Database connection error'}), 500
        
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO teachers (username, password_hash) VALUES (%s, %s)", (username, hashed_password))
        conn.commit()
        return jsonify({'message': 'Teacher registered successfully'}), 201
    except Exception as e:
        return jsonify({'message': str(e)}), 400
    finally:
        cursor.close()
        conn.close()

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'message': 'Username and password required'}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM teachers WHERE username = %s", (username,))
    teacher = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if teacher and bcrypt.checkpw(password.encode('utf-8'), teacher['password_hash'].encode('utf-8')):
        token = jwt.encode({
            'user_id': teacher['id'],
            'username': teacher['username'],
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, current_app.config['SECRET_KEY'], algorithm="HS256")
        
        return jsonify({'token': token, 'username': teacher['username']})
    
    return jsonify({'message': 'Invalid credentials'}), 401
