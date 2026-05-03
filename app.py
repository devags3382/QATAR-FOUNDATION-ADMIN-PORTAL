from flask import Flask
from flask_login import LoginManager
from models import db, Admin
import os

def create_app():
    app = Flask(__name__)
    
    # Secure secret key and DB configurations
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///qatar_admin.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize the database with the app
    db.init_app(app)
    
    # Setup Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login' # Define the route for unauthenticated access
    
    @login_manager.user_loader
    def load_user(user_id):
        # Fetch the user by ID
        return Admin.query.get(int(user_id))
        
    with app.app_context():
        # Import and register our routing logic
        from routes import routes_bp
        app.register_blueprint(routes_bp)

        # Initialize database tables
        db.create_all()
        
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
