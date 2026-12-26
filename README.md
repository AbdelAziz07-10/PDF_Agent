# PDF Candidate Metadata

This app sends the uploaded PDF directly to Gemini for structured extraction; it does not extract text locally first.

## Run locally

```powershell
cd PDF_Agent
python -m pip install -r requirements.txt
$env:GEMINI_API_KEY = "your-gemini-api-key"
streamlit run app.py
```

You can also enter the API key in the app sidebar. For deployment, install from this folder's `requirements.txt` and configure `GEMINI_API_KEY` in the hosting environment or the host's Streamlit secrets.

For local use, put your key in `PDF_Agent/.env`:

```dotenv
GEMINI_API_KEY=your-gemini-api-key
```

The `.env` file is ignored by Git. Do not commit or share your real key.
