from flask import Blueprint, flash, redirect, render_template, request, url_for

from services.admin_service import (
    build_admin_dashboard_data,
    normalize_admin_tab,
    normalize_payment_filter,
    normalize_status_filter,
    review_tutor_card,
    update_class_payment_status,
)
from services.api_access import role_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin", methods=["GET"])
@role_required("ADMIN")
def admin_dashboard():
    active_tab = normalize_admin_tab(request.args.get("tab"))
    status_filter = normalize_status_filter(request.args.get("status"))
    search_q = (request.args.get("q") or "").strip()
    payment_filter = normalize_payment_filter(request.args.get("payment_status"))
    tuition_q = (request.args.get("tuition_q") or "").strip()

    data = build_admin_dashboard_data(
        status_filter=status_filter,
        q=search_q,
        active_tab=active_tab,
        payment_filter=payment_filter,
        tuition_q=tuition_q,
    )
    return render_template("admin_dashboard.html", **data)


@admin_bp.route("/admin/tutors/<int:tutor_id>/verify", methods=["POST"])
@role_required("ADMIN")
def verify_tutor(tutor_id):
    decision = (request.form.get("decision") or request.form.get("action") or "").strip().upper()
    return_status = normalize_status_filter(request.form.get("return_status"))
    return_q = (request.form.get("return_q") or "").strip()

    ok, msg, _ = review_tutor_card(tutor_id, decision)
    flash(msg, "success" if ok else "danger")

    redirect_kwargs = {"tab": "tutors", "status": return_status}
    if return_q:
        redirect_kwargs["q"] = return_q
    return redirect(url_for("admin.admin_dashboard", **redirect_kwargs))


@admin_bp.route("/admin/classes/<int:class_id>/payment", methods=["POST"])
@role_required("ADMIN")
def update_payment_status(class_id):
    next_status = (request.form.get("payment_status") or request.form.get("status") or "").strip().upper()
    return_payment_filter = normalize_payment_filter(request.form.get("return_payment_status"))
    return_tuition_q = (request.form.get("return_tuition_q") or "").strip()

    ok, msg, _ = update_class_payment_status(class_id, next_status)
    flash(msg, "success" if ok else "danger")

    redirect_kwargs = {"tab": "tuition", "payment_status": return_payment_filter}
    if return_tuition_q:
        redirect_kwargs["tuition_q"] = return_tuition_q
    return redirect(url_for("admin.admin_dashboard", **redirect_kwargs))
