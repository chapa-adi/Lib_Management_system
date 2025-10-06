from fastapi import APIRouter, Depends, HTTPException,Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlmodel import Session, select
from typing import List
from app.data_base import get_session
from app.models import Author, AuthorCreate
from app.dependencies import require_admin, require_librarian

router = APIRouter(prefix="/authors", tags=["Authors"])
templates = Jinja2Templates(directory="templates")

@router.get("/list",response_class=HTMLResponse)
def list_authors(request: Request, session: Session = Depends(get_session)):
    authors = session.exec(select(Author)).all()
    return templates.TemplateResponse("authors.html", {"request": request, "authors": authors})


# ✅ Anyone can view all authors
@router.get("/", response_model=List[Author])
def get_authors(session: Session = Depends(get_session)):
    authors = session.exec(select(Author)).all()
    return authors

# ✅ Anyone can view a single author
@router.get("/{author_id}", response_model=Author)
def get_author(author_id: int, session: Session = Depends(get_session)):
    author = session.get(Author, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author

# ✅ Librarians/Admins can create authors
@router.post("/", response_model=Author)
def create_author(
    author: AuthorCreate,
    session: Session = Depends(get_session),
    user=Depends(require_librarian)
):
    new_author = Author.from_orm(author)
    session.add(new_author)
    session.commit()
    session.refresh(new_author)
    return new_author

# ✅ Librarians/Admins can update authors
@router.put("/{author_id}", response_model=Author)
def update_author(
    author_id: int,
    updated: AuthorCreate,
    session: Session = Depends(get_session),
    user=Depends(require_librarian)
):
    author = session.get(Author, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    author.name = updated.name
    author.bio = updated.bio
    author.birthdate = updated.birthdate

    session.add(author)
    session.commit()
    session.refresh(author)
    return author

# ✅ Only Admins can delete authors
@router.delete("/{author_id}")
def delete_author(
    author_id: int,
    session: Session = Depends(get_session),
    user=Depends(require_admin)
):
    author = session.get(Author, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    session.delete(author)
    session.commit()
    return {"message": "Author deleted successfully"}
