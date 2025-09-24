"""
Routes for CodeMentor AI
"""

from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from .database import get_db
from .ai_engine import analyzer
from .utils import generate_educational_feedback, generate_next_steps, calculate_user_progress
import json
from datetime import datetime, timedelta
from werkzeug.security import check_password_hash, generate_password_hash

# Create blueprints
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)
auth_bp = Blueprint('auth', __name__)

# Main routes
@main_bp.route('/')
def home():
    return render_template('index.html')

@main_bp.route('/editor')
def editor():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return render_template('editor.html', user=session)

@main_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('user_role') == 'teacher':
        return render_template('teacher_dashboard.html', user=session)
    else:
        return render_template('student_dashboard.html', user=session)

# Authentication routes
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        try:
            data = request.get_json()
            email = data.get('email', '').strip().lower()
            password = data.get('password', '')
            
            if not email or not password:
                return jsonify({'success': False, 'message': 'Email and password required'})
            
            db = get_db()
            user = db.execute(
                "SELECT * FROM users WHERE LOWER(email) = ?", 
                (email,)
            ).fetchone()
            
            if user and check_password_hash(user['password'], password):
                # Update last active
                db.execute(
                    "UPDATE users SET last_active = ? WHERE id = ?",
                    (datetime.now(), user['id'])
                )
                db.commit()
                
                # Set session with debugging
                session['user_id'] = user['id']
                session['user_email'] = user['email']
                session['user_name'] = user['name']
                session['user_role'] = user['role']
                session['user_skill_level'] = user['skill_level']
                
                # Debug print to console
                print(f"🔐 Login successful: {user['email']} as {user['role']}")
                
                return jsonify({
                    'success': True,
                    'user': {
                        'id': user['id'],
                        'name': user['name'],
                        'role': user['role'],
                        'skill_level': user['skill_level']
                    }
                })
            else:
                return jsonify({'success': False, 'message': 'Invalid email or password'})
                
        except Exception as e:
            return jsonify({'success': False, 'message': f'Login failed: {str(e)}'})
    
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            data = request.get_json()
            name = data.get('name', '').strip()
            email = data.get('email', '').strip().lower()
            password = data.get('password', '')
            role = data.get('role', 'student')
            
            if not all([name, email, password]):
                return jsonify({'success': False, 'message': 'All fields are required'})
            
            db = get_db()
            
            # Check if user exists
            existing = db.execute("SELECT id FROM users WHERE LOWER(email) = ?", (email,)).fetchone()
            if existing:
                return jsonify({'success': False, 'message': 'Email already registered'})
            
            # Create user with hashed password
            hashed = generate_password_hash(password)
            cursor = db.execute('''
                INSERT INTO users (name, email, password, role, created_at, last_active) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, email, hashed, role, datetime.now(), datetime.now()))
            
            user_id = cursor.lastrowid
            db.commit()
            
            # Set session with proper role
            session['user_id'] = user_id
            session['user_email'] = email
            session['user_name'] = name
            session['user_role'] = role  # This should properly set teacher or student
            session['user_skill_level'] = 1
            
            return jsonify({
                'success': True,
                'user': {'id': user_id, 'name': name, 'role': role, 'skill_level': 1}
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': f'Registration failed: {str(e)}'})
    
    return render_template('register.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.home'))

# API routes
@api_bp.route('/analyze', methods=['POST'])
def analyze_code():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        code = data.get('code', '').strip()
        language = data.get('language', 'python').lower()
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        # Perform analysis
        analysis = analyzer.analyze_code(code, language)
        
        # Ensure analysis is not None
        if analysis is None:
            analysis = {
                'has_errors': False,
                'errors': [],
                'warnings': [],
                'suggestions': ['Analysis completed successfully.'],
                'smart_insights': [],
                'language': language,
                'complexity': 'medium',
                'line_count': len([l for l in code.split('\n') if l.strip()])
            }
        
        # Save to database
        db = get_db()
        db.execute('''
            INSERT INTO submissions 
            (user_id, code, language, analysis, has_errors, error_count, created_at) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            session['user_id'],
            code,
            language,
            json.dumps(analysis),
            analysis.get('has_errors', False),
            len(analysis.get('errors', [])),
            datetime.now()
        ))
        
        # Update user stats
        db.execute('''
            UPDATE users SET 
                total_submissions = total_submissions + 1,
                last_active = ?
            WHERE id = ?
        ''', (datetime.now(), session['user_id']))
        
        db.commit()
        
        # Add educational feedback
        analysis['feedback'] = generate_educational_feedback(analysis, session.get('user_skill_level', 1))
        analysis['next_steps'] = generate_next_steps(analysis)
        
        return jsonify(analysis)
        
    except Exception as e:
        return jsonify({
            'error': f'Analysis failed: {str(e)}',
            'has_errors': True,
            'errors': [{'line': 1, 'message': f'System error: {str(e)}', 'type': 'system'}],
            'warnings': [],
            'suggestions': ['Please try again or contact support.'],
            'language': language
        }), 500

