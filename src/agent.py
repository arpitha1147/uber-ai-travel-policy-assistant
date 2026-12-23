import re
from rag import answer_question
from tools import check_employee_eligibility, validate_trip

def _extract_employee_id(text: str, default_emp_id: str | None = None) -> str | None:
    match = re.search(r"\bEMP\d+\b", text.upper())
    if match:
        return match.group(0)
    return default_emp_id.upper() if default_emp_id else None


def _extract_amount(text: str) -> float | None:
    # Matches ₹2,500 | INR 2500 | $50 | USD 100 | 2500
    match = re.search(r"(?:₹|INR|\$|USD)\s*([\d,]+(?:\.\d+)?)", text, re.IGNORECASE)
    if match:
        return float(match.group(1).replace(",", ""))
    return None


def _extract_time(text: str) -> str:
    match = re.search(r"\b(\d{1,2}:\d{2})\b", text)
    if match:
        return match.group(1)
    if "late night" in text.lower() or "night" in text.lower():
        return "22:30"
    return "12:00"


def _extract_trip_type(text: str) -> str:
    t = text.lower()
    if "airport" in t:
        return "Airport"
    if "late" in t or "night" in t:
        return "Late-Night"
    return "Business"


def run_agent(question: str, employee_id: str | None = None, history: list[dict] | None = None) -> dict:
    """
    Simple agent router that decides between:
    - RAG (policy questions)
    - Employee Eligibility Tool
    - Trip Validation + RAG (complex questions)
    """
    if not question or not question.strip():
        return {
            "answer": "Please enter a valid question.",
            "sources": [],
            "action_taken": "none",
        }

    q_lower = question.lower()
    emp_id = _extract_employee_id(question, employee_id)
    amount = _extract_amount(question)
    trip_time = _extract_time(question)
    trip_type = _extract_trip_type(question)

    # Check if this is a follow-up referring to a previous trip topic
    if amount is not None and history:
        last_user = " ".join(
            m["content"].lower() for m in history[-4:] if m.get("role") == "user"
        )
        if trip_type == "Business" and "airport" in last_user:
            trip_type = "Airport"

    # Case 1: Trip validation (mentions an amount + employee ID)
    if amount is not None and emp_id:
        validation = validate_trip(emp_id, trip_type, amount, trip_time)
        rag_res = answer_question(f"{trip_type} travel limit policy {validation.get('country', '')}")
        sources = rag_res.get("sources", [])

        if validation["status"] in ("Error", "Not Found", "Rejected"):
            msg = validation.get("reason") or validation.get("message")
            return {"answer": msg, "sources": sources, "action_taken": "tool:validate_trip"}

        sym = validation.get("symbol", "₹")
        answer = (
            f"Status: {validation['status']}\n"
            f"{validation['reason']}\n"
            f"Reimbursable Amount: {sym}{validation['reimbursable_amount']:,.0f}\n"
            f"Amount Requiring Review: {sym}{validation['amount_requiring_review']:,.0f}"
        )
        return {
            "answer": answer,
            "sources": sources,
            "action_taken": "rag+tool:validate_trip",
            "tool_result": validation,
        }

    # Case 2: Employee eligibility check
    if "eligible" in q_lower or "eligibility" in q_lower:
        if not emp_id:
            return {
                "answer": "Please provide an Employee ID (e.g., EMP001) to check eligibility.",
                "sources": ["employee_eligibility.txt"],
                "action_taken": "tool:check_employee_eligibility",
            }
        emp = check_employee_eligibility(emp_id)
        if emp["status"] in ("Error", "Not Found"):
            return {
                "answer": emp["message"],
                "sources": ["employee_eligibility.txt"],
                "action_taken": "tool:check_employee_eligibility",
            }
        answer = (
            f"Status: {emp['status']}\n"
            f"Employee: {emp['name']} ({emp['employee_id']})\n"
            f"Country: {emp['country']}\n"
            f"Employee Type: {emp['employee_type']}\n"
            f"Department: {emp['department']}"
        )
        return {
            "answer": answer,
            "sources": ["employee_eligibility.txt"],
            "action_taken": "tool:check_employee_eligibility",
            "tool_result": emp,
        }

    # Case 3: Pure policy question -> RAG
    rag_res = answer_question(question)
    return {
        "answer": rag_res["answer"],
        "sources": rag_res.get("sources", []),
        "action_taken": "rag",
    }


if __name__ == "__main__":
    scenarios = [
        ("What is the travel limit in India?", None),
        ("Is EMP001 eligible for business travel?", None),
        ("Can EMP001 take a ₹2,500 airport trip?", "EMP001"),
        ("Can EMP003 take a $50 airport trip?", "EMP003"),
    ]
    for q, emp in scenarios:
        print("=" * 60)
        print(f"Q: {q}")
        res = run_agent(q, employee_id=emp)
        print(f"Action: {res['action_taken']}")
        print(f"A:\n{res['answer']}")
        print(f"Sources: {res['sources']}")