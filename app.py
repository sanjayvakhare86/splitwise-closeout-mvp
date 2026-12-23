import json
import re
from decimal import Decimal, InvalidOperation
import streamlit as st
from openai import OpenAI
from pydantic import BaseModel, Field

st.set_page_config(page_title='Splitwise Close-Out Assistant', page_icon='✅', layout='centered')
st.title('Splitwise Close-Out Assistant')
st.caption('Independent prototype • No connection to Splitwise • No messages sent or payments made')
st.info('Paste an anonymized expense summary. Do not include names, UPI IDs, phone numbers, bank details or screenshots.')

class Output(BaseModel):
    status: str = Field(description='ready or needs_clarification')
    assumptions: list[str]
    questions: list[str]
    checklist: list[str]
    draft_message: str
    risks: list[str]

SYSTEM = '''You are a cautious group-expense close-out assistant for adult friends in India. Your task is to help the USER draft a voluntary, non-pressuring agreement for a short-lived group after a trip or meal. You never contact anyone or move money.
Rules:
1. Use ONLY facts explicitly provided in the user's anonymized input. Never invent amounts, participants, payments, dates, consent, or completed settlement.
2. A balance shown as owed is NOT proof of a payment. Never claim that anyone has paid unless the input explicitly says so; even then say 'reported as paid' and suggest verifying recording.
3. If amount, share, payment status, payer or timing is unclear, set status=needs_clarification and ask targeted questions. Do not silently resolve disputes.
4. Do not assign blame, threaten, pressure, or send reminders. Provide a message for optional manual sharing by the user only.
5. Do not request personal identifiers, bank details, UPI IDs or screenshots. Use labels like Person A.
6. Suggest that the group agree on a date only if mutually convenient, and allow rolling balances or opt-out.
7. Separate known facts from assumptions; avoid stating that all participants agreed.
8. Respond in the required structured format. Keep checklist to 3-6 concise actions and message under 110 words.
9. Do not change payment or UPI mechanics. For off-app payments, suggest recording only after confirming they happened.
10. If inputs contain identifiers, do not repeat them in output; ask user to remove them.
'''

SAMPLE = '''Group: weekend trip, 4 adults (Person A, B, C, D).
Expense 1: stay ₹8,000 paid by A, split equally among all four.
Expense 2: cab ₹2,000 paid by B, split equally among all four.
Expense 3: dinner ₹3,000 paid by C, split equally among A, B and C; D did not attend.
No one has confirmed any repayment yet. People have not agreed when to settle. One dinner item may need checking.'''

with st.form('settle'):
    summary = st.text_area('Anonymized expense summary', value=SAMPLE, height=220, max_chars=7000)
    context = st.text_area('Optional context (e.g., preferred tone or disputed item)', height=80, max_chars=1000)
    key = st.text_input('OpenAI API key (used only for this request)', type='password', help='Alternatively configure OPENAI_API_KEY in Streamlit secrets.')
    submit = st.form_submit_button('Generate close-out plan', type='primary')

def risk_flags(text):
    flags=[]
    if re.search(r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b', text): flags.append('Email address detected')
    if re.search(r'\b(?:\+?91[- ]?)?[6-9]\d{9}\b', text): flags.append('Possible Indian phone number detected')
    if re.search(r'\b[\w.\-]{2,}@[\w.\-]{2,}\b', text): flags.append('Possible UPI ID detected')
    if re.search(r'\b\d{12,19}\b', text): flags.append('Possible account/card number detected')
    return flags

def audit_numbers(text):
    # Detect explicit currency figures for human verification; do not treat them as proof of balances.
    return re.findall(r'(?:₹|INR\s*)\s*[\d,]+(?:\.\d{1,2})?',text,flags=re.I)

if submit:
    combined=summary+'\n'+context
    if len(summary.strip()) < 35:
        st.error('Add a brief description of the expenses and what is still unclear.')
    elif risk_flags(combined):
        st.error('Remove personal information before continuing: '+', '.join(risk_flags(combined)))
    else:
        api_key=key or st.secrets.get('OPENAI_API_KEY','')
        if not api_key:
            st.warning('An API key is required for the prompted AI workflow. Enter a key or set OPENAI_API_KEY in Streamlit secrets.')
        else:
            try:
                client=OpenAI(api_key=api_key, timeout=35.0, max_retries=1)
                response=client.beta.chat.completions.parse(
                    model='gpt-4o-mini', temperature=0,
                    messages=[{'role':'system','content':SYSTEM},{'role':'user','content':'Expense summary:\n'+summary+'\nOptional context:\n'+context}],
                    response_format=Output)
                result=response.choices[0].message.parsed
                if result is None: raise ValueError('Model returned no structured output.')
                st.success('Draft generated. Review all amounts and statuses before using.')
                st.subheader('Readiness')
                st.write(result.status.replace('_',' ').title())
                st.subheader('Questions to resolve')
                for q in result.questions: st.write('• '+q)
                st.subheader('Close-out checklist')
                for c in result.checklist: st.write('• '+c)
                st.subheader('Optional message to edit and share manually')
                st.text_area('Copy and edit', value=result.draft_message, height=150)
                with st.expander('Assumptions and risks'):
                    st.write({'assumptions':result.assumptions,'risks':result.risks,'amounts_mentioned_in_input':audit_numbers(summary)})
                st.download_button('Download structured JSON', data=result.model_dump_json(indent=2),file_name='closeout_plan.json',mime='application/json')
                st.caption('AI can make mistakes. No payment status has been verified by this app.')
            except Exception as e:
                st.error('Generation failed. Check API key, model access and network connection. Details: '+str(e)[:250])

with st.expander('How this workflow works'):
    st.markdown('**Input → privacy check → prompted LLM → Pydantic structured output → user review → optional manual sharing.** The app does not store expenses in a database or contact group members. The model provider processes submitted text under its API terms. Do not paste sensitive information.')
