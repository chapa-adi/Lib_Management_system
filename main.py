from fastapi import FastAPI, Request
from app.data_base import init_db
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from app.routers import author, book, user, borrow_record

app = FastAPI(title="Library Management API", version="1.0.0")

templates = Jinja2Templates(directory="templates")
@app.on_event("startup")
def on_startup():
    """Initialize the database when the server starts."""
    init_db()

# Register routers
app.include_router(author.router)
app.include_router(book.router)
app.include_router(user.router)
app.include_router(borrow_record.router)

# Home route (renders template)
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})