# SmartHire Frontend

SmartHire is a React, TypeScript, Vite, Tailwind CSS, and TanStack Router frontend for the existing FastAPI prediction service.

## Run locally

1. Start the Python API from the project root:

   ```bash
   uvicorn api:app --reload
   ```

2. In `frontend/`, copy `.env.example` to `.env` and set `VITE_API_BASE_URL` if the API is not at `http://127.0.0.1:8000`.

3. Install and start the frontend:

   ```bash
   npm install
   npm run dev
   ```

The UI checks `GET /health`, posts pasted or mixed input to `POST /analyze-text`, and posts two uploaded files as multipart form data to `POST /analyze`. Supported files are PDF, DOCX, and TXT, up to 5 MB each. Scanned PDFs require OCR and are not supported.

For deployments, configure `FRONTEND_ORIGINS` on the API with the exact allowed browser origins. Do not expose a local development API publicly without appropriate deployment safeguards.
