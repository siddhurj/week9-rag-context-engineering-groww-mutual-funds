> **Product continuity:** Groww Mutual Funds is retained from Milestone 4. This Week 9 build is a separate RAG/context-engineering deliverable.

# Workflow and architecture

```text
Public feedback CSV ──> Theme/evidence review ──> Candidate fee confusion
                                                   │
Official fee references ──> Chunked knowledge base ──> TF-IDF retrieval
                                                   │
                                                   v
                                      Metadata-rich context window
                                                   │
                              ┌────────────────────┴──────────────────┐
                              v                                       v
                     Weekly Product Pulse                  Fee explanation
                              └────────────────────┬──────────────────┘
                                                   v
                                          Human approval gate
                                                   │
                                  ┌────────────────┴────────────────┐
                                  v                                 v
                        Notion API append                  Gmail API draft
                        (selected page)                   (unsent, no recipient)
```

## Context design
- Keep public user reports distinct from official source material.
- Retrieve only official chunks for the fee explanation by default.
- Retain source IDs, URLs, source types and last-checked dates in the context window.
- Avoid treating a single report as proof of a systemic issue.
- Show retrieved passages to the reviewer before approval.

## Current implementation
- Retrieval is implemented locally using TF-IDF and cosine similarity.
- The fee explanation is assembled with a controlled template from curated source notes.
- After both approval checkboxes are selected, the app calls the Notion REST API to append a structured record and the Gmail API to create an unsent draft.
- The app never sends email. The Gmail draft has no recipient.
- The app requires Streamlit Secrets for a Notion integration token and Google OAuth client/refresh token. The Notion integration must be explicitly connected to the target Week 9 page.
- The app writes a local JSON audit record when the action is attempted; local audit files are not substitutes for the remote actions.

## Protocol distinction
The deployed Streamlit app uses the official Notion and Gmail REST APIs directly. These are live service integrations, but they are **not an MCP client transport**. The one-time Notion append and Gmail draft created during this project were executed through the connected assistant tools after human approval. Do not describe the app's REST calls as MCP protocol calls.

## Deployment gate
Until all Streamlit Secrets are configured and the Notion integration is added to the destination page, the live actions will return setup/access errors. Do not claim the deployed integration is working until a successful end-to-end test is captured.
