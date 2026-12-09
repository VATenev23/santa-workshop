"""Каталогът с подаръци."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import workshop

gifts_bp = Blueprint("gifts", __name__, url_prefix="/gifts")


@gifts_bp.route("/")
def list_gifts():
    # Филтър по вид от адреса, напр. /gifts/?category=Книга
    category = request.args.get("category")
    return render_template("gifts/list.html", catalog=workshop.catalog(category))


@gifts_bp.route("/new", methods=["GET", "POST"])
def new_gift():
    if request.method == "POST":
        try:
            gift = workshop.add_gift(request.form.to_dict())
            flash(f"Подаръкът „{gift.name}“ е добавен!", "success")
            return redirect(url_for("gifts.list_gifts"))
        except ValueError as error:
            flash(str(error), "error")      # грешката идва от модела
        category = request.form.get("category")
    else:
        category = request.args.get("category")
    return render_template("gifts/new.html",
                           form_info=workshop.gift_form(category),
                           form=request.form)
