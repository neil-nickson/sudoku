from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_bcrypt import Bcrypt
from config import Config
from models import db, User, GameProgress, CompletedLevel
from sudoku_generator import SudokuGenerator
import json
from functools import wraps

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
bcrypt = Bcrypt(app)

# Create tables
with app.app_context():
    db.create_all()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# ==================== ROUTES ====================

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))


@app.route('/login')
def login():
    if 'user_id' in session:
        return redirect(url_for('home'))
    return render_template('login.html')


@app.route('/home')
@login_required
def home():
    user = User.query.get(session['user_id'])
    return render_template('home.html', user=user)


@app.route('/levels')
@login_required
def levels():
    return render_template('levels.html')


@app.route('/easy')
@login_required
def easy():
    return render_template('easy.html')


@app.route('/medium')
@login_required
def medium():
    return render_template('medium.html')


@app.route('/hard')
@login_required
def hard():
    return render_template('hard.html')


@app.route('/expert')
@login_required
def expert():
    return render_template('expert.html')


# ==================== API ENDPOINTS ====================

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password required'}), 400
    
    # Check if user exists
    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email already registered'}), 400
    
    # Hash password and create user
    password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    new_user = User(email=email, password_hash=password_hash)
    
    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Registration successful'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Registration failed'}), 500


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password required'}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if user and bcrypt.check_password_hash(user.password_hash, password):
        session['user_id'] = user.id
        session['email'] = user.email
        session.permanent = True
        return jsonify({'success': True, 'message': 'Login successful'}), 200
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out'}), 200


@app.route('/api/generate-puzzle/<difficulty>', methods=['GET'])
@login_required
def generate_puzzle(difficulty):
    try:
        generator = SudokuGenerator()
        puzzle, solution = generator.generate_puzzle(difficulty)
        
        return jsonify({
            'success': True,
            'puzzle': puzzle,
            'solution': solution
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': 'Failed to generate puzzle'}), 500


@app.route('/api/save-progress', methods=['POST'])
@login_required
def save_progress():
    data = request.get_json()
    level = data.get('level')
    puzzle_state = data.get('puzzle_state')
    solution_state = data.get('solution_state')
    initial_state = data.get('initial_state')
    time_spent = data.get('time_spent', 0)
    
    user_id = session['user_id']
    
    try:
        # Check if progress exists
        progress = GameProgress.query.filter_by(user_id=user_id, level=level).first()
        
        if progress:
            progress.puzzle_state = json.dumps(puzzle_state)
            progress.solution_state = json.dumps(solution_state)
            progress.initial_state = json.dumps(initial_state)
            progress.time_spent = time_spent
        else:
            progress = GameProgress(
                user_id=user_id,
                level=level,
                puzzle_state=json.dumps(puzzle_state),
                solution_state=json.dumps(solution_state),
                initial_state=json.dumps(initial_state),
                time_spent=time_spent
            )
            db.session.add(progress)
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'Progress saved'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Failed to save progress'}), 500


@app.route('/api/load-progress/<level>', methods=['GET'])
@login_required
def load_progress(level):
    user_id = session['user_id']
    progress = GameProgress.query.filter_by(user_id=user_id, level=level).first()
    
    if progress:
        return jsonify({
            'success': True,
            'puzzle_state': json.loads(progress.puzzle_state),
            'solution_state': json.loads(progress.solution_state),
            'initial_state': json.loads(progress.initial_state),
            'time_spent': progress.time_spent
        }), 200
    else:
        return jsonify({'success': False, 'message': 'No saved progress'}), 404


@app.route('/api/complete-level', methods=['POST'])
@login_required
def complete_level():
    data = request.get_json()
    level = data.get('level')
    completion_time = data.get('completion_time')
    
    user_id = session['user_id']
    
    try:
        # Save completed level
        completed = CompletedLevel(
            user_id=user_id,
            level=level,
            completion_time=completion_time
        )
        db.session.add(completed)
        
        # Delete saved progress for this level
        GameProgress.query.filter_by(user_id=user_id, level=level).delete()
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'Level completed'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Failed to save completion'}), 500


@app.route('/api/get-completed-levels', methods=['GET'])
@login_required
def get_completed_levels():
    user_id = session['user_id']
    completed = CompletedLevel.query.filter_by(user_id=user_id).all()
    
    levels = [{'level': c.level, 'time': c.completion_time} for c in completed]
    
    return jsonify({'success': True, 'completed_levels': levels}), 200


@app.route('/api/delete-progress/<level>', methods=['DELETE'])
@login_required
def delete_progress(level):
    user_id = session['user_id']
    
    try:
        GameProgress.query.filter_by(user_id=user_id, level=level).delete()
        db.session.commit()
        return jsonify({'success': True, 'message': 'Progress deleted'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Failed to delete progress'}), 500


if __name__ == '__main__':
    app.run(debug=True)
