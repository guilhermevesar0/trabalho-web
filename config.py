import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'chave_secreta'
    SQLALCHEMY_DATABASE_URI = os.environ.get('SQLALCHEMY_DATABASE_URI')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    LASTFM_API_KEY = os.environ.get('LASTFM_API_KEY')
    LASTFM_API_SECRET = os.environ.get('LASTFM_API_SECRET')