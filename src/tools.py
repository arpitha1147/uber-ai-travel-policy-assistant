
import csv
from pathlib import Path

EMPLOYEES_FILE = Path("data/employees.csv")

# Standard policy limits from your fictional policy docs
POLICY_LIMITS = {
    "India": {"limit": 2000, "currency": "INR", "symbol": "₹"},
    "US": {"limit": 75, "currency": "USD", "symbol": "$"},
}


def _load_employees() -> dict:
    """Load fictional employee records from data/employees.csv."""
    employees = {}
    if not EMPLOYEES_FILE.exists():
        return employees
    with open(EMPLOYEES_FILE, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            emp_id = row["employee_id"].strip().upper()
            employees[emp_id] = row
    return employees


def check_employee_eligibility(employee_id: str) -> dict:
    """Check if an employee is eligible for corporate travel."""
    if not employee_id or not str(employee_id).strip():
        return {"status": "Error", "message": "Employee ID is required."}

    emp_id = str(employee_id).strip().upper()
    employees = _load_employees()
    emp = employees.get(emp_id)

    if not emp:
        return {
            "status": "Not Found",
            "employee_id": emp_id,
            "message": f"No employee record found for {emp_id}.",
        }

    return {
        "status": emp["eligibility_status"],
        "employee_id": emp["employee_id"],
        "name": emp["name"],
        "country": emp["country"],
        "employee_type": emp["employee_type"],
        "department": emp["department"],
    }


def calculate_reimbursement(trip_amount: float, policy_limit: float) -> dict:
    """Calculate reimbursable amount and amount requiring review."""
    try:
        trip_amount = float(trip_amount)
        policy_limit = float(policy_limit)
    except (TypeError, ValueError):
        return {"status": "Error", "message": "Trip amount and policy limit must be valid numbers."}

    if trip_amount < 0 or policy_limit < 0:
        return {"status": "Error", "message": "Amounts cannot be negative."}

    reimbursable = min(trip_amount, policy_limit)
    excess = max(0.0, trip_amount - policy_limit)

    return {
        "trip_amount": trip_amount,
        "policy_limit": policy_limit,
        "reimbursable_amount": reimbursable,
        "amount_requiring_review": excess,
    }


def validate_trip(employee_id: str, trip_type: str, amount: float, time: str = "12:00") -> dict:
    """Validate a travel request against employee eligibility and country policy limits."""
    emp = check_employee_eligibility(employee_id)
    if emp["status"] in ("Error", "Not Found"):
        return emp

    if emp["status"] != "Eligible":
        return {
            "status": "Rejected",
            "employee_id": emp["employee_id"],
            "reason": f"{emp['employee_id']} ({emp['employee_type']}) is not eligible for business travel.",
        }

    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return {"status": "Error", "message": "Trip amount must be a valid number."}

    if amount <= 0:
        return {"status": "Error", "message": "Trip amount must be greater than zero."}

    country = emp["country"]
    rule = POLICY_LIMITS.get(country, {"limit": 2000, "currency": "INR", "symbol": "₹"})
    limit = rule["limit"]
    currency = rule["currency"]
    symbol = rule["symbol"]

    reimb = calculate_reimbursement(amount, limit)

    # Check late-night note (22:00 - 05:00)
    is_late_night = False
    try:
        hour = int(str(time).split(":")[0])
        is_late_night = hour >= 22 or hour < 5
    except ValueError:
        pass

    if amount > limit:
        status = "Needs Approval"
        reason = (
            f"The {trip_type} trip ({currency} {amount:,.0f}) exceeds the standard "
            f"{country} policy limit of {currency} {limit:,.0f}."
        )
    else:
        status = "Approved"
        reason = (
            f"The {trip_type} trip ({currency} {amount:,.0f}) is within the standard "
            f"{country} policy limit of {currency} {limit:,.0f}."
        )

    if is_late_night:
        reason += " Note: Late-night travel (after 10 PM / before 5 AM) may require safety compliance."

    return {
        "status": status,
        "employee_id": emp["employee_id"],
        "country": country,
        "trip_type": trip_type,
        "time": time,
        "currency": currency,
        "symbol": symbol,
        "reason": reason,
        **reimb,
    }


if __name__ == "__main__":
    print("1. Eligibility Check (EMP001):")
    print(check_employee_eligibility("EMP001"))

    print("\n2. Eligibility Check (EMP002):")
    print(check_employee_eligibility("EMP002"))

    print("\n3. Trip Validation (EMP001, Airport, 2500, 22:30):")
    print(validate_trip("EMP001", "Airport", 2500, "22:30"))

    print("\n4. Reimbursement Calculation (2500, 2000):")
    print(calculate_reimbursement(2500, 2000))