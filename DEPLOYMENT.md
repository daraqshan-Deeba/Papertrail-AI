# Deployment notes

This prototype is designed for local development. It has no authentication, per-user data isolation, or production upload storage. Do not deploy it with real personal documents or expose its API publicly.

For a future deployment, host the Vite frontend as static assets and run the FastAPI app as an ASGI service with Uvicorn. Set `DATABASE_URL` to a managed PostgreSQL database, configure a private persistent document store, add authentication and authorization, and restrict CORS to the deployed frontend origin. Keep credentials in the deployment environment, not in frontend code.

SQLite and the local `uploads/` directory are suitable only for a single local development instance. Hosting providers may discard local files or charge for storage and compute; review their current terms before choosing a provider. No hosting service or permanent free tier is assumed here.

Use an HTTPS reverse proxy to route `/api` to FastAPI and serve the React build separately. FastAPI's `/docs` should be disabled or access-restricted in a public deployment. Re-check official scheme sources on a documented schedule before presenting any record as verified.

OpenAI explanations are optional. Keep `OPENAI_API_KEY` in the backend's secret environment, never in frontend bundles or source control. The UI requires user consent before sending the question and retrieved scheme record, pasted guideline text, or checklist labels/status to OpenAI. Uploaded files and eligibility answers are not sent by these features. Keep deterministic eligibility and readiness calculations in Python. Review the API provider's current data retention, privacy, and billing terms before enabling the integration for users.
