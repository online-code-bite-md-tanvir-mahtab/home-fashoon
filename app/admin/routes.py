from datetime import datetime, timedelta
from flask import Blueprint, request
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
from app.models.models import Order
from app.models.models import Category
from .category_forms import CategoryForm
from flask import abort

from app.models.models import (
    Product,
    User,
    Order
)
from sqlalchemy import func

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
    

@admin_bp.route("/orders")
@login_required
def orders():

    admin_required()

    orders = Order.query.order_by(
        Order.created_at.desc()
    ).all()

    return render_template(
        "admin/orders.html",
        orders=orders
    )
    
    
@admin_bp.route("/orders/<int:id>")
@login_required
def order_detail(id):

    admin_required()

    order = Order.query.get_or_404(id)

    return render_template(
        "admin/order_detail.html",
        order=order
    )
    
    
@admin_bp.route(
    "/orders/<int:id>/status",
    methods=["POST"]
)
@login_required
def update_order_status(id):

    admin_required()

    order = Order.query.get_or_404(id)

    status = request.form.get(
        "status"
    )

    allowed_statuses = [
        "Pending",
        "Processing",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    if status in allowed_statuses:

        order.status = status

        db.session.commit()

    return redirect(
        url_for(
            "admin.order_detail",
            id=id
        )
    )
    
@admin_bp.route(
    "/categories/create",
    methods=["GET", "POST"]
)
@login_required
def create_category():

    admin_required()

    form = CategoryForm()

    if form.validate_on_submit():

        category = Category(
            name=form.name.data
        )

        db.session.add(category)
        db.session.commit()

        return redirect(
            url_for("admin.categories")
        )

    return render_template(
        "admin/create_category.html",
        form=form
    )
    
@admin_bp.route("/categories")
@login_required
def categories():

    admin_required()

    categories = Category.query.all()

    return render_template(
        "admin/categories.html",
        categories=categories
    )
    
@admin_bp.route("/dashboard")
@login_required
def dashboard():

    admin_required()

    total_products = Product.query.count()

    total_users = User.query.count()

    total_orders = Order.query.count()

    total_sales = db.session.query(
        func.sum(Order.total_price)
    ).scalar() or 0

    recent_orders = (
        Order.query
        .order_by(Order.created_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        total_products=total_products,
        total_users=total_users,
        total_orders=total_orders,
        total_sales=total_sales,
        recent_orders=recent_orders
    )
    
@admin_bp.route("/sales-data")
@login_required
def sales_data():

    admin_required()

    labels = []
    values = []

    for i in range(7):

        day = (
            datetime.utcnow().date()
            - timedelta(days=6-i)
        )

        total = (
            db.session.query(
                func.sum(Order.total_price)
            )
            .filter(
                func.date(Order.created_at)
                == day
            )
            .scalar()
        )

        labels.append(
            day.strftime("%d %b")
        )

        values.append(
            float(total or 0)
        )

    return {
        "labels": labels,
        "values": values
    }