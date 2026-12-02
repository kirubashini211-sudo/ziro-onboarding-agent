import streamlit as st
from pathlib import Path
from datetime import datetime
import re, zipfile, io, json

st.set_page_config(page_title="OnboardSure | HR Verification Agent", page_icon="📄", layout="wide")

REQUIRED = {
    "Aadhaar": ["aadhaar", "uidai", "government of india", "unique identification"],
    "Degree Certificate": ["degree", "bachelor", "university", "graduation", "certificate", "provisional"],
    "Previous Experience Letter": ["experience", "relieving", "employment", "worked", "designation", "to whom it may concern"]
}

def read_text(upload):
    name = upload.name.lower()
    raw = upload.getvalue()
    if name.endswith((".txt", ".md", ".csv")):
        return raw.decode("utf-8", errors="ignore")
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return ""
    if name.endswith((".png", ".jpg", ".jpeg")):
        try:
            import pytesseract
            from PIL import Image
            return pytesseract.image_to_string(Image.open(io.BytesIO(raw)))
        except Exception:
            return ""
    return ""

def classify(text, filename):
    sample = (text + " " + filename).lower()
    scores = {kind: sum(word in sample for word in words) for kind, words in REQUIRED.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "Unclassified"

def mask_aadhaar(text):
    return re.sub(r"(?<!\d)(\d{4})[\s-]?(\d{4})[\s-]?(\d{4})(?!\d)", r"XXXX-XXXX-\3", text)

def analyze(upload):
    text = read_text(upload)
    kind = classify(text, upload.name)
    readable = bool(text.strip())
    findings = []
    if not readable:
        findings.append("Text could not be extracted. Manual review required (scanned/image files may need OCR setup).")
    if kind == "Unclassified":
        findings.append("Document type could not be identified from its name/content.")
    if kind == "Aadhaar":
        findings.append("Aadhaar has no standard expiry date; this demo does not authenticate Aadhaar or verify UIDAI records.")
    elif kind == "Degree Certificate":
        findings.append("Degree certificates generally do not have an expiry date; verify institution and award details manually.")
    elif kind == "Previous Experience Letter":
        dates = re.findall(r"\b(?:\d{1,2}[/-]){1,2}\d{2,4}\b", text)
        if not dates:
            findings.append("No recognizable date found. Check employment dates manually.")
    if readable and kind != "Unclassified":
        findings.append("Document type appears consistent with its text/name; authenticity is not verified.")
    status = "Manual Review Required" if (not readable or kind == "Unclassified") else "Preliminary Check Passed"
    return {"filename": upload.name, "type": kind, "status": status, "readable": readable,
            "findings": findings, "safe_preview": mask_aadhaar(text[:1200]) if readable else ""}

st.title("📄 OnboardSure")
st.subheader("New Hire Onboarding Document Verification Agent")
st.caption("Demo prototype • Rule-based document triage • Human review required for final decisions")

with st.sidebar:
    st.header("Candidate details")
    candidate = st.text_input("Candidate full name", placeholder="e.g. Ananya Kumar")
    resume_name = st.text_input("Name as shown on resume", placeholder="e.g. Ananya R Kumar")
    email = st.text_input("Candidate email", placeholder="candidate@example.com")
    st.info("Use mock/sample documents only. Do not upload real Aadhaar or other sensitive identity documents.")

st.markdown("### 1. Upload onboarding documents")
uploads = st.file_uploader("Upload PDF, TXT, PNG or JPG files", type=["pdf","txt","md","csv","png","jpg","jpeg"], accept_multiple_files=True)

if st.button("Verify documents", type="primary", disabled=not uploads):
    st.session_state["results"] = [analyze(f) for f in uploads]
    st.session_state["candidate"] = candidate.strip() or "Candidate"
    st.session_state["resume_name"] = resume_name.strip()
    st.session_state["email"] = email.strip()

results = st.session_state.get("results", [])
if results:
    cand = st.session_state.get("candidate", "Candidate")
    res_name = st.session_state.get("resume_name", "")
    st.markdown("### 2. Verification results")
    if res_name and cand.lower() != res_name.lower():
        st.warning(f"Name difference detected between candidate details ('{cand}') and resume ('{res_name}'). Please review manually.")
    cols = st.columns(3)
    for idx, kind in enumerate(REQUIRED):
        found = [r for r in results if r["type"] == kind]
        cols[idx].metric(kind, "Found" if found else "Missing")
    for r in results:
        with st.expander(f"{r['filename']} — {r['type']}"):
            st.write("**Status:**", r["status"])
            st.write("**Text readable:**", "Yes" if r["readable"] else "No")
            for finding in r["findings"]:
                st.write("•", finding)
            if r["safe_preview"]:
                st.caption("Masked text preview")
                st.code(r["safe_preview"])
    missing = [k for k in REQUIRED if not any(r["type"] == k for r in results)]
    st.markdown("### 3. Missing document checklist")
    if missing:
        for item in missing:
            st.write(f"☐ {item}")
    else:
        st.success("All three required document categories were detected. This is not proof of authenticity or completeness.")
    st.markdown("### 4. Candidate reminder email draft")
    recipient = st.session_state.get("email", "") or "[candidate email]"
    missing_lines = "\n".join(f"- {x}" for x in missing) if missing else "- No missing document category detected in this demo."
    body = f"""Subject: Onboarding documents – action required

Dear {cand},

Thank you for completing the onboarding submission.

Our preliminary review shows the following document items need your attention:
{missing_lines}

Please share the missing documents or contact HR if you need assistance. Any document marked for manual review will be checked by the HR team.

Regards,
HR Operations Team"""
    st.text_area("Email draft (not sent)", body, height=220)
    st.caption("This app only prepares a draft. It does not send emails or contact candidates.")
    pack = io.BytesIO()
    with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED) as z:
        report = {"candidate": cand, "results": results, "missing_documents": missing,
                  "generated_at": datetime.utcnow().isoformat() + "Z",
                  "notice": "Preliminary triage only. Human verification required."}
        z.writestr("verification_report.json", json.dumps(report, indent=2))
        z.writestr("missing_checklist.txt", "\n".join(missing) if missing else "No missing categories detected")
        z.writestr("email_draft.txt", body)
        for f in uploads:
            z.writestr("uploaded_documents/" + Path(f.name).name, f.getvalue())
    st.download_button("Download organized onboarding pack (.zip)", pack.getvalue(),
                       file_name="onboarding_pack.zip", mime="application/zip")

with st.expander("How this demo works / limitations"):
    st.write("""
- Extracts text from PDFs and text files; attempts OCR for images when OCR dependencies are available.
- Uses transparent keyword rules to classify Aadhaar, degree certificates and experience letters.
- Checks whether text can be read, flags missing categories and simple name differences, and drafts a reminder email.
- It does not authenticate identity documents, validate university accreditation, detect forgery, or decide employment eligibility.
- Aadhaar and degree certificates do not have a standard expiry date. Unclear or scanned documents must be manually reviewed.
- Use synthetic sample data only. Do not upload real identity documents to this public demo.
""")
