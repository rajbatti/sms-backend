from flask import Blueprint, request, jsonify
from db import get_db_connection

public_bp = Blueprint('public', __name__)

@public_bp.route('/courses', methods=['GET'])
def get_public_courses():
    class_name = request.args.get('class_name')
    if not class_name:
        return jsonify({'message': 'Class name is required'}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, title FROM courses WHERE class_name = %s", (class_name,))
    courses = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(courses)

@public_bp.route('/results', methods=['POST'])
def get_student_results():
    data = request.json
    enrollment_number = data.get('enrollment_number')
    dob = data.get('dob') # Format: YYYY-MM-DD
    class_name = data.get('class_name')
    course_id = data.get('course_id')
    
    if not enrollment_number or not dob or not class_name or not course_id:
        return jsonify({'message': 'Enrollment number, DOB, Class, and Course are required'}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # 1. Find student
    cursor.execute("SELECT id, name, enrollment_number, dob, class_name FROM students WHERE enrollment_number = %s AND dob = %s AND class_name = %s", (enrollment_number, dob, class_name))
    student = cursor.fetchone()
    
    if not student:
        cursor.close()
        conn.close()
        return jsonify({'message': 'Student not found or incorrect details'}), 404
        
    # 2. Get results for specific course
    cursor.execute("""
        SELECT r.marks_obtained, e.title as exam_title, e.type as exam_type, e.max_marks, c.title as course_title
        FROM results r
        JOIN exams e ON r.exam_id = e.id
        JOIN courses c ON e.course_id = c.id
        WHERE r.student_id = %s AND e.course_id = %s
    """, (student['id'], course_id))
    results = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return jsonify({
        'student': student,
        'results': results
    })
