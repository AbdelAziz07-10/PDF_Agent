# PDF Candidate Metadata

This app sends the uploaded PDF directly to Gemini for structured extraction; it does not extract text locally first.

## Run locally

```powershell
cd PDF_Agent
python -m pip install -r requirements.txt
$env:GEMINI_API_KEY = "your-gemini-api-key"
streamlit run app.py
```

You can also enter the API key in the app sidebar for local testing.

## Deploy with Streamlit secrets

For Streamlit Community Cloud, open the deployed app's **Settings → Secrets** and add:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
```

Save the setting to restart the app. The app reads the secret on the server and does not place it in a browser input. For other hosts, add `GEMINI_API_KEY` using their server-side environment-variable or secrets settings.

For local use, put your key in `PDF_Agent/.env`:

```dotenv
GEMINI_API_KEY=your-gemini-api-key
```

The `.env` file is ignored by Git. Do not commit or share your real key.
