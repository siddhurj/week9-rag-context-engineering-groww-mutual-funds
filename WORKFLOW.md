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
                                  Local JSON + email-draft evidence
```

## Context design
- Keep public user reports distinct from official source material.
- Retrieve only official chunks for the fee explanation by default.
- Retain source IDs, URLs, source types and last-checked dates in the context window.
- Avoid treating a single report as proof of a systemic issue.
- Show retrieved passages to the reviewer before approval.

## Current implementation boundary
Retrieval is implemented locally using TF-IDF and cosine similarity. The explanation is assembled with a controlled template from the retrieved source notes. The approval action writes local evidence files only; live Notion/Gmail actions are not called from the app.