@api_bp.route('/hint', methods=['POST'])
def get_hint():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        code = data.get('code', '')
        error_message = data.get('error', '')
        language = data.get('language', 'python')
        
        hint = analyzer.generate_hint(code, error_message, language)
        
        return jsonify({'hint': hint})
        
    except Exception as e:
        return jsonify({
            'hint': f'Unable to generate hint: {str(e)}. Please review your code carefully.'
        })

@api_bp.route('/progress')
def get_progress():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        db = get_db()
        
        # Get user data
        user = db.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get recent submissions
        submissions = db.execute('''
            SELECT * FROM submissions 
            WHERE user_id = ? 
            ORDER BY created_at DESC 
            LIMIT 20
        ''', (session['user_id'],)).fetchall()
        
        # Convert to list for processing
        submissions_data = []
        for sub in submissions:
            try:
                analysis = json.loads(sub['analysis']) if sub['analysis'] else {}
            except:
                analysis = {}
            
            submissions_data.append({
                'has_errors': sub['has_errors'],
                'error_count': sub['error_count'],
                'language': sub['language'],
                'created_at': sub['created_at'],
                'analysis': analysis
            })
        
        # Calculate progress
        progress_metrics = calculate_user_progress(submissions_data)
        
        # Recent activity
        recent_activity = []
        for sub in submissions_data[:5]:
            recent_activity.append({
                'date': sub['created_at'],
                'language': sub['language'],
                'has_errors': sub['has_errors'],
                'error_count': sub['error_count']
            })
        
        return jsonify({
            'user_id': user['id'],
            'skill_level': progress_metrics['skill_level'],
            'total_submissions': user['total_submissions'],
            'success_rate': progress_metrics['success_rate'],
            'improvement_trend': progress_metrics['improvement_trend'],
            'strengths': progress_metrics['strengths'],
            'areas_for_improvement': progress_metrics['areas_for_improvement'],
            'recent_activity': recent_activity,
            'last_active': user['last_active']
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get progress: {str(e)}'}), 500

@api_bp.route('/teacher/analytics')
def teacher_analytics():
    if 'user_id' not in session or session.get('user_role') != 'teacher':
        return jsonify({'error': 'Not authorized'}), 403
    
    try:
        db = get_db()
        
        # Get student statistics
        students = db.execute('''
            SELECT u.*, 
                   COUNT(s.id) as submission_count,
                   AVG(CASE WHEN s.has_errors = 0 THEN 1.0 ELSE 0.0 END) * 100 as success_rate,
                   MAX(s.created_at) as last_submission
            FROM users u
            LEFT JOIN submissions s ON u.id = s.user_id
            WHERE u.role = 'student'
            GROUP BY u.id
            ORDER BY u.last_active DESC
        ''').fetchall()
        
        # Get error patterns
        error_patterns = db.execute('''
            SELECT error_type, error_message, language, frequency, last_seen
            FROM error_patterns
            ORDER BY frequency DESC
            LIMIT 10
        ''').fetchall()
        
        # Calculate metrics
        total_students = len(students)
        active_students = len([s for s in students if s['submission_count'] > 0])
        total_submissions = sum(s['submission_count'] for s in students)
        avg_success_rate = sum(s['success_rate'] or 0 for s in students) / max(total_students, 1)
        
        return jsonify({
            'overview': {
                'total_students': total_students,
                'active_students': active_students,
                'total_submissions': total_submissions,
                'average_success_rate': round(avg_success_rate, 1)
            },
            'students': [dict(student) for student in students],
            'error_patterns': [dict(error) for error in error_patterns],
            'common_errors': [
                {
                    'error': f"{error['error_type']}: {error['error_message']}", 
                    'count': error['frequency'],
                    'language': error['language']
                } 
                for error in error_patterns[:5]
            ]
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get analytics: {str(e)}'}), 500