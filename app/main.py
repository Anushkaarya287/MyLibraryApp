from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import date, timedelta
from enum import Enum

app = FastAPI(
    title="My Library System",
    description="A simple but powerful library management system",
    version="1.0.0"
)

# ========== MODELS ==========
class BookStatus(str, Enum):
    AVAILABLE = "available"
    BORROWED = "borrowed"
    LOST = "lost"

class Book(BaseModel):
    id: Optional[int] = None  # Made optional! Auto-assigned by server
    title: str
    author: str
    isbn: Optional[str] = None
    year: Optional[int] = None
    status: BookStatus = BookStatus.AVAILABLE

class Member(BaseModel):
    id: Optional[int] = None  # Made optional! Auto-assigned by server
    name: str
    email: str
    phone: Optional[str] = None
    membership_date: date = date.today()

class BorrowRecord(BaseModel):
    id: Optional[int] = None
    book_id: int
    member_id: int
    borrow_date: date
    due_date: date
    return_date: Optional[date] = None
    fine: float = 0.0

# ========== DATABASE (in-memory) ==========
books_db = []
members_db = []
borrow_records_db = []
next_book_id = 1
next_member_id = 1
next_borrow_id = 1

# ========== HELPER FUNCTIONS ==========
def calculate_fine(due_date: date, return_date: date) -> float:
    if return_date <= due_date:
        return 0.0
    days_late = (return_date - due_date).days
    return days_late * 1.0

# ========== ROOT ==========
@app.get("/")
def root():
    return {
        "message": "Welcome to My Library System",
        "version": "1.0.0",
        "endpoints": {
            "books": "/books",
            "members": "/members",
            "borrow": "/borrow/{book_id}/{member_id}",
            "return": "/return/{borrow_id}"
        }
    }

# ========== BOOK ENDPOINTS ==========
@app.get("/books", response_model=List[Book])
def get_all_books():
    return books_db

@app.get("/books/available", response_model=List[Book])
def get_available_books():
    return [book for book in books_db if book.status == BookStatus.AVAILABLE]

@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int):
    for book in books_db:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")

@app.post("/books", response_model=Book)
def add_book(book: Book):
    global next_book_id
    book.id = next_book_id
    next_book_id += 1
    books_db.append(book)
    return book

@app.put("/books/{book_id}", response_model=Book)
def update_book(book_id: int, updated_book: Book):
    for i, book in enumerate(books_db):
        if book.id == book_id:
            updated_book.id = book_id
            books_db[i] = updated_book
            return updated_book
    raise HTTPException(status_code=404, detail="Book not found")

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    global books_db
    book = get_book(book_id)
    if book.status == BookStatus.BORROWED:
        raise HTTPException(status_code=400, detail="Cannot delete borrowed book")
    books_db = [book for book in books_db if book.id != book_id]
    return {"message": "Book deleted successfully"}

# ========== MEMBER ENDPOINTS ==========
@app.get("/members", response_model=List[Member])
def get_all_members():
    return members_db

@app.get("/members/{member_id}", response_model=Member)
def get_member(member_id: int):
    for member in members_db:
        if member.id == member_id:
            return member
    raise HTTPException(status_code=404, detail="Member not found")

@app.post("/members", response_model=Member)
def add_member(member: Member):
    global next_member_id
    member.id = next_member_id
    next_member_id += 1
    members_db.append(member)
    return member

@app.delete("/members/{member_id}")
def delete_member(member_id: int):
    global members_db
    active_borrows = [b for b in borrow_records_db 
                     if b.member_id == member_id and b.return_date is None]
    if active_borrows:
        raise HTTPException(status_code=400, 
                          detail="Cannot delete member with active borrows")
    members_db = [m for m in members_db if m.id != member_id]
    return {"message": "Member deleted successfully"}

