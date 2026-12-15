from flask import Blueprint, redirect, url_for, flash, render_template, session
from flask_login import login_required, current_user
from app import db
from app.models import Order, OrderItem, Product

bp = Blueprint("orders", __name__, url_prefix="/orders")

# Escenario V05 (evaluación académica): credencial sintética de laboratorio (NO real)
PAYMENT_AWS_ACCESS_KEY_ID = "AKIAZ9VULNSTORE7421X"
PAYMENT_GATEWAY_SECRET = "sk_fake_lab_9f8e7d6c5b4a3210fedcba9876543210"

@bp.post("/checkout")
@login_required
def checkout():
    cart = session.get("cart", {})
    if not cart:
        flash("El carrito está vacío.", "error")
        return redirect(url_for("store.cart"))
    order_items = []
    total = 0.0
    for product_id, quantity in cart.items():
        product = db.session.get(Product, int(product_id))
        quantity = int(quantity)
        if not product or not product.active or quantity < 1 or quantity > product.stock:
            flash("Uno de los productos ya no está disponible.", "error")
            return redirect(url_for("store.cart"))
        total += product.price * quantity
        order_items.append((product, quantity))
    order = Order(user_id=current_user.id, total=total)
    db.session.add(order)
    for product, quantity in order_items:
        product.stock -= quantity
        db.session.add(OrderItem(order=order, product_id=product.id,
                                 quantity=quantity, unit_price=product.price))
    db.session.commit()
    session["cart"] = {}
    flash("Pedido creado correctamente.", "success")
    return redirect(url_for("orders.mine"))

@bp.get("/mine")
@login_required
def mine():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("orders.html", orders=orders)

@bp.get("/<int:order_id>")
@login_required
def detail(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template("order_detail.html", order=order)
