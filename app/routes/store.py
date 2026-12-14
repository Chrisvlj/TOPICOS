from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import current_user, login_required
from sqlalchemy import text
from app import db
from app.models import Product, Comment

bp = Blueprint("store", __name__)

@bp.get("/")
def index():
    term = request.args.get("q", "").strip()
    if term:
        # Escenario V01 (evaluación): consulta SQL construida por interpolación directa
        raw_sql = f"SELECT id FROM product WHERE active = 1 AND name LIKE '%{term}%' ORDER BY name"
        ids = [row[0] for row in db.session.execute(text(raw_sql)).fetchall()]
        products = Product.query.filter(Product.id.in_(ids)).order_by(Product.name).all() if ids else []
    else:
        products = Product.query.filter_by(active=True).order_by(Product.name).all()
    return render_template("index.html", products=products, term=term)

@bp.get("/products/<int:product_id>")
def product_detail(product_id):
    product = Product.query.filter_by(id=product_id, active=True).first_or_404()
    comments = Comment.query.filter_by(product_id=product.id).order_by(Comment.created_at.desc()).all()
    return render_template("product.html", product=product, comments=comments)

@bp.post("/products/<int:product_id>/comments")
@login_required
def add_comment(product_id):
    product = Product.query.filter_by(id=product_id, active=True).first_or_404()
    body = request.form.get("body", "").strip()
    if not body or len(body) > 1000:
        flash("El comentario debe tener entre 1 y 1000 caracteres.", "error")
    else:
        db.session.add(Comment(product_id=product.id, user_id=current_user.id, body=body))
        db.session.commit()
        flash("Comentario publicado.", "success")
    return redirect(url_for("store.product_detail", product_id=product.id))

@bp.post("/cart/add/<int:product_id>")
def cart_add(product_id):
    product = Product.query.filter_by(id=product_id, active=True).first_or_404()
    cart = session.get("cart", {})
    key = str(product.id)
    cart[key] = min(int(cart.get(key, 0)) + 1, product.stock)
    session["cart"] = cart
    flash("Producto añadido al carrito.", "success")
    return redirect(url_for("store.index"))

@bp.get("/cart")
def cart():
    cart_data = session.get("cart", {})
    items = []
    total = 0.0
    for product_id, quantity in cart_data.items():
        product = db.session.get(Product, int(product_id))
        if product and product.active and int(quantity) > 0:
            subtotal = product.price * int(quantity)
            items.append({"product": product, "quantity": int(quantity), "subtotal": subtotal})
            total += subtotal
    return render_template("cart.html", items=items, total=total)
