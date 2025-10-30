Frontend Environment Notes

- Copy .env.example to .env in recipe_frontend.
- Ensure all API calls use process.env.REACT_APP_API_BASE_URL.
- Example:
  const api = axios.create({ baseURL: process.env.REACT_APP_API_BASE_URL });
