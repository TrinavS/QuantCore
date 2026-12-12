from flask import Blueprint, request

from ..utils.role_required import role_required
from flask_jwt_extended import jwt_required, get_jwt_identity

from sqlalchemy import select
from backend.src.db.db import SessionLocal
from backend.src.models import User, Organisation, Role

profile_bp = Blueprint("profile", __name__, url_prefix="/api/profile")

@profile_bp.get("/")
@jwt_required()
def get_user():
    user_id = get_jwt_identity()
    with SessionLocal() as db:
        user = db.get(User, user_id)
        if not user: return {"status": False, "message": "No such user found"}, 404
        org = db.get(Organisation, user.organisation_id)
        role = db.get(Role, user.role_id)
        return {
            "status": True,
            "email": user.email,
            "UUID": str(user.id),
            "company": org.org_name,
            "role": role.name
        }, 201