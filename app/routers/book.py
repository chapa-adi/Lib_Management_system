from fastapi import APIRouter, Depends, HTTPException, Query,Request
from sqlmodel import Session, select
from typing import List
from app.data_base import get_session
from app.models import Book, BookCreate, Author
from app.dependencies import require_admin, require_librarian
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix="/books", tags=["Books"])

templates = Jinja2Templates(directory="templates")


@router.get("/list", response_class=HTMLResponse)
def list_books(request: Request, session: Session = Depends(get_session)):
    books = session.exec(select(Book)).all()
    return templates.TemplateResponse("books.html", {"request": request, "books": books})

# ✅ Anyone can view
@router.get("/", response_model=List[Book])
def get_books(session: Session = Depends(get_session)):
    books = session.exec(select(Book)).all()
    return books


# ✅ Only librarians or admins can create a book
@router.post("/", response_model=Book)
def create_book(
    book: BookCreate,
    session: Session = Depends(get_session),
    user=Depends(require_librarian)
):
    new_book = Book.from_orm(book)
    session.add(new_book)
    session.commit()
    session.refresh(new_book)
    return new_book


# ✅ Get book by ID (anyone)
@router.get("/{book_id}", response_model=Book)
def get_book(book_id: int, session: Session = Depends(get_session)):
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


# ✅ Only librarians or admins can update a book
@router.put("/{book_id}", response_model=Book)
def update_book(
    book_id: int,
    updated: BookCreate,
    session: Session = Depends(get_session),
    user=Depends(require_librarian)
):
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    book.isbn = updated.isbn
    book.published_date = updated.published_date
    book.status = updated.status
    book.author_id = updated.author_id

    session.add(book)
    session.commit()
    session.refresh(book)
    return book


# ✅ Only admins can delete books
@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    session: Session = Depends(get_session),
    user=Depends(require_admin)
):
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    session.delete(book)
    session.commit()
    return {"message": "Book deleted successfully"}


# ✅ Search and filter books (public)
@router.get("/search/", response_model=List[Book])
def search_books(
    title: str | None = Query(None, description="Search by title"),
    isbn: str | None = Query(None, description="Search by ISBN"),
    author_name: str | None = Query(None, description="Search by author name"),
    status: str | None = Query(None, description="Search by status (Available/Borrowed)"),
    session: Session = Depends(get_session)
):
    query = select(Book)

    if title:
        query = query.where(Book.title.ilike(f"%{title}%"))
    if isbn:
        query = query.where(Book.isbn == isbn)
    if status:
        query = query.where(Book.status.ilike(f"%{status}%"))
    if author_name:
        query = query.join(Author).where(Author.name.ilike(f"%{author_name}%"))

    results = session.exec(query).all()
    if not results:
        raise HTTPException(status_code=404, detail="No books found matching criteria")
    return results
