from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
from flask_migrate import Migrate

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
def create_app(config_class=Config):
    app = Flask(__name__)

    app.config.from_object(config_class)
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Для доступа к этой странице нужно войти.'
    login_manager.login_message_category = 'warning'

    # --- ВОТ ЗДЕСЬ НУЖНА ФУНКЦИЯ ---
    # ВАЖНО: Импорт User делаем ВНУТРИ функции, чтобы избежать ошибки циклического импорта!
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        # Современный метод (без желтых предупреждений)
        return db.session.get(User, int(user_id))
    # -------------------------------

    # Регистрируем Blueprints (маршруты)
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    return app