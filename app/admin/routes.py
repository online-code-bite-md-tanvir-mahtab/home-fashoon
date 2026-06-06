from flask import Blueprint
from flask import (
    render_template,
    redirect,
    url_for
)

import os

from werkzeug.utils import secure_filename
from flask import current_app

from app.extension import db
from app.models.models import Product
from .forms import ProductForm

from flask_login import (
    login_required,
    current_user
)

from flask import abort

def admin_required():

    if not current_user.is_admin:
        abort(403)


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)



@admin_bp.route("/products/create", methods=["GET", "POST"])
def create_product():

    form = ProductForm()

    if form.validate_on_submit():

        filename = None

        if form.image.data:

            image = form.image.data

            filename = secure_filename(
                image.filename
            )

            image.save(
                os.path.join(
                    current_app.root_path,
                    "static",
                    "uploads",
                    filename
                )
            )

        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            stock=form.stock.data,
            image=filename
        )

        db.session.add(product)
        db.session.commit()

        return redirect(
            url_for("shop.home")
        )

    return render_template(
        "admin/create_product.html",
        form=form
    )


@admin_bp.route("/products")
@login_required
def products():
    admin_required()

    products = Product.query.all()

    return render_template(
        "admin/products.html",
        products=products
    )

@admin_bp.route(
    "/products/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_product(id):

    product = Product.query.get_or_404(id)

    form = ProductForm(obj=product)

    if form.validate_on_submit():

        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.stock = form.stock.data

        db.session.commit()

        return redirect(
            url_for("admin.products")
        )

    return render_template(
        "admin/create_product.html",
        form=form
    )

@admin_bp.route("/products/delete/<int:id>")
def delete_product(id):

    product = Product.query.get_or_404(id)

    db.session.delete(product)

    db.session.commit()

    return redirect(
        url_for("admin.products")
    )