from getpass import getpass
from app.db.session import SessionLocal
from app.models.user import User
from app.models.organization import Organization
from app.services.auth_service import password_context

db = SessionLocal()

try:
    organization = db.query(Organization).filter_by(id=9).first()
    if not organization:
        raise ValueError("Organization 9 not found")

    full_name = input("Enter full name: ").strip()
    email = input("Enter email: ").strip().lower()
    password = getpass("Enter password: ")

    if not full_name or not email or not password:
        raise ValueError("All fields are required")

    if db.query(User).filter_by(email=email).first():
        raise ValueError("Email already exists")

    user = User(
        organization_id=9,
        full_name=full_name,
        email=email,
        password_hash=password_context.hash(password),
        role="user",
        is_active=True,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    print("\nUser created successfully!")
    print("User ID:", user.id)
    print("Email:", user.email)
    print("Organization:", organization.name)

except Exception as error:
    db.rollback()
    print("Error:", error)

finally:
    db.close()
