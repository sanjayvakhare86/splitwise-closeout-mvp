# Splitwise Close-Out Assistant (Gemini free-tier edition)

Independent Streamlit MVP. Uses **Google Gemini 3.5 Flash-Lite**, which Google lists with free-tier input/output usage subject to quotas and availability. Not affiliated with Splitwise.

## Update your existing GitHub repository

Repository: https://github.com/sanjayvakhare86/splitwise-closeout-mvp

1. Replace the existing **root** `app.py` with the `app.py` in this package.
2. Replace the existing **root** `requirements.txt` with the new one.
3. Replace `README.md` if desired. Upload `tests/test_app.py` and `.github/workflows/tests.yml` to enable tests.
4. If your app was stored in `splitwise_mvp/`, replace those files **inside that folder instead** and update your Streamlit entrypoint accordingly. The included GitHub Actions workflow assumes root-level files.
5. Do not upload API keys or `.streamlit/secrets.toml`.

## Get a free-tier Gemini key

1. Sign into https://aistudio.google.com/api-keys with your Google account.
2. Create a Gemini API key for a project with free-tier access.
3. Open https://share.streamlit.io/ → your app → **Settings → Secrets**.
4. Replace the old OpenAI secret with:

```toml
GEMINI_API_KEY = "YOUR_GOOGLE_AI_STUDIO_KEY"
```

5. Save secrets. Streamlit normally redeploys when GitHub files change; reboot the app if necessary.
6. Test the sample input and click **Generate close-out plan**. The app should display questions, a checklist, a manually editable message and downloadable JSON.

**Do not paste your key in chat or commit it to GitHub.** If `GEMINI_API_KEY` is configured, visitors can use the app without entering their own key. Monitor quota: a public app can exhaust free-tier limits.

## Local testing

```bash
python -m pip install -r requirements.txt pytest
python -m pytest -q tests
streamlit run app.py
```

The unit tests do not call Gemini. A live end-to-end generation test requires your own API key and available quota.

## Important limitations

- The model may invent numbers or statuses. Verify outputs before sharing.
- The privacy check is heuristic, not a complete redaction tool.
- Free-tier requests are limited; Google may use free-tier content to improve products. Only submit anonymized data.
- No money movement, automated reminders, UPI integration, payment credentials or contact with group members.
- This MVP is **not** the separate AI discovery engine required by the assignment.
