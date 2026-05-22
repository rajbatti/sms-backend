from flask import Blueprint, request, jsonify
from db import get_db_connection
from .auth import token_required

attendance_bp = Blueprint('attendance', __name__)

@attendance_bp.route('/', methods=['POST'])
@token_required
def mark_attendance(current_teacher):
    data = request.json # List of attendance objects
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        for entry in data:
            cursor.execute("""
                INSERT INTO attendance (student_id, course_id, subject_id, date, status)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE status = VALUES(status)
            """, (entry['student_id'], entry['course_id'], entry['subject_id'], entry['date'], entry['status']))
        conn.commit()
        return jsonify({'message': 'Attendance marked successfully'})
    except Exception as e:
        return jsonify({'message': str(e)}), 400
    finally:
        cursor.close()
        conn.close()

@attendance_bp.route('/history', methods=['GET'])
@token_required
def get_attendance_history(current_teacher):
    course_id = request.args.get('course_id')
    subject_id = request.args.get('subject_id')
    date = request.args.get('date')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = "SELECT a.*, s.name as student_name FROM attendance a JOIN students s ON a.student_id = s.id WHERE 1=1"
    params = []
    if course_id:
        query += " AND a.course_id = %s"
        params.append(course_id)
    if subject_id:
        query += " AND a.subject_id = %s"
        params.append(subject_id)
    if date:
        query += " AND a.date = %s"
        params.append(date)
        
    cursor.execute(query, tuple(params))
    history = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(history)

@attendance_bp.route('/stats/<int:student_id>', methods=['GET'])
@token_required
def get_student_stats(current_teacher, student_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            COUNT(*) as total_days,
            SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) as present_days
        FROM attendance
        WHERE student_id = %s
    """, (student_id,))
    stats = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if stats['total_days'] > 0:
        stats['percentage'] = (stats['present_days'] / stats['total_days']) * 100
    else:
        stats['percentage'] = 0
        
    return jsonify(stats)

@attendance_bp.route('/report', methods=['GET'])
@token_required
def get_attendance_report(current_teacher):
    course_id = request.args.get('course_id')
    if not course_id:
        return jsonify({'message': 'Course ID is required'}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get all students enrolled in this course plus their attendance summary
    cursor.execute("""
        SELECT 
            s.id, s.name, s.enrollment_number,
            COUNT(a.id) as total_days,
            SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) as present_days
        FROM students s
        JOIN enrollments e ON s.id = e.student_id
        LEFT JOIN attendance a ON s.id = a.student_id AND a.course_id = e.course_id
        WHERE e.course_id = %s
        GROUP BY s.id
    """, (course_id,))
    
    report = cursor.fetchall()
    
    for row in report:
        if row['total_days'] > 0:
            row['percentage'] = round((row['present_days'] / row['total_days']) * 100, 2)
        else:
            row['percentage'] = 0
            
    cursor.close()
    conn.close()
    return jsonify(report)
