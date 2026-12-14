from functools import wraps
from flask import Blueprint, abort, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Product, Order

bp = Blueprint("admin", __name__, url_prefix="/admin")

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped

@bp.get("/")
@admin_required
def dashboard():
    products = Product.query.order_by(Product.id.desc()).all()
    orders = Order.query.order_by(Order.created_at.desc()).limit(20).all()
    return render_template("admin.html", products=products, orders=orders)

@bp.post("/products")
@admin_required
def create_product():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    try:
        price = float(request.form.get("price", "0"))
        stock = int(request.form.get("stock", "0"))
    except ValueError:
        flash("Precio o inventario inválido.", "error")
        return redirect(url_for("admin.dashboard"))
    if not name or price < 0 or stock < 0:
        flash("Revisa los datos del producto.", "error")
        return redirect(url_for("admin.dashboard"))
    db.session.add(Product(name=name, description=description, price=price, stock=stock))
    db.session.commit()
    flash("Producto creado.", "success")
    return redirect(url_for("admin.dashboard"))
