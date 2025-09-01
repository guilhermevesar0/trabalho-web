from flask import Blueprint, render_template, flash
from flask_login import login_required, current_user
from app.ml_model import get_recommendations
from app.extensions import limiter

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('login.html')

@main_bp.route('/dashboard')
@login_required
@limiter.limit("10 per minute") 
def dashboard():
    try:
        recommendations = get_recommendations(current_user.username)
        return render_template('dashboard.html', user=current_user, recommendations=recommendations)
    except Exception as e:
        flash(f"Não foi possível gerar suas recomendações: {str(e)}", "danger")
        return render_template('dashboard.html', user=current_user, recommendations=[])