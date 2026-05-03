from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from models import db, Admin, Opportunity

routes_bp = Blueprint('routes_bp', __name__)

@routes_bp.route('/', methods=['GET'])
def index():
    return jsonify({
        'status': 'success', 
        'message': 'Qatar Admin Backend API is running! Access the endpoints at /api/...'
    })

# --- Authentication Routes ---


@routes_bp.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json() or {}
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    if not name or not email or not password:
        return jsonify({'status': 'error', 'message': 'Missing required fields'}), 400
        
    if Admin.query.filter_by(email=email).first():
        return jsonify({'status': 'error', 'message': 'Email already registered'}), 400
        
    new_admin = Admin(full_name=name, email=email)
    new_admin.set_password(password)
    
    db.session.add(new_admin)
    db.session.commit()
    
    return jsonify({'status': 'success', 'message': 'Account created successfully'})

@routes_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')
    remember = data.get('remember', False)
    
    admin = Admin.query.filter_by(email=email).first()
    
    if not admin or not admin.check_password(password):
        return jsonify({'status': 'error', 'message': 'Invalid credentials'}), 401
        
    login_user(admin, remember=remember)
    return jsonify({'status': 'success', 'message': 'Login successful'})

@routes_bp.route('/api/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'status': 'success', 'message': 'Logged out successfully'})

@routes_bp.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json() or {}
    email = data.get('email')
    
    if email:
        # Security First: To prevent email enumeration, we always pretend it succeeded.
        admin = Admin.query.filter_by(email=email).first()
        if admin:
            # Simulate generating a token and logging the link to console
            reset_link = f"http://localhost:5000/reset-password?token=mock_token_for_{admin.id}"
            print(f"RESET LINK (to be sent to {email}): {reset_link}")
            
    return jsonify({'status': 'success', 'message': 'If the email exists, a reset link has been sent.'})


# --- Opportunity CRUD Routes ---

@routes_bp.route('/api/opportunities', methods=['GET'])
@login_required
def get_opportunities():
    # Only return opportunities owned by the current logged in Admin
    opportunities = Opportunity.query.filter_by(admin_id=current_user.id).all()
    results = []
    for opp in opportunities:
        results.append({
            'id': opp.id,
            'name': opp.name,
            'duration': opp.duration,
            'start_date': opp.start_date,
            'description': opp.description,
            'skills': opp.skills,
            'category': opp.category,
            'future_opportunities': opp.future_opportunities,
            'max_applicants': opp.max_applicants
        })
    return jsonify({'status': 'success', 'data': results})

@routes_bp.route('/api/opportunities', methods=['POST'])
@login_required
def add_opportunity():
    data = request.get_json() or {}
    
    name = data.get('name')
    if not name:
        return jsonify({'status': 'error', 'message': 'Name is required'}), 400
        
    new_opp = Opportunity(
        name=name,
        duration=data.get('duration'),
        start_date=data.get('start_date'),
        description=data.get('description'),
        skills=data.get('skills'),
        category=data.get('category'),
        future_opportunities=data.get('future_opportunities'),
        max_applicants=data.get('max_applicants'),
        admin_id=current_user.id
    )
    db.session.add(new_opp)
    db.session.commit()
    
    return jsonify({'status': 'success', 'message': 'Opportunity created successfully', 'id': new_opp.id})

@routes_bp.route('/api/opportunities/<int:opp_id>', methods=['GET'])
@login_required
def get_opportunity(opp_id):
    # Ensure they can only view details if they own it
    opp = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()
    if not opp:
        return jsonify({'status': 'error', 'message': 'Opportunity not found or access denied'}), 404
        
    return jsonify({
        'status': 'success',
        'data': {
            'id': opp.id,
            'name': opp.name,
            'duration': opp.duration,
            'start_date': opp.start_date,
            'description': opp.description,
            'skills': opp.skills,
            'category': opp.category,
            'future_opportunities': opp.future_opportunities,
            'max_applicants': opp.max_applicants
        }
    })

@routes_bp.route('/api/opportunities/<int:opp_id>', methods=['PUT'])
@login_required
def update_opportunity(opp_id):
    # Ensure they can only update if they own it
    opp = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()
    if not opp:
        return jsonify({'status': 'error', 'message': 'Opportunity not found or access denied'}), 404
        
    data = request.get_json() or {}
    
    if 'name' in data: opp.name = data['name']
    if 'duration' in data: opp.duration = data['duration']
    if 'start_date' in data: opp.start_date = data['start_date']
    if 'description' in data: opp.description = data['description']
    if 'skills' in data: opp.skills = data['skills']
    if 'category' in data: opp.category = data['category']
    if 'future_opportunities' in data: opp.future_opportunities = data['future_opportunities']
    if 'max_applicants' in data: opp.max_applicants = data['max_applicants']
    
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Opportunity updated successfully'})

@routes_bp.route('/api/opportunities/<int:opp_id>', methods=['DELETE'])
@login_required
def delete_opportunity(opp_id):
    # Ensure they can only delete if they own it
    opp = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()
    if not opp:
        return jsonify({'status': 'error', 'message': 'Opportunity not found or access denied'}), 404
        
    db.session.delete(opp)
    db.session.commit()
    
    return jsonify({'status': 'success', 'message': 'Opportunity deleted successfully'})
