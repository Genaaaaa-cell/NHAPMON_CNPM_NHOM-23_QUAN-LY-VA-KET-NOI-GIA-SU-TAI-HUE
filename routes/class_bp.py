from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from services.api_access import role_required
from services.buoihoc import get_student_electronic_notebook, submit_tutor_review
from services.class_application_service import apply_for_class as apply_for_class_service
from services.class_service import (
    approve_class_application,
    create_class_post,
    get_class_detail,
    get_class_form_options,
    get_open_classes,
    get_parent_classes_with_applications,
)

class_bp = Blueprint("class", __name__)
@class_bp.route("/classes")


def classes_list():
    subject_id = request.args.get("subject", "").strip()
    area_id = request.args.get("area", "").strip()

    classes = get_open_classes(subject_id, area_id)
    subjects, areas = get_class_form_options()

    return render_template(
        "classes.html",
        classes=classes,
        subjects=subjects,
        areas=areas,
        filters={"subject": subject_id, "area": area_id},
    )


@class_bp.route("/classes/<int:class_id>")
def class_detail(class_id):
    class_info = get_class_detail(class_id)

    if class_info is None:
        abort(404)

    return render_template("class_detail.html", class_info=class_info)


@class_bp.route("/classes/<int:class_id>/apply", methods=["POST"])
@role_required("TUTOR")
def apply_for_class(class_id):
    user_id = session.get("user_id")
    success, message = apply_for_class_service(user_id, class_id)

    flash(message, "success" if success else "warning")
    return redirect(url_for("class.class_detail", class_id=class_id))

@class_bp.route("/parent/my-classes", methods=["GET", "POST"])
@role_required("PARENT")
def parent_my_classes():
    parent_id = session.get("user_id")
    if request.method == "POST":
        try:
            class_id = int(request.form.get("class_id", "0"))
            application_id = int(request.form.get("application_id", "0"))
        except ValueError:
            flash("Dữ liệu duyệt gia sư không hợp lệ.", "danger")
            return redirect("/parent/my-classes")

        ok, msg = approve_class_application(parent_id, class_id, application_id)
        flash(msg, "success" if ok else "danger")
        return redirect("/parent/my-classes")

    classes = get_parent_classes_with_applications(parent_id)
    return render_template("parent_classes.html", classes=classes)
@class_bp.route("/parent/post-class", methods=["GET", "POST"])
@role_required("PARENT")
def post_class():
    if request.method == "POST":
        parent_id = session.get("user_id")
        ok, msg = create_class_post(parent_id, request.form)

        if ok:
            flash(msg, "success")
            return redirect(url_for("class.classes_list"))

        flash(msg, "danger")

    subjects, areas = get_class_form_options()
    return render_template("post_class.html", subjects=subjects, areas=areas)

@class_bp.route("/parent/notebook")
@class_bp.route("/parent/classes/<int:class_id>/notebook")
@role_required("PARENT")
def parent_notebook(class_id=None):
    parent_id = session.get("user_id")
    lessons = get_student_electronic_notebook(parent_id=parent_id, class_id=class_id)
    return render_template("notebook.html", lessons=lessons, class_id=class_id)


@class_bp.route("/parent/lessons/<int:lesson_id>/review", methods=["POST"])
@role_required("PARENT")
def submit_lesson_review(lesson_id):
    parent_id = session.get("user_id")
    class_id_raw = request.form.get("class_id", "").strip()
    redirect_url = (
        url_for("class.parent_notebook", class_id=int(class_id_raw))
        if class_id_raw.isdigit()
        else url_for("class.parent_notebook")
    )

    try:
        rating = int(request.form.get("rating", "0"))
    except ValueError:
        flash("Điểm đánh giá (rating) phải là số nguyên từ 1 đến 5 sao.", "danger")
        return redirect(redirect_url)

    feedback = request.form.get("feedback", "").strip()
    msg = submit_tutor_review(
        lesson_id=lesson_id,
        rating=rating,
        feedback=feedback,
        parent_id=parent_id,
    )
    flash(msg, "success" if msg.startswith("Thành công:") else "danger")
    return redirect(redirect_url)