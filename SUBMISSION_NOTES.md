> **Product continuity correction:** The required product is the same one selected in Milestone 4: Groww Mutual Funds. This is the separate Week 9 RAG & Context Engineering assignment, not the Week 10 milestone.

# Week 9 submission notes

- **GitHub:** https://github.com/siddhurj/week9-rag-context-engineering-groww-mutual-funds
- **Prototype:** https://week9-rag-context-engineering-groww-mutual-funds-nxrjuvyqdeqih.streamlit.app/
- **Pulse:** `outputs/weekly_product_pulse.md`
- **Fee explainer:** `outputs/fee_explainer.md`
- **Feedback CSV:** `data/feedback.csv`
- **Sources:** `sources.md`
- **README:** `README.md`
- **Approval evidence:** The app has a human approval gate and calls the Notion and Gmail REST APIs when Streamlit Secrets are configured. It appends a structured Notion record and creates a Gmail draft with no recipient; it never sends email.

## Actions completed outside the deployed app
After explicit human approval in the assistant conversation, a Week 9 Notion page was created and a Gmail draft was created. The Notion page is:
https://app.notion.com/p/42ebef2100b1812b96b4cc7c8f8cf580

The Gmail draft was created with the required subject and no recipient. It remains unsent.

## Deployment configuration still required
Before claiming the **deployed app's** live integrations have passed, configure `NOTION_TOKEN`, `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, and `GMAIL_REFRESH_TOKEN` in Streamlit Cloud Secrets, then add the Notion integration to the Week 9 destination page and test both actions. Do not paste these credentials into GitHub or chat.

## Important protocol distinction
The app uses direct Notion and Gmail REST API calls, not an MCP transport. The one-time actions completed in the assistant were executed through connected assistant tools. If the evaluator requires the app itself to speak MCP protocol, that remains a separate implementation requirement.

Before claiming completion, test the deployed app, verify the public links, and capture evidence of the Notion append and unsent Gmail draft.
