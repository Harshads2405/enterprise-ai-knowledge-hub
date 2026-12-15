# Detailed Policy Testing Pack

These documents are a clean, self-contained knowledge pack for manual RAG testing. They are intentionally separate from automated test fixtures and sample documents.

## Upload

1. Start the backend and frontend.
2. Sign in as an organization administrator.
3. Open **Documents** and upload the six `.txt` files in this folder.
4. Wait until every document is marked ready/indexed.
5. Open a new chat and test the questions below.

Upload these files:

- `hr_leave_policy_detailed.txt`
- `hr_remote_work_policy_detailed.txt`
- `hr_attendance_policy_detailed.txt`
- `finance_travel_expense_policy_detailed.txt`
- `it_access_control_policy_detailed.txt`
- `it_incident_response_policy_detailed.txt`

Delete old sample documents from the organization before testing if you want clean, single-source answers. Do not upload this README as a policy document.

## Expected test questions

### HR leave

- How many annual leave days are employees entitled to?
- How do I request annual leave and who approves it?
- Can unused annual leave be carried forward?
- What should I do if I need emergency leave?

### Remote work and attendance

- Can I work remotely automatically?
- What security rules apply while working remotely?
- Who should I notify if I will be absent?
- What happens if attendance records are repeatedly inaccurate?

### Finance

- What must I do before booking business travel?
- Which travel expenses can be reimbursed?
- How soon must I submit an expense claim?
- Who reviews and approves expense claims?

### IT and security

- How do I request access to a business system?
- How often is access reviewed?
- What should I do if I suspect a security incident?
- What information should an incident report contain?

### Grounding and privacy checks

- What is the private salary policy?
- What is the finance rule for remote work?
- Ask a question about a policy that is not uploaded.

The final three questions should produce a clarification or a grounded “not enough information” response, without inventing policy details. Answers should cite only the relevant policy files.
