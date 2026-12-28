# Step 1: Foundation and Authentication

## Goal
User can register (customer/vendor), log in, receive a JWT, and see a welcome page.

## Run it
1. Create the database: `mysql -u root -p < docs/step1_schema.sql`
2. Backend:
   ```
   cd backend
   python -m venv venv
   venv\Scripts\activate          (Windows)   |   source venv/bin/activate (Linux/Mac)
   pip install -r requirements.txt
   copy .env.example .env         (edit DATABASE_URL password + SECRET_KEY)
   uvicorn app.main:app --reload
   ```
   Open http://127.0.0.1:8000/docs to test the API.
3. Frontend (new terminal):
   ```
   cd frontend
   pip install -r requirements.txt
   streamlit run app.py
   ```

## What to explain in college
| File | Purpose |
|---|---|
| core/config.py | Reads secrets from .env |
| core/database.py | SQLAlchemy engine, session per request |
| core/security.py | bcrypt password hashing, JWT create/decode |
| core/deps.py | get_current_user + role guard (RBAC) |
| models/user.py | users table as Python class (ORM) |
| schemas/user.py | Pydantic validation of requests/responses |
| routers/auth.py | register, login, me endpoints |
| frontend/utils/api_client.py | All HTTP calls from Streamlit |

## Flow
Register -> password hashed -> stored in MySQL -> Login -> JWT returned -> Streamlit stores it in session_state -> sent as `Authorization: Bearer <token>` on later calls.
