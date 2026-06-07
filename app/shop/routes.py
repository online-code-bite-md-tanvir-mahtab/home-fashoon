from app.models.models import Review, Wishlist
from flask import Blueprint, redirect, render_template, request, url_for
from app.models.models import Product
from flask import session
from .forms import CheckoutForm, ReviewForm
from app.extension import db

from flask_login import login_required, current_user

from app.models.models import Product, Order, OrderItem

from app.models.models import Wishlist

shop_bp = Blueprint("shop", __name__)


@shop_bp.route("/product/<int:id>")
def product_detail(id):

    product = {
        "id": id,
        "name": "Premium Hoodie",
        "price": 1290,
        "description": """
        Premium quality hoodie made with
        high-grade cotton fabric.
        """,
        "image": "https://picsum.photos/600/700",
    }
    reviews = (
        Review.query.filter_by(product_id=id).order_by(Review.created_at.desc()).all()
    )

    form = ReviewForm()

    return render_template(
        "shop/product_detail.html", product=product, reviews=reviews, form=form
    )


@shop_bp.route("/cart")
def cart():

    cart_items = session.get("cart", {})

    return render_template("shop/cart.html", cart_items=cart_items)


@shop_bp.route("/cart/add/<int:id>")
def add_to_cart(id):

    cart = session.get("cart", {})

    product = Product.query.get_or_404(id)

    product_id = str(product.id)

    if product_id in cart:

        cart[product_id]["quantity"] += 1

    else:

        cart[product_id] = {
            "name": product.name,
            "price": float(product.price),
            "quantity": 1,
        }

    session["cart"] = cart

    return redirect(url_for("shop.cart"))


@shop_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():

    cart = session.get("cart", {})

    if not cart:
        return redirect(url_for("shop.cart"))

    form = CheckoutForm()

    if form.validate_on_submit():

        total_price = 0

        order = Order(
            user_id=current_user.id,
            customer_name=form.customer_name.data,
            phone=form.phone.data,
            address=form.address.data,
        )

        db.session.add(order)
        db.session.flush()

        for product_id, item in cart.items():

            total = item["price"] * item["quantity"]

            total_price += total

            order_item = OrderItem(
                order_id=order.id,
                product_id=int(product_id),
                quantity=item["quantity"],
                price=item["price"],
            )

            db.session.add(order_item)

        order.total_price = total_price

        db.session.commit()

        session["cart"] = {}

        return redirect(url_for("shop.order_success", order_id=order.id))

    return render_template("shop/checkout.html", form=form)


@shop_bp.route("/order-success/<int:order_id>")
@login_required
def order_success(order_id):

    order = Order.query.get_or_404(order_id)

    return render_template("shop/order_success.html", order=order)


@shop_bp.route("/orders")
@login_required
def orders():

    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )

    return render_template("shop/orders.html", orders=orders)


from app.models.models import Product, Category


@shop_bp.route("/")
def home():

    search = request.args.get("q", "")

    category_id = request.args.get("category", type=int)

    products = Product.query

    if search:

        products = products.filter(Product.name.ilike(f"%{search}%"))

    if category_id:

        products = products.filter(Product.category_id == category_id)

    products = products.all()

    categories = Category.query.all()

    return render_template("shop/home.html", products=products, categories=categories)


@shop_bp.route("/wishlist/add/<int:id>")
@login_required
def add_to_wishlist(id):

    existing = Wishlist.query.filter_by(user_id=current_user.id, product_id=id).first()

    if not existing:

        wishlist = Wishlist(user_id=current_user.id, product_id=id)

        db.session.add(wishlist)
        db.session.commit()

    return redirect(request.referrer or url_for("shop.home"))


@shop_bp.route("/wishlist")
@login_required
def wishlist():

    items = Wishlist.query.filter_by(user_id=current_user.id).all()

    return render_template("shop/wishlist.html", items=items)


@shop_bp.route("/review/<int:id>", methods=["POST"])
@login_required
def add_review(id):

    form = ReviewForm()

    if form.validate_on_submit():

        review = Review(
            product_id=id,
            user_id=current_user.id,
            rating=form.rating.data,
            comment=form.comment.data,
        )

        db.session.add(review)
        db.session.commit()

    return redirect(url_for("shop.product_detail", id=id))
