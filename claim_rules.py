"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: uppercase, collapse multiple spaces to single spaces."""
    return " ".join(vendor.split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse expense_date from string to date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 3: Build set of (normalized_vendor, expense_date) from earlier claims
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Step 4: Check FIN-001 meal limit
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = claim["amount"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.0f} against the grade {grade} limit of ₹{limit:,.0f}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' not found in meal limits"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 5: Check FIN-003 deadline
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": f"{age_days} days old, limit is {max_age_days} days",
        "passed": fin003_passed
    }
    
    # Step 6: Check FIN-008 duplicate
    claim_key = (_normalize_vendor(claim["vendor"]), claim["expense_date"])
    is_duplicate = claim_key in earlier_set
    fin008_passed = not is_duplicate
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}" + 
                   (" found in earlier claims" if is_duplicate else " not in earlier claims"),
        "passed": fin008_passed
    }
    
    # Step 7: Build checks list in order
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 8: Determine decision and decided_by
    if not fin008_passed:
        # Duplicate takes priority
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Late claim
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed or unclear (grade not found)
        decision = "manager_review"
        decided_by = ""
    
    # Step 9: Return result dictionary
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
