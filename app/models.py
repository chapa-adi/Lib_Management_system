from sqlmodel import SQLModel, Field, Relationship
from datetime import date
from typing import Optional, List
from enum import Enum

# -------------------------
# AUTHOR MODELS
# -------------------------
class AuthorBase(SQLModel):
    name: str
    bio: Optional[str] = None
    birthdate: Optional[date] = None


class Author(AuthorBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # Relationship with Book
    books: List["Book"] = Relationship(back_populates="author")


class AuthorCreate(AuthorBase):
    pass


# -------------------------
# BOOK MODELS
# -------------------------
class BookBase(SQLModel):
    isbn: str
    title: str
    published_date: date
    status: str = "Available"
    author_id: Optional[int] = Field(default=None, foreign_key="author.id")


class Book(BookBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # Relationship back to Author
    author: Optional[Author] = Relationship(back_populates="books")

    # Relationship to BorrowRecord (cascade delete added)
    borrow_records: List["BorrowRecord"] = Relationship(
        back_populates="book",
        sa_relationship_kwargs={"cascade": "all, delete"}
    )
    

    

class BookCreate(BookBase):
    pass

class UserRole(str, Enum):
    admin = "Admin"
    librarian = "Librarian"
    member = "Member"


#  User base model (shared fields)
class UserBase(SQLModel):
    name: str
    email: str
    role: UserRole
    is_active: bool = True


#  User table model
class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password_hash: str

    borrow_records: List["BorrowRecord"] = Relationship(back_populates="user")


# Model for user creation (with plain password)
class UserCreate(UserBase):
    password: str


# Model for login
class UserLogin(SQLModel):
    email: str
    password: str

# -------------------------
# BORROW RECORD MODEL
# -------------------------
class BorrowRecordBase(SQLModel):
    user_id: int = Field(foreign_key="user.id")
    book_id: int = Field(foreign_key="book.id")
    borrowed_at: date
    due_at: date
    returned_at: Optional[date] = None


class BorrowRecord(BorrowRecordBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user: Optional["User"] = Relationship(back_populates="borrow_records")
    book: Optional["Book"] = Relationship(back_populates="borrow_records")

