from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash
)

from flask_login import (
    login_user,
    logout_user
)

from app.extension import db
from app.models.models import User

from .forms import (
    RegisterForm,
    LoginForm
)

auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/auth"
)

@auth_bp.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    form = RegisterForm()

    if form.validate_on_submit():

        user = User(
            username=form.username.data,
            email=form.email.data
        )

        user.set_password(
            form.password.data
        )

        db.session.add(user)
        db.session.commit()

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "auth/register.html",
        form=form
    )
    
    
@auth_bp.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data
        ).first()

        if user and user.check_password(
            form.password.data
        ):

            login_user(user)

            flash("Login successful")

            return redirect(
                url_for("shop.home")
            )
        flash("Invalid email or password")
            

    return render_template(
        "auth/login.html",
        form=form
    )
    
    
@auth_bp.route("/logout")
def logout():

    logout_user()

    return redirect(
        url_for("shop.home")
    )