from flask import Blueprint, request, jsonify

from flask_jwt_extended import create_access_token, get_jwt_identity, set_access_cookies
from src.utils.role_required import role_required

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from sqlalchemy import select

from sqlalchemy import select
from src.db.db import SessionLocal
from src.models import User, Organisation

import re

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

password_hasher = PasswordHasher()

@auth_bp.post("/add")
@role_required("OWNER")
def register():
    owner_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}

    email = data.get("email")
    password = data.get("password")
    role_id = data.get("role")


    if not email: return {"status": False, "message": "email is not present in request"}, 400
    if not password: return {"status": False, "message": "password is not present in request"}, 400
    if not role_id: return {"status": False, "message": "role_id is not present in data"}, 400
    if role_id == 1: return {"status": False, "message": "There can only be one owner"}, 403

    pattern = r'[A-Za-z0-9]+@[\w]+\.[\w]+'
    email = email.strip().lower()


    if not bool(re.match(pattern=pattern, string=email)): return {"status": False, "message": "This is not a valid email address"}, 403


    with SessionLocal() as db:
        owner = db.get(User, owner_id)
        if not owner: return {"status": False, "message": "No such owner exists"}, 403
        organisation = db.scalar(select(Organisation).where(Organisation.id == owner.organisation_id))
        user = db.scalar(select(User).where(User.email == email))

        if not organisation: return {"status": False, "message": "This organisation doesn't exist"}, 403
        if user: return {"status": False, "message": "This email is already registered"}, 403

        organisation_id = owner.organisation_id

        try:
            user = User(
                email=email,
                password_hash=password_hasher.hash(password),
                role_id=role_id,
                organisation_id=organisation_id
            )

            db.add(user)
            db.commit()
            db.refresh(user)


        except Exception as e:
            db.rollback()
            return {"status": False, "message": f"{str(e)}"}, 500

    
@auth_bp.post("/login")
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email")
    password = data.get("password")

    if not email:
        return {"status": False, "message": "Email is required"}, 400

    if not password:
        return {"status": False, "message": "Password is required"}, 400

    if not isinstance(email, str) or not isinstance(password, str):
        return {"status": False, "message": "Invalid input"}, 400

    email = email.strip().lower()

    with SessionLocal() as db:

        user = db.scalar(
            select(User).where(User.email == email)
        )

        if not user:
            return {"status": False, "message": "Invalid email or password"}, 401

        try:
            password_hasher.verify(user.password_hash, password)

        except (VerifyMismatchError, VerificationError):
            return {"status": False, "message": "Invalid email or password"}, 401

        access_token = create_access_token(
            identity=str(user.id)
        )

        response = jsonify({
            "status": True,
            "message": "Login successful",
            "user": {
                "id": str(user.id),
                "email": user.email,
                "role_id": user.role_id,
                "organisation_id": str(user.organisation_id)
            }
        })

        set_access_cookies(response, access_token)

        return response, 200