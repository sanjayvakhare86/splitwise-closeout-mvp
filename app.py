"""Independent Splitwise Close-Out Assistant using Google's Gemini API."""
import os
import re
import streamlit as st
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

MODEL = 'gemini-3.5-flash-lite'

class CloseOutPlan(BaseModel):
    status: str = Field(description='ready or needs_clarification')
    assumptions: list[str]
    questions: list[str]
    checklist: list[str]
    draft_message: str
    risks: list[str]

SYSTEM = '''You are a cautious group-expense close-out assistant for adults in India.
Use only facts explicitly given in the anonymized expense summary. Never invent amounts, participants, dates, payments, consent, or settlement completion.
An outstanding balance is NOT proof of a payment. Even if someone reports paying by UPI or cash, say 'reported paid' and advise verifying and recording it separately in the expense app.
If a split, participant, item, payment status or timing is unclear, set status to needs_clarification and ask targeted questions. Do not resolve disputes by guessing.
Produce a voluntary, non-pressuring close-out checklist (3-6 actions) and a friendly draft under 110 words for the user to edit and share manually if they wish.
Do not send messages, automated reminders or nudges, offer rewards, or alter payment methods. Respect groups that intentionally roll balances forward.
Never request or repeat personal names, phone numbers, UPI IDs, bank details or screenshots. Use Person A, B, etc.
Do not assert group agreement or completed payment. Make uncertainties explicit. Return the specified structured JSON fields only.'''

SAMPLE = '''Group: weekend trip, 4 adults (Person A, B, C, D).
Expense 1: stay ₹8,000 paid by A, split equally among all four.
Expense 2: cab ₹2,000 paid by B, split equally among all four.
Expense 3: dinner ₹3,000 paid by C, split equally among A, B and C; D did not attend.
No one has confirmed any repayment yet. People have not agreed when to settle. One dinner item may need checking.'''

def risk_flags(text: str) -> list[str]:
    flags = []
    if re.search(r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b', text): flags.append('Email address')
    if re.search(r'\b(?:\+?91[- ]?)?[6-9]\d{9}\b', text): flags.append('Possible phone number')
    if re.search(r'\b[\w.\-]{2,}@[\w.\-]{2,}\b', text): flags.append('Possible UPI ID')
    if re.search(r'\b\d{12,19}\b', text): flags.append('Possible account/card number')
    return flags

def audit_numbers(text: str) -> list[str]:
    return re.findall(r'(?:₹|INR\s*)\s*[\d,]+(?:\.\d{1,2})?', text, flags=re.I)

def generate_plan(summary: str, context: str, api_key: str) -> CloseOutPlan:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL,
        contents='Anonymized expense summary:\n'+summary+'\nOptional context:\n'+context,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            temperature=0,
            response_mime_type='application/json',
            response_schema=CloseOutPlan,
        ),
    )
    if not response.text:
        raise ValueError('The model returned no JSON response. Try a shorter, anonymized summary.')
    return CloseOutPlan.model_validate_json(response.text)

def configured_key() -> str:
    try:
        return st.secrets.get('GEMINI_API_KEY', '') or os.getenv('GEMINI_API_KEY', '')
    except (FileNotFoundError, KeyError):
        return os.getenv('GEMINI_API_KEY', '')

def main():
    st.set_page_config(page_title='Splitwise Close-Out Assistant', page_icon='✅', layout='centered')
    st.title('Splitwise Close-Out Assistant')
    st.caption('Independent prototype • Powered by Google Gemini • No Splitwise integration • No payments or messages sent')
    st.info('Use anonymized expenses only. Do not include names, UPI IDs, phone numbers, bank details or screenshots.')
    server_key = configured_key()
    with st.form('closeout'):
        summary = st.text_area('Anonymized expense summary', value=SAMPLE, height=210, max_chars=7000)
        context = st.text_area('Optional context (preferred tone, disputed item)', height=85, max_chars=1000)
        own_key = st.text_input('Google Gemini API key (optional if app owner configured one)', type='password') if not server_key else ''
        submitted = st.form_submit_button('Generate close-out plan', type='primary')
    if submitted:
        flags = risk_flags(summary+'\n'+context)
        if len(summary.strip()) < 35:
            st.error('Please describe the expenses and what is unclear.')
        elif flags:
            st.error('Remove personal details before continuing: '+', '.join(flags))
        elif not (server_key or own_key):
            st.warning('Configure GEMINI_API_KEY in Streamlit Secrets, or enter a Google AI Studio API key.')
        else:
            try:
                with st.spinner('Preparing your close-out plan...'):
                    plan = generate_plan(summary, context, server_key or own_key)
                st.success('Draft generated. Verify every amount and payment status before sharing.')
                st.subheader('Readiness')
                st.write(plan.status.replace('_', ' ').title())
                st.subheader('Questions to resolve')
                for item in plan.questions: st.write('• '+item)
                st.subheader('Close-out checklist')
                for item in plan.checklist: st.write('• '+item)
                st.subheader('Optional message: edit and share manually')
                st.text_area('Copyable draft', plan.draft_message, height=155)
                with st.expander('Assumptions, risks and amount audit'):
                    st.write({'assumptions':plan.assumptions, 'risks':plan.risks, 'amounts_in_input':audit_numbers(summary)})
                st.download_button('Download structured JSON', plan.model_dump_json(indent=2), 'closeout_plan.json', 'application/json')
                st.caption('The AI cannot verify transfers or agreement. Nothing is sent to your group.')
            except Exception as exc:
                msg = str(exc)
                if '429' in msg or 'RESOURCE_EXHAUSTED' in msg:
                    st.error('Gemini free-tier request limit reached. Check your quota in Google AI Studio and try again after it resets.')
                elif 'API_KEY_INVALID' in msg or 'API key not valid' in msg or '401' in msg:
                    st.error('Gemini API key is invalid. Create or check the key in Google AI Studio.')
                elif '404' in msg or 'NOT_FOUND' in msg:
                    st.error('Model unavailable for this account. Check model access and update MODEL in app.py.')
                else:
                    st.error('AI generation failed. Check Google AI Studio model access and Streamlit logs. '+msg[:180])
    with st.expander('How it works and privacy'):
        st.write('User input → identifier check → prompted Gemini model → Pydantic-validated JSON → user review and optional manual sharing. No automated reminders, payments or credentials are collected. Input is processed by Google under its Gemini API terms. Free-tier inputs may be used to improve Google products; avoid sensitive data.')

if __name__ == '__main__':
    main()
