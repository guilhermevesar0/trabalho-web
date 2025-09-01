from flask import Flask
from config import Config
from .extensions import db, login_manager, csrf, limiter
from .models.user import User
from .controllers import auth_controller, main_controller

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)


    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info' 

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    app.register_blueprint(auth_controller.auth_bp)
    app.register_blueprint(main_controller.main_bp)

    with app.app_context():
        db.create_all() 

    return app