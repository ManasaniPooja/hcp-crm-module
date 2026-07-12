"""Run with: python seed.py
Populates a couple of sample HCPs so the frontend dropdown isn't empty."""
from app.database import Base, engine, SessionLocal
from app import models

Base.metadata.create_all(bind=engine)

SAMPLE_HCPS = [
    {"name": "Dr. Anjali Rao", "specialty": "Cardiology", "institution": "City General Hospital", "email": "anjali.rao@example.com", "phone": "555-0101"},
    {"name": "Dr. Marcus Chen", "specialty": "Oncology", "institution": "Northside Medical Center", "email": "marcus.chen@example.com", "phone": "555-0102"},
    {"name": "Dr. Priya Nair", "specialty": "Endocrinology", "institution": "Lakeside Clinic", "email": "priya.nair@example.com", "phone": "555-0103"},
]

def run():
    db = SessionLocal()
    try:
        existing = {h.name for h in db.query(models.HCP).all()}
        for row in SAMPLE_HCPS:
            if row["name"] not in existing:
                db.add(models.HCP(**row))
        db.commit()
        print(f"Seeded {len(SAMPLE_HCPS)} HCPs (skipping any already present).")
    finally:
        db.close()

if __name__ == "__main__":
    run()
