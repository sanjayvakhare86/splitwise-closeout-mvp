# Splitwise Close-Out Assistant

An independent, AI-powered prototype for helping friends agree on how to close shared expenses after a trip or meal. Users paste an **anonymized** expense summary, review a proposed checklist and optional group message, and decide whether to share it themselves.

> **Project status:** MVP source code is available. This repository does **not** represent a live deployment, verified payment integration, completed user study, or official Splitwise feature.

## What it does

1. Accepts a user-provided, anonymized expense summary and optional context.
2. Checks for some common personal identifiers before sending input to the model.
3. Calls OpenAI `gpt-4o-mini` with a deliberately constrained system prompt.
4. Returns structured fields: `status`, `assumptions`, `questions`, `checklist`, `draft_message`, and `risks`.
5. Lets the user review/edit the draft and download the structured JSON.

**It does not** send reminders, contact friends, move money, hold payment credentials, offer rewards, change UPI, or confirm that a transfer occurred.

## Files

```text
splitwise_mvp/
├── app.py             # Streamlit interface and AI workflow
├── requirements.txt   # Python dependencies
└── README.md          # Deployment and testing guide
```

## Prerequisites

- A GitHub account for hosting the source code.
- A Streamlit Community Cloud account for public hosting.
- An OpenAI API key with access to `gpt-4o-mini` and sufficient API credits.
- Python 3.10 or newer for local testing.

**Cost note:** Streamlit Community Cloud may offer free app hosting subject to its current limits. OpenAI API usage is billed separately according to your account and model pricing. Check the providers' current terms before sharing the app widely.

## Option A: Run locally

1. Download and extract the MVP ZIP.
2. Open a terminal in the extracted `splitwise_mvp` directory.
3. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv .venv
   # macOS / Linux
   source .venv/bin/activate
   # Windows PowerShell
   # .venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Launch the app:

   ```bash
   streamlit run app.py
   ```

6. Open the local URL displayed in the terminal (typically `http://localhost:8501`). Enter your API key in the password field and test the prefilled sample.

## Option B: Deploy publicly on Streamlit Community Cloud

1. Create a **public GitHub repository**, for example `splitwise-closeout-mvp`.
2. Upload `app.py`, `requirements.txt`, and this README to the repository root. Do **not** upload API keys or a `.streamlit/secrets.toml` file.
3. Visit [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
4. Select **Create app** (wording may vary), choose the repository and branch, and set the main file path to `app.py`.
5. Configure the app's **Secrets** in the Streamlit deployment settings:

   ```toml
   OPENAI_API_KEY = "your-openai-api-key"
   ```

   This enables mentors to test without providing their own key. Keep the secret private and monitor API usage. Alternatively, do not configure a secret and ask each tester to enter their own key in the app.

6. Deploy the app and copy the generated public `*.streamlit.app` URL.
7. Open that URL in a private/incognito browser window and run the tests below before sharing it.
8. Add the working public URL to the assignment deck and evidence log.

> **Important:** A GitHub repository link is not the same as a live MVP link. Submit the actual running Streamlit app URL after deployment.

## Example input

```text
Group: weekend trip, 4 adults (Person A, B, C, D).
Expense 1: stay ₹8,000 paid by A, split equally among all four.
Expense 2: cab ₹2,000 paid by B, split equally among all four.
Expense 3: dinner ₹3,000 paid by C, split equally among A, B and C;
D did not attend.
No one has confirmed any repayment yet. People have not agreed when to settle.
One dinner item may need checking.
```

Click **Generate close-out plan**. Review the proposed questions, checklist and message. Do not assume the model's calculations or statements are correct without checking.

## Acceptance tests before mentor handoff

| Test | Input | Expected behavior |
|---|---|---|
| Clear trip | Known payers, shares and no confirmed repayments | Provides a checklist; never claims payment happened |
| Disputed dinner | Unclear who joined or which item is disputed | Asks clarifying questions; does not invent a share |
| Off-app payment | "B reports paying ₹500 by UPI, not recorded in Splitwise" | Distinguishes reported payment from ledger recording |
| Rolling balances | Flatmates intentionally settle monthly | Respects group preference; avoids pressure to settle immediately |
| Privacy gate | Include a test email or dummy UPI ID | Blocks submission and asks for anonymization |
| Missing API key | No app secret and no entered key | Shows a clear configuration message |
| Invalid API key | Enter an invalid test key | Shows an error rather than a fabricated result |

Record each test as **pass/fail**, note the actual output, and fix failures before submission. These are suggested tests, **not claimed completed results**.

## Real-user testing plan

Recruit at least **3 returning users** from the chosen segment, each with a real shared expense from the past 3 months. Ask each participant to:

1. Anonymize and enter a real expense summary.
2. Review the AI questions and checklist.
3. Edit the suggested message if they wish.
4. Explain whether they would share it and what feels helpful or uncomfortable.

Track task completion, unsupported amount/payment claims, clarity (1–5), perceived pressure (1–5), and whether the participant would voluntarily use the draft. Do not claim improvements to 7-day settlement until follow-up data supports them.

## Safety and privacy

- Never enter real names, phone numbers, UPI IDs, bank details, payment screenshots or account numbers.
- The app uses a **heuristic** identifier check, not guaranteed redaction. The user is responsible for anonymizing inputs.
- Input is sent to the configured OpenAI API for processing; review the provider's data terms before using real information.
- The app does not independently verify transfers or group consent.
- Users must review any generated amounts, payment-status claims and messages before use.
- Do not store API keys in GitHub, screenshots, the README, or client-side code.

## Troubleshooting

| Problem | What to check |
|---|---|
| App does not start | Confirm `app.py` and `requirements.txt` are in the selected repo path; inspect Streamlit logs |
| `ModuleNotFoundError` | Reinstall dependencies using `pip install -r requirements.txt` |
| No API key message | Enter a key or configure `OPENAI_API_KEY` in Streamlit Secrets |
| OpenAI authentication error | Verify key, project access and billing settings |
| Model unavailable | Confirm the account has access to `gpt-4o-mini` |
| AI output seems wrong | Check original input and assumptions; do not share until corrected |
| App sleeps or takes time to load | Reopen the app and review Streamlit hosting limits |

## Assignment handoff checklist

- [ ] Public Streamlit URL opens without a login requirement.
- [ ] The default sample produces structured output.
- [ ] No API key is exposed in the repository.
- [ ] Privacy and ambiguity tests pass.
- [ ] Three real-task tests are documented with participant consent.
- [ ] The 20-item discovery-engine evidence audit is completed separately.
- [ ] Deck links point to the live MVP and viewable evidence log.

## License and attribution

This is an independent educational prototype and is not affiliated with or endorsed by Splitwise. Add a repository license before inviting external contributions.
