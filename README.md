# PaperTrail AI

PaperTrail AI helps people understand government documents. Upload a PDF or image, get a plain-language explanation, and ask follow-up questions about what the document says. Scheme browsing and eligibility preparation are available as secondary features.

PaperTrail is an informational tool, not a government service. AI explanations can be wrong, and government authorities make all final decisions.

## User workflow

1. **Open PaperTrail** at `http://localhost:5173`.
2. **Go to Documents** and select a PDF, JPG, JPEG, or PNG file (up to 10 MB).
3. **Review the upload.** PaperTrail stores the file locally, extracts searchable PDF text, and tries local OCR for images/scanned documents when Tesseract is installed. It suggests a document type, which you can correct.
4. **Choose whether to use AI.** Check the consent box for that document. The file may contain personal information.
5. **Select "Explain this document"** to send the selected file to OpenAI and receive a plain-language summary. The summary is saved in your local database.
6. **Ask a follow-up question** about that document. Consent is required for each AI action; the file and question are sent only after you press the corresponding button.
7. **Check the original document** for important names, dates, amounts, deadlines, and instructions. Delete the upload from Documents when you no longer need it.

PDF, JPG, JPEG, and PNG are file formats. The document-type selector describes what the file contains, such as an application form, government notice, scheme guideline, Aadhaar card, or income certificate.

## Requirements

- Windows PowerShell
- Node.js 20 or newer with npm
- Standard (GIL-enabled) CPython 3.13
- Tesseract OCR is optional. Install it separately if you want local OCR for scanned images and PDFs.

## First-time setup

Open PowerShell in the project root (`Papertrail-AI-1`). If `.venv313` does not already exist, create it:

```powershell
py -3.13 -m venv .venv313
```

Install backend and frontend dependencies:

```powershell
.\.venv313\Scripts\python.exe -m pip install -r backend\requirements.txt
npm install
npm --prefix frontend install
```

## Configure OpenAI (optional)

Copy `.env.example` to `.env` if `.env` does not exist. In the root `.env`, set:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-6-luna
```

Keep the key in the backend environment. Never put it in frontend code or commit `.env`. ChatGPT or Codex access does not include API credits; OpenAI API usage may be billed separately.

Without an API key, the app can still upload documents, extract available text, browse schemes, and use the local eligibility/checklist features. AI explanations and document questions require a configured key.

## Start the app

From the project root, run:

```powershell
npm run dev
```

Open the frontend at `http://localhost:5173`. The backend runs at `http://127.0.0.1:8000`, its health endpoint is `http://127.0.0.1:8000/api/v1/health`, and its developer documentation is at `http://127.0.0.1:8000/docs`.

Stop both services with `Ctrl+C` in the terminal running `npm run dev`.

## Schemes and eligibility

The **Schemes** page is a secondary feature. The included Student Support Scheme is fabricated demonstration data, not an actual government program. Do not use it to make an application. Eligibility checks use deterministic Python rules and do not guarantee approval.

## Privacy and local storage

Uploaded files are stored under `uploads/`; application data and saved summaries are stored in `papertrail.db`. These are local files and are ignored by Git. No authentication is configured, so the prototype is intended for one local user and should not be exposed to the public internet or used on a shared machine.

PaperTrail does not send a document to OpenAI automatically. It sends the selected file only when you consent and press **Explain this document** or **Ask this document**. The API key stays on the backend. AI does not make authoritative eligibility or approval decisions.

## OCR for scanned files

The `pytesseract` Python wrapper is installed with the backend requirements. Windows also needs the Tesseract OCR application and English language data for local OCR. Install the Windows build from [UB Mannheim's Tesseract page](https://github.com/UB-Mannheim/tesseract/wiki). If Tesseract is not in its default location, set `TESSERACT_CMD` in `.env` to the full path of `tesseract.exe`. Restart the app after changing environment settings. For Hindi OCR, install Hindi language data and set `OCR_LANGUAGE=eng+hin` (or `hin`).

If local OCR is unavailable, PaperTrail reports that no local text was extracted. With OpenAI configured, you may still choose to send the selected image or PDF for an AI explanation.

## Run tests

With dependencies installed, run:

```powershell
.\.venv313\Scripts\python.exe -m pytest
```

## Credits

Made by **Daraqshan Deeba** at the **OpenAI Codex Community Event**.
