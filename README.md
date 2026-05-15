# 📚 MyLibraryApp - Library Management System

![Python Version](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-blue?logo=fastapi)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-blue)
![License](https://img.shields.io/github/license/Anushkaarya287/MyLibraryApp)
![Status](https://img.shields.io/badge/status-production-green)

## 📌 Overview

**MyLibraryApp** is a production-ready REST API for library management built with **FastAPI** and **Python**. It provides a complete solution for managing books, members, and borrowing transactions with automated fine calculation and real-time availability tracking.

🔗 **Live API Documentation**: [Swagger UI](https://github.com/Anushkaarya287/MyLibraryApp) (Run locally to access)

---

## ✨ Features

### 📚 Book Management
- Add, update, and delete books
- Search by title, author, or ISBN
- Track availability status (Available/Borrowed/Lost)
- Auto-generate unique book IDs

### 👥 Member Management  
- Register new library members
- View member details and borrowing history
- Enforce borrowing limits (max 5 books per member)
- Auto-generate member IDs

### 📖 Loan Management
- Borrow books with 14-day due date
- Return books with automatic fine calculation ($1/day late)
- Real-time book availability updates
- Track borrowing history

### 📊 Reports & Analytics
- List all currently borrowed books
- View overdue books with estimated fines
- Library statistics dashboard
- Available books inventory

### 🚀 API Features
- Auto-generated Swagger UI documentation
- Interactive API testing interface
- RESTful endpoint design
- Proper HTTP status codes

---

## 🛠️ Tech Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| **FastAPI** | 0.104.1 | Web framework |
| **Python** | 3.12 | Programming language |
| **Pydantic** | 2.5.0 | Data validation |
| **Uvicorn** | 0.24.0 | ASGI server |
| **SQLite** | - | Database (in-memory) |
| **Git** | - | Version control |

---

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root endpoint with API info |
| `GET` | `/health` | Health check |
| `GET` | `/stats` | Library statistics |
| **Books** |||
| `GET` | `/books` | List all books |
| `GET` | `/books/available` | List available books |
| `GET` | `/books/{id}` | Get specific book |
| `POST` | `/books` | Add new book |
| `PUT` | `/books/{id}` | Update book |
| `DELETE` | `/books/{id}` | Delete book |
| **Members** |||
| `GET` | `/members` | List all members |
| `GET` | `/members/{id}` | Get specific member |
| `POST` | `/members` | Register new member |
| `DELETE` | `/members/{id}` | Delete member |
| **Loans** |||
| `POST` | `/borrow/{book_id}/{member_id}` | Borrow a book |
| `POST` | `/return/{borrow_id}` | Return a book |
| **Reports** |||
| `GET` | `/reports/borrowed-books` | Active loans report |
| `GET` | `/reports/overdue-books` | Overdue books report |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Anushkaarya287/MyLibraryApp.git
cd MyLibraryApp

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
uvicorn app.main:app --reload --port 8000
