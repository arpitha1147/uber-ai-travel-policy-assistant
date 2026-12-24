# Test Cases – AI Travel & Policy Assistant

| # | Category | Input / Question | Employee ID | Expected Action | Expected Result |
|---|----------|------------------|-------------|-----------------|-----------------|
| 1 | Policy Lookup (RAG) | What is the standard travel limit in India? | - | `rag` | Returns India travel policy limit (INR 2,000) with source `travel_policy_india.txt` |
| 2 | Policy Lookup (RAG) | What is the standard travel limit in the US? | - | `rag` | Returns US travel policy limit (USD 75) with source `travel_policy_us.txt` |
| 3 | Policy Lookup (RAG) | Can I use Uber for an airport trip late at night? | - | `rag` | Returns airport policy details with source `airport_policy.txt` |
| 4 | Hallucination Check | Does the company reimburse hotel expenses? | - | `rag` | Replies that the information is not available in the policy documents |
| 5 | Hallucination Check | Can I book a rental car? | - | `rag` | Replies that the information is not available in the policy documents |
| 6 | Eligibility Tool | Is EMP001 eligible for business travel? | EMP001 | `tool:check_employee_eligibility` | Status: `Eligible` (Aarav Sharma, India, Full-Time) |
| 7 | Eligibility Tool | Is EMP002 eligible for business travel? | EMP002 | `tool:check_employee_eligibility` | Status: `Not Eligible` (Priya Nair, India, Contractor) |
| 8 | Eligibility Tool | Is EMP003 eligible for business travel? | EMP003 | `tool:check_employee_eligibility` | Status: `Eligible` (John Miller, US, Full-Time) |
| 9 | Eligibility Tool | Is EMP004 eligible for business travel? | EMP004 | `tool:check_employee_eligibility` | Status: `Not Eligible` (Sara Lee, US, Intern) |
| 10 | Eligibility Edge Case | Is EMP999 eligible for business travel? | EMP999 | `tool:check_employee_eligibility` | Returns `No employee record found for EMP999.` |
| 11 | Trip Validation | Can EMP001 take a ₹1,500 airport trip? | EMP001 | `rag+tool:validate_trip` | Status: `Approved` (Reimbursable: ₹1,500, Review: ₹0) |
| 12 | Trip Validation | Can EMP001 take a ₹2,500 airport trip? | EMP001 | `rag+tool:validate_trip` | Status: `Needs Approval` (Reimbursable: ₹2,000, Review: ₹500) |
| 13 | Trip Validation | Can EMP003 take a $50 airport trip? | EMP003 | `rag+tool:validate_trip` | Status: `Approved` (Reimbursable: $50, Review: $0) |
| 14 | Trip Validation | Can EMP002 take a ₹1,000 business trip? | EMP002 | `tool:validate_trip` | Status: `Rejected` (contractor not eligible) |
| 15 | Late-Night Note | Can EMP001 take a ₹2,500 late night airport trip? | EMP001 | `rag+tool:validate_trip` | Status: `Needs Approval` + late-night safety compliance note |
| 16 | Follow-up Memory | Turn 1: `Can I take an airport trip?` -> Turn 2: `What if it costs ₹2,500?` | EMP001 | `rag` -> `rag+tool:validate_trip` | Remembers `Airport` context from Turn 1 and validates ₹2,500 |
| 17 | Empty Input | *(empty string)* | EMP001 | Client/API validation | Returns error message asking to enter a valid question |
| 18 | Clear History | Click **Clear History** button | EMP001 | `/clear` | Clears session history and resets dashboard UI |