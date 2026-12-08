import os
from main import Base, engine, SessionLocal, Admin, pwd
from sqlalchemy import select
email=os.environ["ADMIN_EMAIL"].strip().lower()
password=os.environ["ADMIN_PASSWORD"]
if len(password)<14: raise SystemExit("ADMIN_PASSWORD must be at least 14 characters.")
Base.metadata.create_all(engine)
with SessionLocal() as s:
    if s.scalar(select(Admin).where(Admin.email==email)):
        raise SystemExit("An administrator with this email already exists.")
    s.add(Admin(email=email,password_hash=pwd.hash(password)))
    s.commit()
print("Administrator created.")
