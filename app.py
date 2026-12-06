import json
import os
import re
from pathlib import Path
from datetime import date
from typing import Any

import pandas as pd
import requests
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).parent
FEEDBACK = ROOT / "data" / "feedback.csv"
KB = ROOT / "knowledge_base" / "fee_sources.jsonl"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

NOTION_VERSION = "2022-06-28"
GITHUB_URL = "https://github.com/siddhurj/week9-rag-context-engineering-groww-mutual-funds"

st.set_page_config(page_title="Week 9 | RAG & Context Engineering", page_icon="🧠", layout="wide")
st.title("🧠 ReviewPulse RAG — Groww Mutual Funds")
st.caption("Week 9 · RAGs & Context Engineering | Same product as Milestone 4: Groww Mutual Funds")
st.info("This prototype uses local TF-IDF retrieval over a curated knowledge base and public-feedback CSV. It does not call a hosted LLM or crawl source websites live.")

@st.cache_data
def load_data():
    df = pd.read_csv(FEEDBACK).fillna("")
    docs = [json.loads(x) for x in KB.read_text(encoding="utf-8").splitlines() if x.strip()]
    return df, docs

df, docs = load_data()

@st.cache_resource
def build_index(documents):
    corpus = [d["text"] + " " + d["topic"] + " " + d["source_name"] for d in documents]
    vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    return vec, vec.fit_transform(corpus)

vectorizer, matrix = build_index(docs)

def retrieve(query, k=3, official_only=False):
    pool = [(i, d) for i, d in enumerate(docs) if not official_only or d["source_type"].startswith("official")]
    scores = cosine_similarity(vectorizer.transform([query]), matrix)[0]
    ranked = sorted(pool, key=lambda x: scores[x[0]], reverse=True)[:k]
    return [{**d, "score": float(scores[i])} for i, d in ranked]

def make_context(results):
    return "\n\n".join(
        f"[{d['chunk_id']} | {d['source_type']} | {d['source_name']}]\n{d['text']}\nSource: {d['url']}"
        for d in results
    )

pulse = """# Weekly Product Pulse — Groww Mutual Funds
**Review window:** 14 Sep–6 Dec 2026 | **Evidence:** public discussions; small, self-selected and non-representative.

## Top themes
1. **Plan and fee clarity:** Questions about BER/TER and Direct vs Regular plan treatment, including MF Prime.
2. **Order and SIP visibility:** Discussions about NAV timing, unit-allocation progress and delayed returns visibility; reported causes are unverified.
3. **Portfolio accuracy and trust:** Individual reports about invested-amount discrepancies and a separately discussed portfolio-display dispute; neither establishes a general defect.

## Customer excerpts
- “The expense ratio displayed on Groww was just 0.26%...” — Reddit, 19 Nov 2026.
- “I invest my mutual funds through groww. I have observed this pattern every time my SIP is deducted.” — Reddit, 29 Oct 2026.
- “I noticed a discrepancy of approximately ₹14,000 in my invested amount on the Groww dashboard in September.” — Reddit, 19 Nov 2026.

## Key observation
The clearest opportunity is to make plan type, expense-ratio definitions and transaction status easier to understand. These are questions and individual reports, not verified system failures or prevalence.

## Action ideas
1. Explain BER and TER together and label Direct/Regular status clearly.
2. Show a timestamped SIP/order timeline from payment to unit allotment and portfolio update.
3. Add portfolio-value reconciliation details and links to transaction history/statements.

**Limitation:** Public posts are self-selected; some are category-level. Do not infer prevalence or confirmed defects."""

fee_bullets = [
    "Groww says the main expense-ratio figure shown on its fund-details page is BER, not TER.",
    "This can make the displayed figure lower than the broader TER disclosed elsewhere.",
    "TER is the broader annual expense measure associated with operating a mutual fund scheme.",
    "Scheme expenses are reflected in the scheme’s NAV; they are not a separate transaction fee debited from your bank account for each purchase.",
    "TER can change. Check the latest scheme-level TER disclosure for the relevant scheme and date.",
    "When comparing costs, confirm that you are comparing the same scheme and plan type (Direct or Regular).",
]
source_links = [
    "https://groww.in/updates/groww-now-shows-base-expense-ratio-instead-of-total-expense-ratio",
    "https://www.amfiindia.com/ter-of-mf-schemes",
]
themes = ["Plan and fee clarity", "Order and SIP visibility", "Portfolio accuracy and trust"]
fee_issue = {
    "issue": "Potential confusion between BER shown on Groww and broader TER",
    "evidence": "One independent Groww-specific public discussion in the available sample",
    "recurrence_established": False,
}

