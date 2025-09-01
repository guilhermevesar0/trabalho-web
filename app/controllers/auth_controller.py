from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user
import requests
from app.models.user import User
from app.extensions import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login')
def login():
    return render_template('login.html')

@auth_bp.route('/login/lastfm')
def lastfm_login():
    api_key = current_app.config['LASTFM_API_KEY']
    callback_url = url_for('auth.lastfm_callback', _external=True)
    lastfm_auth_url = f'http://www.last.fm/api/auth/?api_key={api_key}&cb={callback_url}'
    return redirect(lastfm_auth_url)

@auth_bp.route('/login/callback')
def lastfm_callback():
    token = request.args.get('token')
    if not token:
        flash('Autorização negada pelo Last.fm.', 'danger')
        return redirect(url_for('auth.login'))

    api_key = current_app.config['LASTFM_API_KEY']
    api_secret = current_app.config['LASTFM_API_SECRET']

    import hashlib
    method_str = f'api_key{api_key}methodauth.getSessiontoken{token}{api_secret}'
    api_sig = hashlib.md5(method_str.encode('utf-8')).hexdigest()

    params = {
        'method': 'auth.getSession',
        'api_key': api_key,
        'token': token,
        'api_sig': api_sig,
        'format': 'json'
    }

    try:
        response = requests.get('http://ws.audioscrobbler.com/2.0/', params=params)
        response.raise_for_status()
        data = response.json()

        if 'session' in data:
            session_key = data['session']['key']
            username = data['session']['name']

            user = User.query.filter_by(username=username).first()
            if not user:
                user = User(username=username, lastfm_session_key=session_key)
                db.session.add(user)
            else:
                user.lastfm_session_key = session_key 
            
            db.session.commit()
            login_user(user, remember=True)
            flash(f'Login bem-sucedido como {username}!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Erro ao obter sessão do Last.fm: ' + data.get('message', 'Erro desconhecido'), 'danger')
            return redirect(url_for('auth.login'))

    except requests.exceptions.RequestException as e:
        flash(f'Erro de conexão com a API do Last.fm: {e}', 'danger')
        return redirect(url_for('auth.login'))


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você foi desconectado.', 'info')
    return redirect(url_for('auth.login'))