"""Run with: python seed_demo.py
Populates a richer, realistic demo dataset: 8 HCPs across specialties and
~18 past interactions with varied types, sentiment, topics, samples,
follow-ups, and a couple of compliance flags — so the Recent Interactions
list and get_hcp_history tool have something meaningful to show in a demo
video, without needing live LLM calls for seed data.

Safe to re-run: skips HCPs that already exist by name.
"""
import random
from datetime import datetime, timedelta

from app.database import Base, engine, SessionLocal
from app import models

Base.metadata.create_all(bind=engine)

HCPS = [
    {"name": "Dr. Anjali Rao", "specialty": "Cardiology", "institution": "City General Hospital", "email": "anjali.rao@example.com", "phone": "555-0101"},
    {"name": "Dr. Marcus Chen", "specialty": "Oncology", "institution": "Northside Medical Center", "email": "marcus.chen@example.com", "phone": "555-0102"},
    {"name": "Dr. Priya Nair", "specialty": "Endocrinology", "institution": "Lakeside Clinic", "email": "priya.nair@example.com", "phone": "555-0103"},
    {"name": "Dr. Samuel Okafor", "specialty": "Neurology", "institution": "Riverside Neuro Institute", "email": "samuel.okafor@example.com", "phone": "555-0104"},
    {"name": "Dr. Elena Vasquez", "specialty": "Rheumatology", "institution": "Downtown Health Partners", "email": "elena.vasquez@example.com", "phone": "555-0105"},
    {"name": "Dr. Kenji Watanabe", "specialty": "Pulmonology", "institution": "Harbor View Medical Group", "email": "kenji.watanabe@example.com", "phone": "555-0106"},
    {"name": "Dr. Fatima Al-Sayed", "specialty": "Gastroenterology", "institution": "Crescent Digestive Health", "email": "fatima.alsayed@example.com", "phone": "555-0107"},
    {"name": "Dr. Robert Kim", "specialty": "Dermatology", "institution": "Sunview Dermatology Clinic", "email": "robert.kim@example.com", "phone": "555-0108"},
]