# ========== BORROW/RETURN ENDPOINTS ==========
@app.post("/borrow/{book_id}/{member_id}")
def borrow_book(book_id: int, member_id: int):
    global next_borrow_id
    book = get_book(book_id)
    if book.status != BookStatus.AVAILABLE:
        raise HTTPException(status_code=400, detail="Book is not available")
    member = get_member(member_id)
    active_borrows = [b for b in borrow_records_db 
                     if b.member_id == member_id and b.return_date is None]
    if len(active_borrows) >= 5:
        raise HTTPException(status_code=400, 
                          detail="Member has reached maximum borrow limit (5 books)")
    borrow_date = date.today()
    due_date = borrow_date + timedelta(days=14)
    borrow_record = BorrowRecord(
        id=next_borrow_id,
        book_id=book_id,
        member_id=member_id,
        borrow_date=borrow_date,
        due_date=due_date
    )
    book.status = BookStatus.BORROWED
    next_borrow_id += 1
    borrow_records_db.append(borrow_record)
    return {
        "message": "Book borrowed successfully",
        "borrow_id": borrow_record.id,
        "due_date": due_date,
        "book": book.title,
        "member": member.name
    }

@app.post("/return/{borrow_id}")
def return_book(borrow_id: int):
    borrow_record = None
    for br in borrow_records_db:
        if br.id == borrow_id:
            borrow_record = br
            break
    if not borrow_record:
        raise HTTPException(status_code=404, detail="Borrow record not found")
    if borrow_record.return_date:
        raise HTTPException(status_code=400, detail="Book already returned")
    return_date = date.today()
    fine = calculate_fine(borrow_record.due_date, return_date)
    borrow_record.return_date = return_date
    borrow_record.fine = fine
    book = get_book(borrow_record.book_id)
    book.status = BookStatus.AVAILABLE
    response = {"message": "Book returned successfully"}
    if fine > 0:
        response["fine"] = fine
        response["message"] += f" | Late fee: "
    return response

# ========== REPORT ENDPOINTS ==========
@app.get("/reports/borrowed-books")
def get_borrowed_books():
    active_borrows = [b for b in borrow_records_db if b.return_date is None]
    report = []
    for borrow in active_borrows:
        book = get_book(borrow.book_id)
        member = get_member(borrow.member_id)
        report.append({
            "borrow_id": borrow.id,
            "book_title": book.title,
            "member_name": member.name,
            "borrow_date": borrow.borrow_date,
            "due_date": borrow.due_date,
            "days_overdue": max(0, (date.today() - borrow.due_date).days)
        })
    return report

@app.get("/reports/overdue-books")
def get_overdue_books():
    active_borrows = [b for b in borrow_records_db if b.return_date is None]
    today = date.today()
    overdue = []
    for borrow in active_borrows:
        if borrow.due_date < today:
            book = get_book(borrow.book_id)
            member = get_member(borrow.member_id)
            overdue.append({
                "borrow_id": borrow.id,
                "book_title": book.title,
                "member_name": member.name,
                "due_date": borrow.due_date,
                "days_overdue": (today - borrow.due_date).days,
                "estimated_fine": (today - borrow.due_date).days * 1.0
            })
    return overdue

@app.get("/stats")
def get_statistics():
    total_books = len(books_db)
    available_books = len([b for b in books_db if b.status == BookStatus.AVAILABLE])
    borrowed_books = len([b for b in books_db if b.status == BookStatus.BORROWED])
    total_members = len(members_db)
    active_borrows = len([b for b in borrow_records_db if b.return_date is None])
    total_borrows = len(borrow_records_db)
    total_fines = sum([b.fine for b in borrow_records_db])
    return {
        "total_books": total_books,
        "available_books": available_books,
        "borrowed_books": borrowed_books,
        "total_members": total_members,
        "active_borrows": active_borrows,
        "total_borrows_completed": total_borrows - active_borrows,
        "total_fines_collected": total_fines
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "in-memory"}
