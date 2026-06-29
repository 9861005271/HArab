"""Seed the first admin user. Run with: python -m app.seed"""
from app.auth import hash_password
from app.database import SessionLocal
from app.models import User, UserRole


def seed_admin(email: str = "admin@example.gov", password: str = "ChangeMe123!", name: str = "System Admin"):
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"Admin user already exists: {email}")
            return
        admin = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.admin,
        )
        db.add(admin)
        db.commit()
        print(f"Created admin user: {email} / {password}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_admin()
