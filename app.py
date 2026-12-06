import json, re
from pathlib import Path
from datetime import date
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).parent
FEEDBACK = ROOT / 'data' / 'feedback.csv'
KB = ROOT / 'knowledge_base' / 'fee_sources.jsonl'
OUT = ROOT / 'outputs'
OUT.mkdir(exist_ok=True)

st.set_page_config(page_title='Week 9 | RAG & Context Engineering', page_icon='🧠', layout='wide')
st.title('🧠 ReviewPulse RAG — Groww Mutual Funds')
st.caption('Week 9 · RAGs & Context Engineering | Same product as Milestone 4: Groww Mutual Funds | Retrieve evidence → assemble context → generate grounded product communication')
st.info('This prototype uses local TF‑IDF retrieval over a curated knowledge base and public-feedback CSV. It demonstrates retrieval and context assembly; it does not call a hosted LLM or crawl source websites live.')

@st.cache_data
def load_data():
    df = pd.read_csv(FEEDBACK).fillna('')
    docs = [json.loads(x) for x in KB.read_text(encoding='utf-8').splitlines() if x.strip()]
    return df, docs

df, docs = load_data()

@st.cache_resource
def build_index(documents):
    corpus = [d['text'] + ' ' + d['topic'] + ' ' + d['source_name'] for d in documents]
    vec = TfidfVectorizer(ngram_range=(1,2), stop_words='english')
    matrix = vec.fit_transform(corpus)
    return vec, matrix

vectorizer, matrix = build_index(docs)

def retrieve(query, k=3, official_only=False):
    pool = [(i,d) for i,d in enumerate(docs) if not official_only or d['source_type'].startswith('official')]
    qv = vectorizer.transform([query])
    scores = cosine_similarity(qv, matrix)[0]
    ranked = sorted(pool, key=lambda x: scores[x[0]], reverse=True)[:k]
    return [{**d, 'score': float(scores[i])} for i,d in ranked]

def make_context(results):
    blocks=[]
    for d in results:
        blocks.append(f"[{d['chunk_id']} | {d['source_type']} | {d['source_name']}]\n{d['text']}\nSource: {d['url']}")
    return '\n\n'.join(blocks)

pulse = '''# Weekly Product Pulse — Groww Mutual Funds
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

**Limitation:** Public posts are self-selected; some are category-level. Do not infer prevalence or confirmed defects.'''

st.markdown('### Workflow overview')
c1,c2,c3,c4 = st.columns(4)
c1.metric('Feedback records', len(df))
c2.metric('Knowledge chunks', len(docs))
c3.metric('Top themes', '3')
c4.metric('Retrieval method', 'TF‑IDF')

t1,t2,t3,t4 = st.tabs(['1 · Feedback intelligence','2 · RAG retrieval','3 · Generated outputs','4 · Approval & MCP demo'])
with t1:
    st.subheader('Feedback intelligence layer')
    st.write('The feedback CSV is the unstructured customer-signal input. Each row retains its source URL, product scope, evidence type and confidence notes.')
    st.dataframe(df[['review_id','date','source','product_scope','theme','evidence_type','confidence']], use_container_width=True, hide_index=True)
    st.markdown('**Top themes identified**')
    for theme, desc in [
        ('Plan and fee clarity','BER vs TER display questions and Direct vs Regular plan uncertainty.'),
        ('Order and SIP visibility','NAV timing, unit-allocation progress and returns visibility questions.'),
        ('Portfolio accuracy and trust','Individual invested-amount reports and discussion of a reported display dispute.')]:
        st.markdown(f'- **{theme}:** {desc}')
    st.warning('Fee confusion signal: BER vs TER is a potential comprehension gap. The current sample contains one independent Groww-specific BER/TER discussion, so recurrence is not established.')
with t2:
    st.subheader('RAG retrieval and context engineering')
    query = st.text_input('Ask a question about the fee issue', 'Why can the expense ratio shown on Groww look lower than the TER?')
    k = st.slider('Number of retrieved chunks', 1, 4, 3)
    official_only = st.checkbox('Retrieve only official source documents', value=True)
    retrieved = retrieve(query, k=k, official_only=official_only)
    st.markdown('**Retrieved evidence**')
    for item in retrieved:
        with st.expander(f"{item['chunk_id']} · {item['source_name']} · relevance {item['score']:.3f}"):
            st.caption(f"Type: {item['source_type']} | Last checked: {item['last_checked']}")
            st.write(item['text'])
            st.markdown(f"[Open source]({item['url']})")
    st.markdown('**Assembled context window**')
    st.code(make_context(retrieved), language='text')
    st.caption('Context engineering: retrieval is restricted to official sources when selected; every chunk carries source type, title, URL, topic and last-checked metadata. Customer feedback is kept separate from authoritative fee references.')
