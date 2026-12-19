from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from services.api_access import role_required
from services.buoihoc import (
    get_tutor_electronic_notebook,
    is_tutor_assigned_to_class,
)
from services.class_application_service import (
    get_tutor_applications,
    withdraw_tutor_application,
    get_tutor_assigned_classes,
)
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


@tutor_bp.route("/tutor/applications", methods=["GET", "POST"])
@role_required("TUTOR")
def tutor_applications():
    user_id = session.get("user_id")

    if request.method == "POST":
        try:
            application_id = int(request.form.get("application_id", ""))
        except (TypeError, ValueError):
            flash("Mã đơn ứng tuyển không hợp lệ.", "danger")
            return redirect(url_for("tutor.tutor_applications"))

        ok, msg = withdraw_tutor_application(user_id, application_id)
        flash(msg, "success" if ok else "danger")
        return redirect(url_for("tutor.tutor_applications"))

    applications = get_tutor_applications(user_id)
    assigned_classes = get_tutor_assigned_classes(user_id)

    return render_template(
        "tutor_applications.html",
        applications=applications,
        assigned_classes=assigned_classes,
    )


@tutor_bp.route("/tutor/classes/<int:class_id>/notebook")
@role_required("TUTOR")
def tutor_notebook(class_id):
    user_id = session.get("user_id")

    if not is_tutor_assigned_to_class(user_id, class_id):
        flash("Bạn không có quyền xem sổ liên lạc của lớp này.", "danger")
        return redirect(url_for("tutor.tutor_applications"))

    lessons = get_tutor_electronic_notebook(user_id, class_id)

    return render_template(
        "tutor_notebook.html",
        lessons=lessons,
        class_id=class_id,
    )