def get_secret(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name, default)
        if value:
            return str(value)
    except Exception:
        pass
    return os.getenv(name, default)

def build_record(retrieved_chunks: list[str]) -> dict[str, Any]:
    return {
        "date": str(date.today()),
        "top_themes": themes,
        "weekly_pulse": pulse,
        "identified_fee_issue": fee_issue,
        "explanation_bullets": fee_bullets,
        "source_links": source_links,
        "retrieved_chunks": retrieved_chunks,
        "approval": {"human_approved": True, "mode": "live Notion append and Gmail draft"},
    }

def notion_append(record: dict[str, Any]) -> dict[str, str]:
    token = get_secret("NOTION_TOKEN")
    parent_id = get_secret("NOTION_PARENT_PAGE_ID", "42ebef2100b1812b96b4cc7c8f8cf580")
    if not token or not parent_id:
        raise RuntimeError("Notion is not configured. Add NOTION_TOKEN to Streamlit Secrets and invite that Notion integration to the Week 9 Notion page. NOTION_PARENT_PAGE_ID is prefilled in the app.")
    content_lines = [
        {"type": "heading_2", "heading_2": {"rich_text": [{"type": "text", "text": {"content": f"Weekly Product Pulse — {record['date']}"}}]}},
        {"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": "Product: Groww Mutual Funds | Same product as Milestone 4"}}]}},
        {"type": "heading_3", "heading_3": {"rich_text": [{"type": "text", "text": {"content": "Top themes"}}]}},
    ]
    for theme in record["top_themes"]:
        content_lines.append({"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": theme}}]}})
    content_lines.extend([
        {"type": "heading_3", "heading_3": {"rich_text": [{"type": "text", "text": {"content": "Weekly Product Pulse"}}]}},
        {"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": record["weekly_pulse"][:1800]}}]}},
        {"type": "heading_3", "heading_3": {"rich_text": [{"type": "text", "text": {"content": "Identified fee issue"}}]}},
        {"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": record["identified_fee_issue"]["issue"] + ". " + record["identified_fee_issue"]["evidence"] + ". Recurrence established: No."}}]}},
        {"type": "heading_3", "heading_3": {"rich_text": [{"type": "text", "text": {"content": "Customer fee explanation"}}]}},
    ])
    for bullet in record["explanation_bullets"]:
        content_lines.append({"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": bullet}}]}})
    content_lines.append({"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": "Official sources: " + " | ".join(record["source_links"])}}]}})
    headers = {"Authorization": f"Bearer {token}", "Notion-Version": NOTION_VERSION, "Content-Type": "application/json"}
    # Idempotency guard: prevent duplicate daily pulse blocks if Gmail fails and the user retries.
    next_url = f"https://api.notion.com/v1/blocks/{parent_id}/children?page_size=100"
    existing_titles = set()
    while next_url:
        check = requests.get(next_url, headers=headers, timeout=30)
        check.raise_for_status()
        payload = check.json()
        for block in payload.get("results", []):
            block_type = block.get("type", "")
            rich = block.get(block_type, {}).get("rich_text", [])
            title = "".join(part.get("plain_text", "") for part in rich)
            if title:
                existing_titles.add(title)
        next_url = payload.get("next_cursor")
        if next_url:
            next_url = f"https://api.notion.com/v1/blocks/{parent_id}/children?page_size=100&start_cursor={next_url}"
    daily_title = f"Weekly Product Pulse — {record['date']}"
    if daily_title in existing_titles:
        return {"parent_page_id": parent_id, "appended_blocks": "0", "already_exists": True}
    response = requests.patch(
        f"https://api.notion.com/v1/blocks/{parent_id}/children",
        headers=headers,
        json={"children": content_lines},
        timeout=30,
    )
    response.raise_for_status()
    return {"parent_page_id": parent_id, "appended_blocks": str(len(content_lines)), "already_exists": False}

