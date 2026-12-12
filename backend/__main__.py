from flask import Flask

import os
from dotenv import load_dotenv
from flask_cors import CORS
from flask_jwt_extended import JWTManager

load_dotenv()

# from .src.routes.predict import predict_bp
from .src.routes.test import test_bp
from .src.auth.auth import auth_bp
from .src.routes.profile import profile_bp

app = Flask(__name__)

CORS(
    app,
    origins=["http://localhost:5173"],
    supports_credentials=True
)

app.config.update(
    JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY"),

    JWT_TOKEN_LOCATION=["cookies"],

    JWT_COOKIE_SECURE=False,       # True in production (HTTPS)
    JWT_COOKIE_HTTPONLY=True,
    JWT_COOKIE_SAMESITE="Lax",

    JWT_COOKIE_CSRF_PROTECT=True
)

jwt = JWTManager(app)

app.register_blueprint(test_bp)
# app.register_blueprint(predict_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(profile_bp)

if __name__ == "__main__":
    app.run(port=6050, debug=True)
