from flask import Blueprint, flash, redirect, render_template, request, url_for

from services.admin_service import (
    build_admin_dashboard_data,
    normalize_status_filter,
    review_tutor_card,
)
from services.api_access import role_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin", methods=["GET"])
@role_required("ADMIN")
def admin_dashboard():
    status_filter = normalize_status_filter(request.args.get("status"))
    search_q = (request.args.get("q") or "").strip()
    data = build_admin_dashboard_data(status_filter=status_filter, q=search_q)
    return render_template("admin_dashboard.html", **data)


@admin_bp.route("/admin/tutors/<int:tutor_id>/verify", methods=["POST"])
@role_required("ADMIN")
def verify_tutor(tutor_id):
    decision = (request.form.get("decision") or request.form.get("action") or "").strip().upper()
    return_status = normalize_status_filter(request.form.get("return_status"))
    return_q = (request.form.get("return_q") or "").strip()

    ok, msg, _ = review_tutor_card(tutor_id, decision)
    flash(msg, "success" if ok else "danger")

    redirect_kwargs = {"status": return_status}
    if return_q:
        redirect_kwargs["q"] = return_q
    return redirect(url_for("admin.admin_dashboard", **redirect_kwargs))
