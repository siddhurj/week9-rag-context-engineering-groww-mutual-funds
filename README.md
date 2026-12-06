# Week 9 — RAGs & Context Engineering
## ReviewPulse RAG | Groww Mutual Funds

**Product continuity:** This project uses **Groww Mutual Funds**, the same product selected for Milestone 4. Week 9 is a separate implementation focused on RAG and context engineering; it is not the Week 10 ReviewPulse AI submission.

A Streamlit prototype that takes a curated public customer-feedback CSV and official fee-reference notes, retrieves relevant evidence, assembles a traceable context window, and produces a structured weekly product pulse and customer fee explanation.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Workflow
1. Load `data/feedback.csv` with source URLs, product scope, evidence type and confidence notes.
2. Review the themes and evidence limitations in **Feedback intelligence**.
3. Enter a fee-related question in **RAG retrieval**. The app uses TF-IDF retrieval over `knowledge_base/fee_sources.jsonl`.
4. Inspect retrieved passages and the assembled context window. Each chunk retains source ID, source type, source title, URL, topic and last-checked date.
5. Review the weekly pulse and fee explainer in **Generated outputs**.
6. In **Approval & live actions**, tick both approval checkboxes and click the action button. When credentials are configured, the app appends the structured record to the selected Notion page and creates an **unsent Gmail draft**. The app never sends email.

## Live integration setup

The live Notion and Gmail actions require credentials configured in the Streamlit deployment. ChatGPT's connected Notion/Gmail accounts are not automatically available to the public Streamlit app.

### 1. Notion
1. Create an internal integration at [Notion integrations](https://www.notion.so/profile/integrations).
2. Give it access to read and insert content (the app appends blocks to a page).
3. Copy its internal integration secret.
4. Open the Week 9 Notion destination page: https://app.notion.com/p/42ebef2100b1812b96b4cc7c8f8cf580
5. Use the page's **••• → Connections / Add connections** option to add the integration. Without this share, the API will return an access error.
6. Add `NOTION_TOKEN` in Streamlit **App settings → Secrets**. The destination page ID is prefilled in `app.py`; optionally override it with `NOTION_PARENT_PAGE_ID`.

### 2. Gmail
1. In [Google Cloud Console](https://console.cloud.google.com/), create/select a project and enable the Gmail API.
2. Configure the OAuth consent screen. If the app is in Testing mode, add your own Gmail account as a test user.
3. In Google Cloud Console → Credentials, create an OAuth Client ID with application type **Web application**. Add this authorized redirect URI: `https://developers.google.com/oauthplayground`.
4. Open [Google OAuth 2.0 Playground](https://developers.google.com/oauthplayground/), open its settings, enable **Use your own OAuth credentials**, and enter the OAuth client ID and client secret.
5. In Step 1, enter the scope `https://www.googleapis.com/auth/gmail.compose`, authorize with the Gmail account that should own the draft, then exchange the authorization code in Step 2. Copy the **refresh token** from the token response. Treat it as a password.
6. Add these values in Streamlit **App settings → Secrets**:
   - `GMAIL_CLIENT_ID`
   - `GMAIL_CLIENT_SECRET`
   - `GMAIL_REFRESH_TOKEN`

The app creates the draft with the required subject and no recipient. It does not send email. Never add OAuth tokens, integration secrets, or a real `secrets.toml` file to GitHub.

**Protocol note:** The deployed app calls the official Notion and Gmail REST APIs directly. This is a live API integration behind a human approval gate, not an MCP protocol client.

### 3. Streamlit Cloud
After committing the changes, open the app's **Settings → Secrets**, add the credentials as TOML values, save, and let the app restart. Test the approval gate with both credentials configured. The UI reports Notion and Gmail success/failure separately.

Example secrets format (replace placeholders in Streamlit Cloud only):

```toml
NOTION_TOKEN = "secret_xxx"
GMAIL_CLIENT_ID = "your-oauth-client-id"
GMAIL_CLIENT_SECRET = "your-oauth-client-secret"
GMAIL_REFRESH_TOKEN = "your-google-oauth-refresh-token"
# Optional; defaults to the Week 9 Notion page ID
# NOTION_PARENT_PAGE_ID = "42ebef2100b1812b96b4cc7c8f8cf580"
```

## RAG and context engineering choices
- **Chunking:** Source notes are stored as small, topic-focused chunks in JSONL.
- **Metadata:** Each chunk carries a stable ID, source name, source type, URL, topic and last-checked date.
- **Retrieval:** `TfidfVectorizer` with unigram/bigram features ranks relevant chunks using cosine similarity.
- **Context assembly:** Retrieved chunks are assembled with provenance labels and source URLs. The UI can restrict retrieval to official sources, keeping customer reports separate from authoritative fee references.
- **Grounding:** The fee explanation is a controlled, source-grounded template. It must not invent scheme-specific rates or claim the observed confusion is recurring.

## Fee issue identified
A potential comprehension gap between BER shown as the primary expense-ratio figure on Groww and the broader TER disclosed elsewhere. The current feedback sample contains one independent Groww-specific BER/TER discussion. **Recurrence is not established**, so the project treats this as a candidate issue rather than a proven recurring problem.

## Limitations
- Public posts are self-selected, not representative support-ticket data.
- Some discussions are category-level or describe unverified individual reports.
- The knowledge base contains curated source notes, not a live crawl or a complete copy of linked pages. Recheck official sources before using the explanation for customer support.
- TF-IDF is a lightweight local retrieval baseline, not a semantic embedding model.
- The app uses a controlled template for the generated explanation; it does not call an LLM by default.
- Live integrations are only active after the secrets are configured and the Notion integration has access to the destination page.

## Project files
- `app.py` — Streamlit prototype and human approval gate
- `data/feedback.csv` — public feedback dataset
- `knowledge_base/fee_sources.jsonl` — retrieval corpus with metadata and provenance
- `outputs/weekly_product_pulse.md` — internal pulse
- `outputs/fee_explainer.md` — customer explanation
- `sources.md` — source register
- `WORKFLOW.md` — architecture and workflow notes
