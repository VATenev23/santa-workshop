"""Децата, добрите и лошите дела и писмото до Дядо Коледа."""

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, url_for)

from models import workshop

children_bp = Blueprint("children", __name__, url_prefix="/children")


def get_child_or_404(child_id):
    """Намира детето или показва страница „не е намерено“ (404)."""
    child = workshop.find_child(child_id)
    if child is None:
        abort(404)
    return child


@children_bp.route("/")
def list_children():
    return render_template("children/list.html", children=workshop.children)


@children_bp.route("/new", methods=["GET", "POST"])
def new_child():
    if request.method == "POST":
        try:
            # Контролерът НЕ проверява възрастта – това прави моделът.
            child = workshop.add_child(request.form.get("name", ""),
                                       request.form.get("age", ""),
                                       request.form.get("city", ""))
            flash(f"{child.name} е добавен(а)!", "success")
            return redirect(url_for("children.list_children"))
        except ValueError as error:
            flash(str(error), "error")
    return render_template("children/new.html", form=request.form)


@children_bp.route("/<int:child_id>")
def detail(child_id):
    child = get_child_or_404(child_id)
    return render_template("children/detail.html", child=child)


@children_bp.route("/<int:child_id>/deed", methods=["POST"])
def deed(child_id):
    child = get_child_or_404(child_id)
    try:
        workshop.record_deed(child, request.form.get("type", ""))
        flash("Делото е записано.", "success")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("children.detail", child_id=child.id))


@children_bp.route("/<int:child_id>/letter", methods=["GET", "POST"])
def letter(child_id):
    child = get_child_or_404(child_id)
    if request.method == "POST":
        try:
            workshop.write_letter(child, request.form.getlist("gift_ids"))
            flash("Писмото е изпратено до Дядо Коледа!", "success")
            return redirect(url_for("children.detail", child_id=child.id))
        except ValueError as error:
            flash(str(error), "error")
    return render_template("children/letter.html", child=child,
                           options=workshop.letter_options(child))


@children_bp.route("/<int:child_id>/letter/clear", methods=["POST"])
def clear_letter(child_id):
    child = get_child_or_404(child_id)
    workshop.clear_letter(child)
    flash("Писмото е изчистено.", "success")
    return redirect(url_for("children.detail", child_id=child.id))