# (hcp_name, days_ago, type, rep, raw_notes, summary, topics, products, samples, follow_up, sentiment, compliance_flag)
INTERACTIONS = [
    ("Dr. Anjali Rao", 2, "in_person", "Jordan Patel",
     "Discussed new cardiology trial data (Phase III results). She was impressed by the reduction in MACE events. Left 2 samples of Cardiozen.",
     "Reviewed Phase III cardiology trial results with Dr. Rao; she responded positively to the MACE reduction data. Left 2 Cardiozen samples.",
     "Phase III trial data, MACE reduction", "Cardiozen", "Cardiozen x2", "Send full trial publication once released",
     "positive", None),
    ("Dr. Anjali Rao", 16, "video_call", "Jordan Patel",
     "Quick check-in about patient tolerability feedback. She mentioned two patients had mild GI upset.",
     "Follow-up call covering patient tolerability; Dr. Rao noted mild GI upset in two patients on Cardiozen.",
     "tolerability, side effects", "Cardiozen", "", "Share GI-tolerability sub-study data",
     "neutral", None),
    ("Dr. Anjali Rao", 34, "in_person", "Jordan Patel",
     "First meeting. Introduced Cardiozen indication and safety profile. She wants more long-term outcome data before prescribing widely.",
     "Introductory meeting on Cardiozen's indication and safety profile; Dr. Rao is awaiting long-term outcome data before broader adoption.",
     "indication, safety profile", "Cardiozen", "Cardiozen x1", "Bring long-term outcomes study at next visit",
     "neutral", None),

    ("Dr. Marcus Chen", 5, "phone_call", "Jordan Patel",
     "Called about oncology combination therapy protocol. He asked pointed questions about drug interaction data with existing chemo regimens.",
     "Phone discussion on combination therapy protocol; Dr. Chen requested more drug-interaction data with standard chemo regimens.",
     "combination therapy, drug interactions", "Oncozen", "", "Send drug-interaction study summary",
     "neutral", None),
    ("Dr. Marcus Chen", 20, "conference", "Jordan Patel",
     "Met at the regional oncology conference booth. Brief chat, he's cautiously interested in trial enrollment for his patients.",
     "Booth conversation at regional oncology conference; Dr. Chen expressed cautious interest in enrolling patients in the trial.",
     "trial enrollment", "Oncozen", "", "Follow up with enrollment criteria document",
     "positive", None),

    ("Dr. Priya Nair", 3, "in_person", "Jordan Patel",
     "Discussed new diabetes management guidelines and how Glucostat fits in. She asked about cost to patients and insurance coverage.",
     "Discussed diabetes management guidelines and Glucostat's fit; Dr. Nair raised questions about patient cost and insurance coverage.",
     "diabetes management, cost, insurance coverage", "Glucostat", "Glucostat x3", "Send patient assistance program details",
     "neutral", None),
    ("Dr. Priya Nair", 25, "email", "Jordan Patel",
     "She emailed asking for updated dosing chart for Glucostat in renal-impaired patients.",
     "Email exchange providing an updated Glucostat dosing chart for patients with renal impairment.",
     "dosing, renal impairment", "Glucostat", "", "",
     "neutral", None),

    ("Dr. Samuel Okafor", 7, "in_person", "Jordan Patel",
     "Visited to discuss Neurotide for early-stage Parkinson's patients. He was very enthusiastic and asked to enroll 3 patients immediately.",
     "Presented Neurotide for early-stage Parkinson's; Dr. Okafor was enthusiastic and requested to enroll 3 patients right away.",
     "Parkinson's disease, early intervention", "Neurotide", "Neurotide x4", "Prepare enrollment paperwork for 3 patients",
     "positive", None),
    ("Dr. Samuel Okafor", 41, "in_person", "Jordan Patel",
     "First visit. He mentioned in passing that our competitor rep told him Neurotide basically cures tremors outright, seemed skeptical of the claim.",
     "Introductory visit; Dr. Okafor relayed a competitor rep's claim that Neurotide 'basically cures tremors outright' and expressed skepticism.",
     "competitor claims, tremor management", "Neurotide", "", "Clarify accurate efficacy data at next visit",
     "negative", "Notes reference a third-party claim of a cure-like outcome; ensure our own materials avoid overstating efficacy."),

    ("Dr. Elena Vasquez", 4, "video_call", "Jordan Patel",
     "Discussed Rheumazol for rheumatoid arthritis flare management. She wanted real-world evidence, not just trial data.",
     "Video call on Rheumazol for RA flare management; Dr. Vasquez requested real-world evidence in addition to trial data.",
     "rheumatoid arthritis, real-world evidence", "Rheumazol", "", "Send real-world evidence registry summary",
     "neutral", None),

    ("Dr. Kenji Watanabe", 9, "in_person", "Jordan Patel",
     "Visit went well. Discussed Pulmocare inhaler technique training for his clinic staff. He wants a lunch-and-learn session scheduled.",
     "Discussed Pulmocare inhaler technique training; Dr. Watanabe requested a lunch-and-learn session for his clinic staff.",
     "inhaler technique, staff training", "Pulmocare", "Pulmocare x2", "Schedule lunch-and-learn session",
     "positive", None),
    ("Dr. Kenji Watanabe", 30, "phone_call", "Jordan Patel",
     "Brief call, he was busy, said to follow up next month.",
     "Brief call; Dr. Watanabe was unavailable to discuss in depth and asked to reconnect next month.",
     "", "Pulmocare", "", "Reconnect next month",
     "neutral", None),

    ("Dr. Fatima Al-Sayed", 11, "in_person", "Jordan Patel",
     "Discussed Gastrozen for IBD maintenance therapy. I mentioned it guarantees remission within 3 months, she pushed back and asked for the actual trial numbers.",
     "Discussed Gastrozen for IBD maintenance therapy; an unsubstantiated remission-guarantee claim was made and Dr. Al-Sayed requested the actual trial data.",
     "IBD maintenance therapy", "Gastrozen", "", "Send accurate remission-rate trial data",
     "negative", "Rep note indicates an unsubstantiated 'guaranteed remission' claim was made verbally; flag for compliance review and follow up with only trial-supported figures."),
    ("Dr. Fatima Al-Sayed", 45, "in_person", "Jordan Patel",
     "First meeting, general introduction to our GI portfolio.",
     "Introductory meeting covering the broader GI product portfolio.",
     "portfolio overview", "", "", "",
     "neutral", None),

    ("Dr. Robert Kim", 6, "in_person", "Jordan Patel",
     "Discussed Dermaclear for moderate-severe eczema. He liked the mechanism of action data and asked for a starter kit for 5 patients.",
     "Presented Dermaclear mechanism-of-action data for moderate-to-severe eczema; Dr. Kim requested a starter kit for 5 patients.",
     "eczema, mechanism of action", "Dermaclear", "Dermaclear x5", "Ship starter kit for 5 patients",
     "positive", None),
    ("Dr. Robert Kim", 22, "email", "Jordan Patel",
     "Emailed asking about pediatric dosing guidance for Dermaclear.",
     "Email inquiry regarding pediatric dosing guidance for Dermaclear.",
     "pediatric dosing", "Dermaclear", "", "Send pediatric dosing guidelines",
     "neutral", None),
]


def run():
    db = SessionLocal()
    try:
        existing = {h.name: h for h in db.query(models.HCP).all()}
        for row in HCPS:
            if row["name"] not in existing:
                hcp = models.HCP(**row)
                db.add(hcp)
                db.flush()
                existing[row["name"]] = hcp
        db.commit()
        print(f"Ensured {len(HCPS)} HCPs exist.")

        added = 0
        for (name, days_ago, itype, rep, raw, summary, topics, products,
             samples, follow_up, sentiment, flag) in INTERACTIONS:
            hcp = existing.get(name)
            if not hcp:
                continue
            interaction = models.Interaction(
                hcp_id=hcp.id,
                rep_name=rep,
                interaction_type=itype,
                interaction_date=datetime.utcnow() - timedelta(days=days_ago),
                raw_notes=raw,
                summary=summary,
                attendees=f"{name}, {rep}",
                topics_discussed=topics,
                products_discussed=products,
                materials_shared="Product brochure" if samples else "",
                samples_provided=samples,
                outcomes=follow_up.split(",")[0] if follow_up else "",
                follow_up_actions=follow_up,
                sentiment=sentiment,
                compliance_flag=flag,
            )
            db.add(interaction)
            added += 1
        db.commit()
        print(f"Added {added} demo interactions.")
    finally:
        db.close()


if __name__ == "__main__":
    run()