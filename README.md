# Week 9 — RAGs & Context Engineering
## ReviewPulse RAG | Groww Mutual Funds

**Product continuity:** This project uses **Groww Mutual Funds**, the same product selected for Milestone 4. Week 9 is a separate implementation focused on RAG and context engineering; it is not the Week 10 ReviewPulse AI submission.

A Streamlit prototype demonstrating a retrieval-augmented workflow that takes public customer feedback and curated official fee-reference documents, retrieves relevant evidence, assembles a traceable context window, and produces a structured product pulse and customer fee explanation.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Workflow
1. Load `data/feedback.csv` (public discussions with source URLs, product scope, evidence type and confidence notes).
2. Review themes and evidence limitations in **Feedback intelligence**.
3. Enter a fee-related question in **RAG retrieval**. The app uses TF-IDF vector retrieval over `knowledge_base/fee_sources.jsonl` and ranks the most relevant chunks.
4. Inspect the retrieved passages and assembled context window. Each chunk retains source ID, source type, source title, URL, topic and last-checked date.
5. Review the weekly pulse and fee explainer in **Generated outputs**.
6. In **Approval & MCP demo**, tick both review/approval checkboxes and click the approval button. This creates `outputs/approval_record.json` and `outputs/gmail_draft_text.txt` locally.

## RAG and context engineering choices
- **Chunking:** Source notes are stored as small, topic-focused chunks in JSONL.
- **Metadata:** Each chunk carries a stable ID, source name, source type, URL, topic and last-checked date.
- **Retrieval:** `TfidfVectorizer` with unigram/bigram features ranks relevant chunks using cosine similarity.
- **Context assembly:** Retrieved chunks are assembled with provenance labels and source URLs. The UI can restrict retrieval to official sources, keeping customer reports separate from authoritative fee references.
- **Grounding:** The fee explanation is a controlled, source-grounded template. It must not invent scheme-specific rates or claim that the observed confusion is recurring.

## Approval and MCP status
The prototype's approval gate is a **simulated local approval step**. It writes local JSON and email-draft text only; it does not directly call Notion or Gmail APIs and never sends email. If the assignment requires real MCP actions, perform the Notion append and Gmail draft creation separately after explicit human approval, then capture screenshots/evidence. Do not describe local file writes as live MCP calls.

## Fee issue identified
A potential comprehension gap between BER shown as the primary expense-ratio figure on Groww and the broader TER disclosed elsewhere. The current feedback sample contains one independent Groww-specific BER/TER discussion. **Recurrence is not established**, so the project treats this as a candidate issue rather than a proven recurring problem.

## Limitations
- Public posts are self-selected, not representative support-ticket data.
- Some discussions are category-level or describe unverified individual reports.
- The knowledge base contains curated source notes, not a live crawl or a complete copy of the linked pages. Recheck official sources before using the explanation for customer support.
- TF-IDF is a lightweight local retrieval baseline, not a semantic embedding model.
- The app uses a controlled template for the generated explanation; it does not call an LLM by default.

## Project files
- `app.py` — Streamlit prototype
- `data/feedback.csv` — public feedback dataset
- `knowledge_base/fee_sources.jsonl` — retrieval corpus with metadata and provenance
- `outputs/weekly_product_pulse.md` — internal pulse
- `outputs/fee_explainer.md` — customer explanation
- `sources.md` — source register
- `WORKFLOW.md` — architecture and workflow notes
