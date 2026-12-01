# FastAPI Learning Roadmap (beginner → deployed)

Each stage ends with a small exercise. Do them in order; most build on `main.py`.

## Stage 0 — Prerequisites (about 1–2 weeks if you're new to Python)

| Topic | What to know | Exercise |
|---|---|---|
| **Python basics** | variables, `if`/`for`, functions, lists, dicts, classes, modules/imports, exceptions (`try`/`except`) | Write a script that stores todos in a list of dicts, with functions `add`, `list_all`, `mark_done`. |
| **Type hints** | `name: str`, `age: int = 0`, `list[str]`, `dict[str, int]`, `str \| None`. FastAPI *reads* these hints to validate data. | Add type hints to every function in your script. Run `pip install mypy` then `mypy script.py` and fix what it reports. |
| **Virtual environments** | `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install`, `pip freeze > requirements.txt`. A venv keeps each project's packages separate. | Make a fresh folder and venv, install `requests`, freeze it, delete `.venv`, then rebuild it from `requirements.txt`. |
| **HTTP & JSON basics** | methods (GET/POST/PUT/DELETE), status codes (200, 201, 204, 400, 404, 422, 500), headers, JSON | Use `curl` against `https://httpbin.org/get` and `/post` and read the responses. |
| **async basics** (optional at first) | what `async def` / `await` mean, and why they help with I/O | Read FastAPI's "Concurrency and async / await" docs page. |

## Stage 1 — First app, path & query parameters
- `app = FastAPI()`, `@app.get("/")`, running with `fastapi dev`, the auto docs at `/docs` and `/redoc`.
- **Path params** `/items/{item_id}` vs **query params** `/items?skip=0&limit=10`; defaults and optional (`str | None = None`).
- Validation with `Path()` and `Query()` (e.g. `Query(min_length=3)`).

**Exercise:** Add `GET /add?a=2&b=3` that returns `{"result": 5}`, then `GET /square/{n}` that rejects `n > 1000` using `Path(le=1000)`.

## Stage 2 — Request bodies with Pydantic
- `class Item(BaseModel)`, fields with defaults, `Field(min_length=..., gt=...)`, nested models, lists of models.
- How FastAPI decides where a parameter comes from: path, query, or body.
- What a **422** error means: the input failed validation.

**Exercise:** Add a `priority: int` field to `TodoCreate` that must be between 1 and 5, and a `tags: list[str] = []` field. Try sending bad data in `/docs`.

## Stage 3 — Response models & status codes
- `response_model=` to control and filter the output (for example, never return a `password` field).
- Separate input and output models (`TodoCreate` vs `Todo`, as in `main.py`).
- `status_code=201` for create and `204` for delete.

**Exercise:** Create `UserIn` (with password) and `UserOut` (without it). Make `POST /users` return `UserOut` and confirm the password never appears in the response.

## Stage 4 — Error handling
- `raise HTTPException(status_code=404, detail="...")`.
- Custom exception classes + `@app.exception_handler(...)`.
- Overriding the default validation-error format.

**Exercise:** Create `class TodoNotFound(Exception)` and a handler that returns `{"error": "todo_not_found", "id": ...}` with status 404. Use it everywhere in place of the repeated `HTTPException`.

## Stage 5 — Dependencies (`Depends`)
- Reusable functions FastAPI calls for you: shared query params, a DB session, the current user.
- Dependencies that use `yield` (for setup and cleanup).
- Organize a bigger app with `APIRouter` and multiple files.

**Exercise:** Write `def pagination(skip: int = 0, limit: int = 10)` and use it via `Depends` in `GET /todos`. Then move the todo routes into `routers/todos.py`.

## Stage 6 — Databases with SQLModel (or SQLAlchemy)
- SQLModel = Pydantic + SQLAlchemy in one class (by FastAPI's author). Start with SQLite.
- Engine, `Session`, `create_all`, `select()`, add/commit/refresh; a `get_session` dependency.
- Later: Alembic migrations, PostgreSQL.

**Exercise:** Replace the in-memory `todos` dict with a SQLite table using SQLModel. Restart the server and confirm the todos are still there.

## Stage 7 — Authentication & security
- Password hashing (`pwdlib` / `passlib` + bcrypt or argon2). Never store plain-text passwords.
- OAuth2 password flow + JWT tokens (`OAuth2PasswordBearer`, `pyjwt`).
- A `get_current_user` dependency to protect routes; CORS (`CORSMiddleware`) for browser frontends.

**Exercise:** Add `POST /register` and `POST /token`, then make the todo routes require login so each user sees only their own todos. (Follow the FastAPI tutorial's "Security" chapter.)

## Stage 8 — Testing
- `pytest` + FastAPI's `TestClient` (requests run against your app in memory, no server needed).
- Overriding dependencies in tests (`app.dependency_overrides`), using a temporary test database.

**Exercise:** `pip install pytest`, write `test_main.py` with tests for create → get → update → delete, plus a 404 case and a 422 case. Run `pytest`.

## Stage 9 — Deployment
- Settings from environment variables (`pydantic-settings`), a `requirements.txt`.
- Run in production with `fastapi run` (or `uvicorn main:app --host 0.0.0.0`).
- Docker (`Dockerfile` with `python:3.x-slim`), then a host such as Render, Railway, Fly.io, or FastAPI Cloud (`fastapi deploy`).

**Exercise:** Write a `Dockerfile`, build and run it locally (`docker build -t todo . && docker run -p 8001:80 todo`), then deploy it to one free host.

## Stage 10 — Going further
async DB drivers, background tasks, WebSockets, file uploads, logging, rate limiting, caching (Redis), a frontend that calls your API.

**Capstone:** a multi-user notes or bookmarks API with auth, SQLModel + Postgres, tests, Docker, deployed with a public URL.

---

### Best resources
- Official tutorial: https://fastapi.tiangolo.com/tutorial/ (excellent, read it in order)
- SQLModel docs: https://sqlmodel.tiangolo.com/
- Pydantic docs: https://docs.pydantic.dev/
