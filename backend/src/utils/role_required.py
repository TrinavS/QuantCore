from functools import wraps

from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import select

from backend.src.db.db import SessionLocal
from backend.src.models import User, Role


def role_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            with SessionLocal() as db:
                user = db.get(User, get_jwt_identity())

                if not user:
                    return jsonify({
                        "status": False,
                        "message": "User not found"
                    }), 404

                role = db.get(Role, user.role_id)

                if not role or role.name not in allowed_roles:
                    return jsonify({
                        "status": False,
                        "message": "Insufficient permissions"
                    }), 403

            return fn(*args, **kwargs)

        return wrapper
    return decorator