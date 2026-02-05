from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import db, Assignment, Submission, Classroom, ClassroomMember, User, Notification
from datetime import datetime

assignments_bp = Blueprint('assignments', __name__)

def check_classroom_access(classroom_id, user_id):
    user = User.query.get(user_id)
    if user.role == 'admin':
        return True
    
    classroom = Classroom.query.get(classroom_id)
    if not classroom:
        return False
    
    if classroom.owner_id == user_id:
        return True
    
    membership = ClassroomMember.query.filter_by(
        classroom_id=classroom_id, user_id=user_id
    ).first()
    return membership is not None

@assignments_bp.route('/classroom/<classroom_id>', methods=['GET'])
@jwt_required()
def get_assignments(classroom_id):
    user_id = get_jwt_identity()
    
    if not check_classroom_access(classroom_id, user_id):
        return jsonify({'error': 'Not authorized to access this classroom'}), 403
    
    assignments = Assignment.query.filter_by(
        classroom_id=classroom_id
    ).order_by(Assignment.due_at.desc()).all()
    
    result = []
    for assignment in assignments:
        data = assignment.to_dict()
        submission = Submission.query.filter_by(
            assignment_id=assignment.id, student_id=user_id
        ).first()
        if submission:
            data['submission'] = submission.to_dict()
        else:
            data['submission'] = None
        result.append(data)
    
    return jsonify({'assignments': result}), 200

@assignments_bp.route('/<assignment_id>', methods=['GET'])
@jwt_required()
def get_assignment(assignment_id):
    user_id = get_jwt_identity()
    assignment = Assignment.query.get(assignment_id)
    
    if not assignment:
        return jsonify({'error': 'Assignment not found'}), 404
    
    if not check_classroom_access(assignment.classroom_id, user_id):
        return jsonify({'error': 'Not authorized to access this assignment'}), 403
    
    data = assignment.to_dict()
    
    user = User.query.get(user_id)
    if user.role in ['teacher', 'admin']:
        submissions = Submission.query.filter_by(assignment_id=assignment_id).all()
        data['submissions'] = [s.to_dict() for s in submissions]
    else:
        submission = Submission.query.filter_by(
            assignment_id=assignment_id, student_id=user_id
        ).first()
        data['submission'] = submission.to_dict() if submission else None
    
    return jsonify({'assignment': data}), 200

@assignments_bp.route('', methods=['POST'])
@jwt_required()
def create_assignment():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if user.role not in ['teacher', 'admin']:
        return jsonify({'error': 'Only teachers can create assignments'}), 403
    
    data = request.get_json()
    
    if not data.get('classroom_id') or not data.get('title'):
        return jsonify({'error': 'Classroom ID and title are required'}), 400
    
    classroom = Classroom.query.get(data['classroom_id'])
    if not classroom:
        return jsonify({'error': 'Classroom not found'}), 404
    
    if not check_classroom_access(data['classroom_id'], user_id):
        return jsonify({'error': 'Not authorized for this classroom'}), 403
    
    assignment = Assignment(
        classroom_id=data['classroom_id'],
        title=data['title'],
        description=data.get('description', ''),
        due_at=datetime.fromisoformat(data['due_at']) if data.get('due_at') else None,
        max_points=data.get('max_points', 100),
        attachments=data.get('attachments', []),
        created_by=user_id
    )
    
    db.session.add(assignment)
    db.session.commit()
    
    members = ClassroomMember.query.filter_by(classroom_id=data['classroom_id']).all()
    for member in members:
        if member.user_id != user_id:
            notification = Notification(
                user_id=member.user_id,
                title='New Assignment',
                body=f'New assignment "{assignment.title}" in {classroom.title}',
                notification_type='assignment',
                reference_id=assignment.id
            )
            db.session.add(notification)
    
    db.session.commit()
    
    return jsonify({'assignment': assignment.to_dict()}), 201