with t3:
    st.subheader('Generated product and customer outputs')
    st.markdown('#### Weekly Product Pulse')
    st.markdown(pulse)
    st.divider()
    st.markdown('#### RAG-grounded customer fee explainer')
    fee_query = 'Explain BER and TER difference on Groww, what is displayed and where customer should verify TER.'
    fee_context = retrieve(fee_query, k=3, official_only=True)
    st.markdown('**Retrieved source context**')
    for item in fee_context:
        st.markdown(f"- **{item['source_name']}** — {item['text']} ([source]({item['url']}))")
    st.markdown('**Customer explanation (assembled only from retrieved source notes)**')
    bullets = [
        'Groww says the main expense-ratio figure shown on its fund-details page is BER, not TER.',
        'This can make the displayed figure lower than the broader TER disclosed elsewhere.',
        'TER is the broader annual expense measure associated with operating a mutual fund scheme.',
        'Scheme expenses are reflected in the scheme’s NAV; they are not a separate transaction fee debited from your bank account for each purchase.',
        'TER can change. Check the latest scheme-level TER disclosure for the relevant scheme and date.',
        'When comparing costs, confirm that you are comparing the same scheme and plan type (Direct or Regular).'
    ]
    for b in bullets: st.markdown(f'- {b}')
    st.caption('Last checked: 6 December 2026 · This is an educational explanation, not investment advice.')
    st.markdown('**Official sources**')
    st.markdown('- [Groww — Why Groww shows BER](https://groww.in/updates/groww-now-shows-base-expense-ratio-instead-of-total-expense-ratio)')
    st.markdown('- [AMFI — TER disclosures](https://www.amfiindia.com/ter-of-mf-schemes)')
with t4:
    st.subheader('Human approval gate')
    st.write('Review the outputs before allowing the prototype to create its local action evidence.')
    a = st.checkbox('I reviewed the weekly pulse, customer explanation and retrieved sources.')
    b = st.checkbox('I approve creating the structured record and email-draft text.')
    if st.button('Approve and create local evidence', type='primary', disabled=not (a and b)):
        rec = {
            'date': str(date(2026,12,6)),
            'top_themes': ['Plan and fee clarity','Order and SIP visibility','Portfolio accuracy and trust'],
            'weekly_pulse': pulse,
            'identified_fee_issue': {'issue':'Potential confusion between BER shown on Groww and broader TER','evidence':'One independent Groww-specific public discussion in this sample','recurrence_established':False},
            'explanation_bullets': bullets,
            'source_links': ['https://groww.in/updates/groww-now-shows-base-expense-ratio-instead-of-total-expense-ratio','https://www.amfiindia.com/ter-of-mf-schemes'],
            'retrieved_chunks': [x['chunk_id'] for x in fee_context],
            'approval': {'human_approved': True, 'mode':'local prototype evidence only'}
        }
        (OUT/'approval_record.json').write_text(json.dumps(rec,indent=2,ensure_ascii=False),encoding='utf-8')
        email = 'Subject: Weekly Product Pulse + Customer Clarification — Groww Mutual Funds\n\n'+pulse+'\n\nCUSTOMER FEE EXPLANATION\n'+'\n'.join('• '+x for x in bullets)+'\n\nSources:\n'+'\n'.join(rec['source_links'])
        (OUT/'gmail_draft_text.txt').write_text(email,encoding='utf-8')
        st.success('Approval recorded. Local JSON and email-draft text files created.')
    st.warning('Important: This app demonstrates a simulated approval gate and writes local files. It does not call Notion or Gmail APIs and does not send email. Any real MCP append or Gmail draft must be performed separately after explicit approval.')
    if (OUT/'approval_record.json').exists():
        st.markdown('**Existing local evidence**')
        st.code('outputs/approval_record.json\noutputs/gmail_draft_text.txt')

st.sidebar.header('Project information')
st.sidebar.markdown('**Week 9 · RAGs & Context Engineering**')
st.sidebar.markdown('Product: Groww Mutual Funds (Milestone 4 selection)')
st.sidebar.markdown('Retrieval: TF‑IDF similarity over curated chunks')
st.sidebar.markdown('Generation: controlled, source-grounded template')
st.sidebar.markdown('Approval: simulated local approval gate')
st.sidebar.markdown('[GitHub repository](https://github.com/)')
