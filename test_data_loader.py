import requests

BASE_URL = "http://127.0.0.1:8000"

# Create Authors

authors = [
    {
        "name": "George Orwell",
        "bio": "English novelist and essayist, critic of totalitarianism.",
        "birthdate": "1903-06-25"
    },
    {
        "name": "Jane Austen",
        "bio": "English novelist known primarily for her six major novels.",
        "birthdate": "1775-12-16"
    }
]

for author in authors:
    r = requests.post(f"{BASE_URL}/authors/", json=author)
    print("Created author:", r.json())

# Create Books

books = [
    {
        "title": "1984",
        "isbn": "9780451524935",
        "published_date": "1949-06-08",
        "status": "Available",
        "author_id": 1
    },
    {
        "title": "Pride and Prejudice",
        "isbn": "9780141439518",
        "published_date": "1813-01-28",
        "status": "Available",
        "author_id": 2
    }
]

for book in books:
    r = requests.post(f"{BASE_URL}/books/", json=book)
    print("Created book:", r.json())

# Create Users

users = [
    {
        "name": "Alice Johnson",
        "email": "alice@example.com",
        "password": "admin123",
        "role": "Admin"
    },
    {
        "name": "Bob Carter",
        "email": "bob@example.com",
        "password": "librarian123",
        "role": "Librarian"
    },
    {
        "name": "Charlie Brown",
        "email": "charlie@example.com",
        "password": "member123",
        "role": "Member"
    }
]

for user in users:
    r = requests.post(f"{BASE_URL}/users/register", json=user)
    print("Created user:", r.json())


#  Borrow Records

borrow_record = {
    "user_id": 3,
    "book_id": 1,
    "borrowed_at": "2025-10-05",
    "due_at": "2025-10-20"
}

r = requests.post(f"{BASE_URL}/borrow/", json=borrow_record)
print("Borrow record:", r.json())

print("\n Test data loaded successfully!")
