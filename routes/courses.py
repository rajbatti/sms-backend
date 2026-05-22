from flask import Blueprint, request, jsonify
from db import get_db_connection
from .auth import token_required

courses_bp = Blueprint('courses', __name__)

@courses_bp.route('/', methods=['GET'])
@token_required
def get_courses(current_teacher):
    class_name = request.args.get('class_name')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = "SELECT * FROM courses"
    params = []
    if class_name:
        query += " WHERE class_name = %s"
        params.append(class_name)
        
    cursor.execute(query, tuple(params))
    courses = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(courses)

@courses_bp.route('/', methods=['POST'])
@token_required
def create_course(current_teacher):
    data = request.json
    title = data.get('title')
    description = data.get('description')
    class_name = data.get('class_name')
    teacher_id = current_teacher['user_id']
    
    if not title:
        return jsonify({'message': 'Course title is required'}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO courses (title, description, teacher_id, class_name) VALUES (%s, %s, %s, %s)", (title, description, teacher_id, class_name))
    conn.commit()
    cursor.close()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Course created successfully'}), 201

@courses_bp.route('/<int:course_id>', methods=['PUT'])
@token_required
def update_course(current_teacher, course_id):
    data = request.json
    title = data.get('title')
    description = data.get('description')
    
    if not title:
        return jsonify({'message': 'Course title is required'}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE courses 
        SET title = %s, description = %s 
        WHERE id = %s AND teacher_id = %s
    """, (title, description, course_id, current_teacher['user_id']))
    conn.commit()
    
    if cursor.rowcount == 0:
        cursor.close()
        conn.close()
        return jsonify({'message': 'Course not found or unauthorized'}), 404
        
    cursor.close()
    conn.close()
    return jsonify({'message': 'Course updated successfully'})

# Add Subject to Course
@courses_bp.route('/<int:course_id>/subjects', methods=['POST'])
@token_required
def add_subject(current_teacher, course_id):
    data = request.json
    title = data.get('title')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO subjects (title, course_id) VALUES (%s, %s)", (title, course_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Subject added successfully'})

# Enroll Student in Course
@courses_bp.route('/<int:course_id>/enroll', methods=['POST'])
@token_required
def enroll_student(current_teacher, course_id):
    student_id = request.json.get('student_id')
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)", (student_id, course_id))
        conn.commit()
        return jsonify({'message': 'Student enrolled successfully'})
    except:
        return jsonify({'message': 'Already enrolled or invalid IDs'}), 400
    finally:
        cursor.close()
        conn.close()

# View Students per Course
@courses_bp.route('/<int:course_id>/students', methods=['GET'])
@token_required
def get_course_students(current_teacher, course_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.* FROM students s
        JOIN enrollments e ON s.id = e.student_id
        WHERE e.course_id = %s
    """, (course_id,))
    students = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(students)
