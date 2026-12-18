from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from services.api_access import role_required
from services.catalog import page_data
from services.matching_service import build_tutors_page_data
from services.tutor_profile_service import (
    build_tutor_detail_data,
    get_tutor_profile_by_user_id,
    get_tutor_profile_form_options,
    update_tutor_profile_info,
    upload_student_card,
)

tutor_bp = Blueprint("tutor", __name__)


@tutor_bp.route("/tutors")
def tutors():
    return render_template("tutors.html", **build_tutors_page_data(request.args))


@tutor_bp.route("/tutors/<int:tutor_id>")
def tutor_detail(tutor_id):
    detail_data = build_tutor_detail_data(tutor_id, request.args)
    if detail_data is None:
        abort(404)
    return render_template("tutor_detail.html", **detail_data)


@tutor_bp.route("/tutor/profile", methods=["GET", "POST"])
@role_required("TUTOR")
def tutor_profile():
    user_id = session.get("user_id")
    status_code = 200

    if request.method == "POST":
        action = request.form.get("action", "").strip()
        has_card_file = "student_card_image" in request.files

        if action == "update_profile" and not has_card_file:
            ok, msg = update_tutor_profile_info(user_id, request.form)
            flash(msg, "success" if ok else "danger")
            if ok:
                return redirect(url_for("tutor.tutor_profile"))
            status_code = 400
        else:
            ok, msg, _ = upload_student_card(
                user_id, request.files.get("student_card_image")
            )
            flash(msg, "success" if ok else "danger")
            if ok:
                return redirect(url_for("tutor.tutor_profile"))
            status_code = 400

    profile = get_tutor_profile_by_user_id(user_id)
    if not profile:
        flash("Không tìm thấy hồ sơ gia sư cho tài khoản của bạn.", "danger")
        return redirect(url_for("auth.home"))

    options = get_tutor_profile_form_options()
    return render_template(
        "tutor_profile.html",
        profile=profile,
        options=options,
    ), status_code


@tutor_bp.route("/tutor/applications")
@role_required("TUTOR")
def tutor_pages():
    flash(f"Khu vực Gia sư HueUni: {request.path}.", "info")
    return render_template("index.html", **page_data())