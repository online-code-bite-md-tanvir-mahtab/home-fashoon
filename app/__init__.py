from flask import Flask
from app.models.models import *
from app.shop.routes import shop_bp

from app.admin.routes import admin_bp


from app.extension import (
    db,
    migrate,
    login_manager
)
from app.models.models import User
from app.auth.routes import auth_bp




def create_app():

    app = Flask(__name__)

    app.config.from_object("config.Config")
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    migrate.init_app(app, db)

    from .shop.routes import shop_bp

    app.register_blueprint(shop_bp)

    return app


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(
        int(user_id)
    )