from flask import Blueprint, request, jsonify
from db import get_db_connection
from .auth import token_required

students_bp = Blueprint('students', __name__)

@students_bp.route('/', methods=['GET'])
@token_required
def get_students(current_teacher):
    class_name = request.args.get('class_name')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = "SELECT * FROM students"
    params = []
    if class_name:
        query += " WHERE class_name = %s"
        params.append(class_name)
        
    cursor.execute(query, tuple(params))
    students = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(students)

@students_bp.route('/', methods=['POST'])
@token_required
def add_student(current_teacher):
    data = request.json
    name = data.get('name')
    dob = data.get('dob')
    gender = data.get('gender')
    contact_info = data.get('contact_info')
    enrollment_number = data.get('enrollment_number')
    class_name = data.get('class_name')
    
    if not name or not enrollment_number:
        return jsonify({'message': 'Name and Enrollment Number are required'}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO students (name, dob, gender, contact_info, enrollment_number, class_name)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (name, dob, gender, contact_info, enrollment_number, class_name))
        conn.commit()
        return jsonify({'message': 'Student added successfully'}), 201
    except Exception as e:
        return jsonify({'message': str(e)}), 400
    finally:
        cursor.close()
        conn.close()

@students_bp.route('/<int:id>', methods=['PUT'])
@token_required
def update_student(current_teacher, id):
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE students 
            SET name=%s, dob=%s, gender=%s, contact_info=%s, enrollment_number=%s, class_name=%s
            WHERE id=%s
        """, (data['name'], data['dob'], data['gender'], data['contact_info'], data['enrollment_number'], data['class_name'], id))
        conn.commit()
        return jsonify({'message': 'Student updated successfully'})
    except Exception as e:
        return jsonify({'message': str(e)}), 400
    finally:
        cursor.close()
        conn.close()

@students_bp.route('/<int:id>', methods=['DELETE'])
@token_required
def delete_student(current_teacher, id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id=%s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Student deleted successfully'})

@students_bp.route('/search', methods=['GET'])
@token_required
def search_students(current_teacher):
    query = request.args.get('q', '')
    class_name = request.args.get('class_name')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    sql = "SELECT * FROM students WHERE (name LIKE %s OR enrollment_number LIKE %s)"
    params = [f'%{query}%', f'%{query}%']
    
    if class_name:
        sql += " AND class_name = %s"
        params.append(class_name)
        
    cursor.execute(sql, tuple(params))
    students = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(students)
