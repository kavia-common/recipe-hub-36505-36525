Recipe Hub Backend - Setup Notes

1) Environment
- Copy .env.example to .env and set values:
  SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, DATABASE_URL, CORS_ORIGINS
- Defaults allow SQLite and CORS from http://localhost:3000.

2) Run
uvicorn src.api.main:app --reload --port 3001 --app-dir recipe_backend/src

3) OpenAPI
- The interfaces/openapi.json is pre-generated.
- After changing routes, regenerate by running:
  python -m src.api.generate_openapi
(Ensure PYTHONPATH includes recipe_backend and env vars are set.)

4) CORS
- Configured to allow Authorization and Content-Type headers.
