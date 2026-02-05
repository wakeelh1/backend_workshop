from flask import Flask, jsonify, render_template, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from datetime import timedelta
import os

def create_app():
    app = Flask(__name__, 
                template_folder='templates',
                static_folder='static',
                static_url_path='/static')
    
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'workshop-secret-key')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)
    
    CORS(app, origins="*", supports_credentials=True)
    
    from backend.models import db
    db.init_app(app)
    
    jwt = JWTManager(app)
    
    from backend.routes.auth import auth_bp
    from backend.routes.classrooms import classrooms_bp
    from backend.routes.assignments import assignments_bp
    from backend.routes.meetings import meetings_bp
    from backend.routes.admin import admin_bp
    from backend.routes.notifications import notifications_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(classrooms_bp, url_prefix='/api/classrooms')
    app.register_blueprint(assignments_bp, url_prefix='/api/assignments')
    app.register_blueprint(meetings_bp, url_prefix='/api/meetings')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
    
    @app.route('/api/health')
    def health():
        return jsonify({'status': 'healthy'}), 200
    
    @app.route('/')
    def index():
        response = app.make_response(render_template('index.html'))
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    
    with app.app_context():
        db.create_all()
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
