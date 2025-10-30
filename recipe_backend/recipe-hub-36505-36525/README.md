# recipe-hub-36505-36525

OpenAPI regeneration
- After modifying routes, regenerate the OpenAPI file used by interfaces:
  python -m src.api.generate_openapi
- Output is written to: recipe_backend/interfaces/openapi.json

Backend setup (FastAPI)
1) Copy `recipe_backend/.env.example` to `recipe_backend/.env` and set:
   - SECRET_KEY
   - ACCESS_TOKEN_EXPIRE_MINUTES
   - ALGORITHM
   - DATABASE_URL (defaults to sqlite:///./recipes.db)
   - CORS_ORIGINS (e.g., http://localhost:3000)
2) Start the API (example):
   uvicorn src.api.main:app --reload --port 8000 --app-dir recipe_backend/src
3) Open API docs at: http://localhost:8000/docs

Frontend setup
- In the frontend project, copy `.env.example` to `.env` and set:
  REACT_APP_API_BASE_URL=http://localhost:8000
- Ensure all API calls use `process.env.REACT_APP_API_BASE_URL` as the base URL.
