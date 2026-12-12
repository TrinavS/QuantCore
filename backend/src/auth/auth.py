from flask import Blueprint, request, jsonify

from flask_jwt_extended import create_access_token, get_jwt_identity, set_access_cookies, jwt_required
from backend.src.utils.role_required import role_required

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from sqlalchemy import select

from sqlalchemy import select
from backend.src.db.db import SessionLocal
from backend.src.models import User, Organisation, Role
from uuid import uuid4

import re

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

password_hasher = PasswordHasher()

@auth_bp.post("/add")
@role_required("OWNER")
def register_user():
    owner_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}

    email: str = data.get("email")
    password: str = data.get("password")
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

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}

    email = data.get("email")
    password = data.get("password")
    organisation_name = data.get("organisation_name")

    if not email: return {"status": False, "message": "email not in request"}, 400
    if not password: return {"status": False, "message": "password not in request"}, 400
    if not organisation_name: return {"status": False, "message": "organisation name not in request"}, 400

    if not isinstance(email, str) or not isinstance(password, str):
        return {"status": False, "message": "email and password should be of string type"}, 403

    email = email.strip().lower()

    pattern = r'[A-Za-z0-9]+@[\w]+\.[\w]+'

    if not bool(re.match(pattern=pattern, string=email)): return {"status": False, "message": "This is not a valid email address"}, 403

    with SessionLocal() as db:
        org = db.scalar(select(Organisation).where(Organisation.org_name == organisation_name))
        if org: return {"status": False, "message": "Please create an organisation with different name"}, 403
        user = db.scalar(
            select(User).where(User.email == email)
        )

        if user:
            return {
                "status": False,
                "message": "Email is already registered"
            }, 409

        owner_role = db.scalar(
            select(Role).where(Role.name == "OWNER")
        )

        if not owner_role:
            return {
                "status": False,
                "message": "OWNER role does not exist"
            }, 500

        try:
            user_id = uuid4()
            organisation_id = uuid4()

            org = Organisation(
                id=organisation_id,
                org_name=organisation_name.strip(),
                owner_id=user_id
            )

            user = User(
                id=user_id,
                email=email,
                password_hash=password_hasher.hash(password),
                role_id=owner_role.id,
                organisation_id=organisation_id
            )

            db.add(org)
            db.flush()

            db.add(user)
            db.commit()

            return {
                "status": True,
                "message": "Organisation registered successfully",
                "user_id": str(user.id),
                "organisation_id": str(org.id)
            }, 201

        except Exception:
            db.rollback()
            return {
                "status": False,
                "message": "Registration failed"
            }, 500


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = get_jwt_identity()

    with SessionLocal() as db:
        user = db.get(User, user_id)

        if not user:
            return jsonify({
                "status": False,
                "message": "User not found"
            }), 404

        role = db.get(Role, user.role_id)
        organisation = db.get(Organisation, user.organisation_id)

        return jsonify({
            "status": True,
            "message": "Authenticated",
            "user": {
                "id": str(user.id),
                "email": user.email,
                "role": role.name,
                "organisation_id": str(user.organisation_id),
                "organisation_name": organisation.org_name
            }
        }), 200