@assignments_bp.route('/<assignment_id>', methods=['PUT'])
@jwt_required()
def update_assignment(assignment_id):
    user_id = get_jwt_identity()
    assignment = Assignment.query.get(assignment_id)
    
    if not assignment:
        return jsonify({'error': 'Assignment not found'}), 404
    
    user = User.query.get(user_id)
    if assignment.created_by != user_id and user.role != 'admin':
        return jsonify({'error': 'Not authorized'}), 403
    
    data = request.get_json()
    
    if 'title' in data:
        assignment.title = data['title']
    if 'description' in data:
        assignment.description = data['description']
    if 'due_at' in data:
        assignment.due_at = datetime.fromisoformat(data['due_at']) if data['due_at'] else None
    if 'max_points' in data:
        assignment.max_points = data['max_points']
    if 'attachments' in data:
        assignment.attachments = data['attachments']
    
    db.session.commit()
    
    return jsonify({'assignment': assignment.to_dict()}), 200

@assignments_bp.route('/<assignment_id>', methods=['DELETE'])
@jwt_required()
def delete_assignment(assignment_id):
    user_id = get_jwt_identity()
    assignment = Assignment.query.get(assignment_id)
    
    if not assignment:
        return jsonify({'error': 'Assignment not found'}), 404
    
    user = User.query.get(user_id)
    if assignment.created_by != user_id and user.role != 'admin':
        return jsonify({'error': 'Not authorized'}), 403
    
    Submission.query.filter_by(assignment_id=assignment_id).delete()
    db.session.delete(assignment)
    db.session.commit()
    
    return jsonify({'message': 'Assignment deleted'}), 200

@assignments_bp.route('/<assignment_id>/submit', methods=['POST'])
@jwt_required()
def submit_assignment(assignment_id):
    user_id = get_jwt_identity()
    assignment = Assignment.query.get(assignment_id)
    
    if not assignment:
        return jsonify({'error': 'Assignment not found'}), 404
    
    if not check_classroom_access(assignment.classroom_id, user_id):
        return jsonify({'error': 'Not authorized to submit to this assignment'}), 403
    
    data = request.get_json() or {}
    
    submission = Submission.query.filter_by(
        assignment_id=assignment_id, student_id=user_id
    ).first()
    
    now = datetime.utcnow()
    status = 'submitted'
    if assignment.due_at and now > assignment.due_at:
        status = 'late'
    
    if submission:
        submission.attachments = data.get('attachments', [])
        submission.submitted_at = now
        submission.status = status
    else:
        submission = Submission(
            assignment_id=assignment_id,
            student_id=user_id,
            attachments=data.get('attachments', []),
            submitted_at=now,
            status=status
        )
        db.session.add(submission)
    
    db.session.commit()
    
    return jsonify({'submission': submission.to_dict()}), 200

@assignments_bp.route('/submissions/<submission_id>/grade', methods=['POST'])
@jwt_required()
def grade_submission(submission_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if user.role not in ['teacher', 'admin']:
        return jsonify({'error': 'Only teachers can grade submissions'}), 403
    
    submission = Submission.query.get(submission_id)
    if not submission:
        return jsonify({'error': 'Submission not found'}), 404
    
    assignment = Assignment.query.get(submission.assignment_id)
    if not check_classroom_access(assignment.classroom_id, user_id):
        return jsonify({'error': 'Not authorized to grade this submission'}), 403
    
    data = request.get_json()
    
    if 'score' not in data:
        return jsonify({'error': 'Score is required'}), 400
    
    if data['score'] < 0 or data['score'] > assignment.max_points:
        return jsonify({'error': f'Score must be between 0 and {assignment.max_points}'}), 400
    
    submission.score = data['score']
    submission.feedback = data.get('feedback', '')
    submission.graded_at = datetime.utcnow()
    submission.graded_by = user_id
    submission.status = 'graded'
    
    notification = Notification(
        user_id=submission.student_id,
        title='Assignment Graded',
        body=f'Your submission for "{assignment.title}" has been graded',
        notification_type='assignment',
        reference_id=assignment.id
    )
    db.session.add(notification)
    
    db.session.commit()
    
    return jsonify({'submission': submission.to_dict()}), 200