def gmail_access_token() -> str:
    access = get_secret("GMAIL_ACCESS_TOKEN")
    if access:
        return access
    client_id = get_secret("GMAIL_CLIENT_ID")
    client_secret = get_secret("GMAIL_CLIENT_SECRET")
    refresh_token = get_secret("GMAIL_REFRESH_TOKEN")
    if not all([client_id, client_secret, refresh_token]):
        raise RuntimeError("Gmail is not configured. Add GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET and GMAIL_REFRESH_TOKEN to Streamlit Secrets.")
    response = requests.post(
        "https://oauth2.googleapis.com/token",
        data={"client_id": client_id, "client_secret": client_secret, "refresh_token": refresh_token, "grant_type": "refresh_token"},
        timeout=30,
    )
    if not response.ok:
        try:
            detail = response.json()
            error_code = detail.get("error", "unknown_error")
            error_description = detail.get("error_description", response.reason)
        except ValueError:
            error_code = "http_error"
            error_description = response.reason
        raise RuntimeError(
            f"Google OAuth token refresh failed ({response.status_code}, {error_code}): "
            f"{error_description}. Check that GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET "
            f"belong to the same active OAuth client, and that GMAIL_REFRESH_TOKEN "
            f"was generated using that exact client pair."
        )
    return response.json()["access_token"]

def gmail_create_draft(record: dict[str, Any]) -> dict[str, str]:
    import base64
    from email.message import EmailMessage
    token = gmail_access_token()
    message = EmailMessage()
    message["Subject"] = "Weekly Product Pulse + Customer Clarification —"
    message.set_content(
        record["weekly_pulse"] + "\n\nCUSTOMER FEE EXPLANATION\n"
        + "\n".join(f"{i+1}. {item}" for i, item in enumerate(record["explanation_bullets"]))
        + "\n\nLast checked: 6 December 2026\n\nOfficial sources:\n"
        + "\n".join(record["source_links"])
    )
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    response = requests.post(
        "https://gmail.googleapis.com/gmail/v1/users/me/drafts",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={"message": {"raw": raw}},
        timeout=30,
    )
    response.raise_for_status()
    result = response.json()
    return {"draft_id": result.get("id", ""), "message_id": result.get("message", {}).get("id", "")}

st.markdown("### Workflow overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Feedback records", len(df))
c2.metric("Knowledge chunks", len(docs))
c3.metric("Top themes", "3")
c4.metric("Retrieval method", "TF-IDF")

t1, t2, t3, t4 = st.tabs(["1 · Feedback intelligence", "2 · RAG retrieval", "3 · Generated outputs", "4 · Approval & live actions"])
with t1:
    st.subheader("Feedback intelligence layer")
    st.write("The feedback CSV is the unstructured customer-signal input. Each row retains its source URL, product scope, evidence type and confidence notes.")
    st.dataframe(df[["review_id", "date", "source", "product_scope", "theme", "evidence_type", "confidence"]], use_container_width=True, hide_index=True)
    st.markdown("**Top themes identified**")
    for theme, desc in [
        ("Plan and fee clarity", "BER vs TER display questions and Direct vs Regular plan uncertainty."),
        ("Order and SIP visibility", "NAV timing, unit-allocation progress and returns visibility questions."),
        ("Portfolio accuracy and trust", "Individual invested-amount reports and discussion of a reported display dispute."),
    ]:
        st.markdown(f"- **{theme}:** {desc}")
    st.warning("Fee confusion signal: BER vs TER is a potential comprehension gap. The current sample contains one independent Groww-specific BER/TER discussion, so recurrence is not established.")
with t2:
    st.subheader("RAG retrieval and context engineering")
    query = st.text_input("Ask a question about the fee issue", "Why can the expense ratio shown on Groww look lower than the TER?")
    k = st.slider("Number of retrieved chunks", 1, 4, 3)
    official_only = st.checkbox("Retrieve only official source documents", value=True)
    retrieved = retrieve(query, k=k, official_only=official_only)
    st.markdown("**Retrieved evidence**")
    for item in retrieved:
        with st.expander(f"{item['chunk_id']} · {item['source_name']} · relevance {item['score']:.3f}"):
            st.caption(f"Type: {item['source_type']} | Last checked: {item['last_checked']}")
            st.write(item["text"])
            st.markdown(f"[Open source]({item['url']})")
    st.markdown("**Assembled context window**")
    st.code(make_context(retrieved), language="text")
    st.caption("Retrieved chunks retain source type, title, URL, topic and last-checked metadata. Customer feedback stays separate from authoritative fee references.")
