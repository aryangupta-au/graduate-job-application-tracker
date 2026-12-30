"""Referral/contact helpers built on the repository."""
from .dates import days_until

def stale_contacts(repo, today, after_days=30):
    """Contacts not touched recently, so referrals do not go cold."""
    stale = []
    for contact in repo.list_contacts():
        if contact.last_contact_date is None:
            stale.append({**contact.to_dict(), "days_since_contact": None})
        elif (today - contact.last_contact_date).days >= after_days:
            stale.append({**contact.to_dict(),
                          "days_since_contact": (today - contact.last_contact_date).days})
    return stale

def contacts_by_company(repo):
    grouped = {}
    for contact in repo.list_contacts():
        grouped.setdefault(contact.company or "Unknown", []).append(contact.to_dict())
    return grouped

def referral_coverage(repo):
    applications = repo.list_applications()
    with_contact = sum(1 for a in applications if repo.contacts_for_application(a.id))
    return {"applications": len(applications), "with_referral_contact": with_contact,
            "coverage_percent": round(100 * with_contact / len(applications), 1) if applications else None}
