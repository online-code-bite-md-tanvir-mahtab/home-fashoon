from flask import Blueprint, render_template
from app.models.models import Product


shop_bp = Blueprint("shop", __name__)

@shop_bp.route("/")
def home():

    products = Product.query.all()

    return render_template(
        "shop/home.html",
        products=products
    )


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
        "image": "https://picsum.photos/600/700"
    }

    return render_template(
        "shop/product_detail.html",
        product=product
    )