with t3:
    st.subheader("Generated product and customer outputs")
    st.markdown("#### Weekly Product Pulse")
    st.markdown(pulse)
    st.divider()
    st.markdown("#### RAG-grounded customer fee explainer")
    fee_context = retrieve("Explain BER and TER difference on Groww, what is displayed and where customer should verify TER.", k=3, official_only=True)
    st.markdown("**Retrieved source context**")
    for item in fee_context:
        st.markdown(f"- **{item['source_name']}** — {item['text']} ([source]({item['url']}))")
    st.markdown("**Customer explanation**")
    for item in fee_bullets:
        st.markdown(f"- {item}")
    st.caption("Last checked: 6 December 2026 · Educational explanation, not investment advice.")
    st.markdown("**Official sources**")
    st.markdown(f"- [Groww — Why Groww shows BER]({source_links[0]})")
    st.markdown(f"- [AMFI — TER disclosures]({source_links[1]})")
with t4:
    st.subheader("Human approval gate")
    st.write("Review the outputs before enabling either live action. Approval creates a Notion update and an unsent Gmail draft; it never sends email.")
    review_ok = st.checkbox("I reviewed the weekly pulse, fee explanation and source links.")
    approve = st.checkbox("I approve appending this record to Notion and creating an unsent Gmail draft.")
    if st.button("Approve and run live actions", type="primary", disabled=not (review_ok and approve)):
        record = build_record([x["chunk_id"] for x in fee_context])
        notion_done = False
        gmail_done = False
        errors = []
        try:
            notion_result = notion_append(record)
            notion_done = True
            if notion_result.get("already_exists"):
                st.info("Today's Notion pulse is already present. Skipped append to prevent a duplicate.")
            else:
                st.success(f"Notion append completed ({notion_result['appended_blocks']} blocks).")
        except Exception as exc:
            errors.append(f"Notion: {exc}")
            st.error(f"Notion action failed: {exc}")
        try:
            draft_result = gmail_create_draft(record)
            gmail_done = True
            st.success(f"Gmail draft created (draft ID: {draft_result['draft_id']}). It has no recipient and has not been sent.")
        except Exception as exc:
            errors.append(f"Gmail: {exc}")
            st.error(f"Gmail draft creation failed: {exc}")
        record["live_actions"] = {
            "notion_appended": notion_done,
            "gmail_draft_created": gmail_done,
            "errors": errors,
        }
        (OUT / "approval_record.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
        st.info("Local audit evidence saved in outputs/approval_record.json. These audit files do not replace the live Notion/Gmail actions.")
    st.markdown("#### Integration setup")
    st.write("Add these values under Streamlit Community Cloud → App → Settings → Secrets. Never paste tokens into GitHub.")
    st.code('''NOTION_TOKEN = "secret_xxx"
NOTION_PARENT_PAGE_ID = "your-notion-parent-page-id"
GMAIL_CLIENT_ID = "your-oauth-client-id"
GMAIL_CLIENT_SECRET = "your-oauth-client-secret"
GMAIL_REFRESH_TOKEN = "your-google-oauth-refresh-token"''', language="toml")
    st.caption("The Notion integration must be invited to the destination page. The Google OAuth client needs the Gmail API enabled and the gmail.compose scope. The Gmail draft is created without a recipient and is never sent.")
    st.warning("Until these secrets are configured and tested, the live actions will return clear setup errors. The app will not silently claim success.")
    if (OUT / "approval_record.json").exists():
        st.markdown("**Latest local audit file:** outputs/approval_record.json")

st.sidebar.header("Project information")
st.sidebar.markdown("**Week 9 · RAGs & Context Engineering**")
st.sidebar.markdown("Product: Groww Mutual Funds (Milestone 4 selection)")
st.sidebar.markdown("Retrieval: TF-IDF over curated chunks")
st.sidebar.markdown("Generation: controlled, source-grounded template")
st.sidebar.markdown("Approval: human-gated live Notion append + unsent Gmail draft")
st.sidebar.markdown(f"[GitHub repository]({GITHUB_URL})")
