"""Стартира приложението „Работилницата на Дядо Коледа“.

Стартиране:  python app.py   и после отворете http://127.0.0.1:5000
"""

from flask import Flask, render_template

from controllers.child_controller import children_bp
from controllers.gift_controller import gifts_bp
from controllers.main_controller import main_bp


def page_not_found(error):
    return render_template("404.html"), 404


def create_app():
    app = Flask(__name__)
    app.secret_key = "ho-ho-ho"        # нужно за flash съобщенията
    app.register_blueprint(main_bp)
    app.register_blueprint(gifts_bp)
    app.register_blueprint(children_bp)
    app.register_error_handler(404, page_not_found)
    return app


if __name__ == "__main__":
    create_app().run(debug=True)
