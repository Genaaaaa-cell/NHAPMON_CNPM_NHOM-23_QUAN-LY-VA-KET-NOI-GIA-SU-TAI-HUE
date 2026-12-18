from flask import Blueprint, flash, render_template

from services.api_access import role_required
from services.catalog import page_data

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin")
@role_required("ADMIN")
def admin_dashboard():
    flash("Chào mừng đến Trang Quản trị HueUni.", "info")
    return render_template("index.html", **page_data())