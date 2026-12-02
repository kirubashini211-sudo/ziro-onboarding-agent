# OnboardSure – New Hire Onboarding Document Verification Agent

A Streamlit prototype for HR operations to organize candidate onboarding documents and identify items needing human review.

## Features
- Upload PDF, TXT, PNG and JPG mock documents.
- Classifies the three requested categories using transparent keyword rules:
  - Aadhaar
  - Degree Certificate
  - Previous Experience Letter
- Flags missing categories, unreadable files and possible name differences.
- Creates a candidate-specific missing-document email draft (does not send).
- Downloads an organized ZIP pack containing uploaded files, a JSON report, checklist and email draft.
- Masks Aadhaar-like 12-digit numbers in the on-screen text preview.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push this repository to GitHub.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Select this repository, branch `main`, and main file `app.py`.
4. Click Deploy.

## How it works
The app extracts text from PDFs and text files, and attempts OCR for images if the local OCR engine is installed. It applies simple keyword rules to suggest a document category. It then checks whether all required categories were detected, flags unreadable or unclassified files, compares the candidate name with the resume name entered by the HR user, and drafts an email for missing items.

## Safe failure case
If a scanned PDF has no extractable text or OCR is unavailable, the app does **not** mark it as verified. It labels the file `Manual Review Required` and asks HR to inspect it manually.

## Important limitations and privacy
- This is a demonstration prototype, not a production identity-verification system.
- It does not authenticate Aadhaar, validate UIDAI records, detect forgery, confirm university accreditation, or determine legal work eligibility.
- Aadhaar and degree certificates have no standard expiry date; the app does not invent an expiry rule for them.
- Experience-letter dates are only checked for the presence of recognizable date-like text, not validated against an employer.
- Final decisions must be made by authorized HR personnel.
- Use synthetic/mock documents only. Never upload real Aadhaar numbers or sensitive candidate documents to a public demo.
- Email reminders are drafts only; no email is sent.
