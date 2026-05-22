from flask import Blueprint, request, jsonify
from db import get_db_connection
from .auth import token_required

exams_bp = Blueprint('exams', __name__)

@exams_bp.route('/', methods=['GET'])
@token_required
def get_exams(current_teacher):
    class_name = request.args.get('class_name')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = "SELECT * FROM exams"
    params = []
    if class_name:
        query += " WHERE class_name = %s"
        params.append(class_name)
        
    cursor.execute(query, tuple(params))
    exams = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(exams)

@exams_bp.route('/', methods=['POST'])
@token_required
def create_exam(current_teacher):
    data = request.json
    title = data.get('title')
    exam_type = data.get('type')
    course_id = data.get('course_id')
    max_marks = data.get('max_marks')
    class_name = data.get('class_name')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO exams (title, type, course_id, max_marks, class_name)
        VALUES (%s, %s, %s, %s, %s)
    """, (title, exam_type, course_id, max_marks, class_name))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Exam created successfully'})

@exams_bp.route('/<int:exam_id>', methods=['PUT'])
@token_required
def update_exam(current_teacher, exam_id):
    data = request.json
    title = data.get('title')
    exam_type = data.get('type')
    course_id = data.get('course_id')
    max_marks = data.get('max_marks')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE exams 
        SET title = %s, type = %s, course_id = %s, max_marks = %s
        WHERE id = %s
    """, (title, exam_type, course_id, max_marks, exam_id))
    conn.commit()
    
    if cursor.rowcount == 0:
        cursor.close()
        conn.close()
        return jsonify({'message': 'Exam not found'}), 404
        
    cursor.close()
    conn.close()
    return jsonify({'message': 'Exam updated successfully'})

@exams_bp.route('/<int:exam_id>/results', methods=['POST'])
@token_required
def enter_results(current_teacher, exam_id):
    results = request.json # List of {student_id, marks_obtained}
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        for res in results:
            cursor.execute("""
                INSERT INTO results (exam_id, student_id, marks_obtained)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE marks_obtained = VALUES(marks_obtained)
            """, (exam_id, res['student_id'], res['marks_obtained']))
        conn.commit()
        return jsonify({'message': 'Results updated successfully'})
    except Exception as e:
        return jsonify({'message': str(e)}), 400
    finally:
        cursor.close()
        conn.close()

@exams_bp.route('/course/<int:course_id>', methods=['GET'])
@token_required
def get_course_exams(current_teacher, course_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM exams WHERE course_id = %s", (course_id,))
    exams = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(exams)

@exams_bp.route('/<int:exam_id>/summary', methods=['GET'])
@token_required
def get_exam_summary(current_teacher, exam_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.*, s.name as student_name, e.max_marks
        FROM results r
        JOIN students s ON r.student_id = s.id
        JOIN exams e ON r.exam_id = e.id
        WHERE r.exam_id = %s
    """, (exam_id,))
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(results)
