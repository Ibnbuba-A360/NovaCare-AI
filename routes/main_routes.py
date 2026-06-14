"""
NovaCare AI - Main Routes
Serves the frontend HTML pages.
"""

from flask import Blueprint, render_template

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/login")
def login():
    return render_template("login.html")


@main_bp.route("/symptoms")
def symptoms():
    return render_template("symptoms.html")


@main_bp.route("/results")
def results():
    return render_template("results.html")
