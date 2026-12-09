"""Начална страница, отчет и маршрут на шейната."""

from flask import Blueprint, render_template

from models import workshop

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html", countdown=workshop.countdown())


@main_bp.route("/report")
def report():
    # Контролерът не знае как се смята отчетът – само го иска от модела.
    return render_template("report.html", report=workshop.report())


@main_bp.route("/route")
def sleigh_route():
    return render_template("route.html", route=workshop.sleigh_route())
