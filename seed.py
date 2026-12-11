
from app.db.database import SessionLocal
from app.models import Branch, User
from app.core.security import hash_password


db = SessionLocal()

try:
    branch_a = db.query(Branch).filter(
        Branch.name == "Ahmedabad Branch A"
    ).first()

    if not branch_a:
        branch_a = Branch(
            name="Ahmedabad Branch A",
            address="Satellite, Ahmedabad",
            city="Ahmedabad",
        )
        db.add(branch_a)

    branch_b = db.query(Branch).filter(
        Branch.name == "Ahmedabad Branch B"
    ).first()

    if not branch_b:
        branch_b = Branch(
            name="Ahmedabad Branch B",
            address="Navrangpura, Ahmedabad",
            city="Ahmedabad",
        )
        db.add(branch_b)

    db.flush()

    users = [
        {
            "name": "Branch A Admin",
            "email": "admin.a@healthcare.com",
            "password": "AdminA@123",
            "branch_id": branch_a.id,
        },
        {
            "name": "Branch B Admin",
            "email": "admin.b@healthcare.com",
            "password": "AdminB@123",
            "branch_id": branch_b.id,
        },
    ]

    for item in users:
        existing = db.query(User).filter(
            User.email == item["email"]
        ).first()

        if not existing:
            user = User(
                branch_id=item["branch_id"],
                name=item["name"],
                email=item["email"],
                hashed_password=hash_password(item["password"]),
                role="admin",
                is_active=True,
            )
            db.add(user)

    db.commit()
    print("Branches and demo users created successfully.")

finally:
    db.close()
