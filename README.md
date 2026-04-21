# 📚 Smart Library Management System

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-FF6F00?style=for-the-badge&logo=python&logoColor=white)
![Storage](https://img.shields.io/badge/Storage-JSON-lightgrey?style=for-the-badge&logo=json&logoColor=black)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

> A fully functional **desktop E-Book Lending System** built with **Python and Tkinter** — no internet, no database, no external libraries required.

---

## 📌 About The Project

The **Smart Library Management System** is a standalone desktop application that simulates a digital library. Users can register, log in, browse available e-books, borrow them, and return them — all with automatic due-date tracking and overdue detection.

An **Admin Panel** allows the librarian to add new books, view all registered books, and monitor every borrow/return record in real time.

This project was built as a college desktop software project using only Python's built-in modules.

---

## ✨ Features

### 👤 User Features
- Register a new account with full name and password
- Secure login system (credentials saved in JSON)
- Browse all available e-books with live search (by title, author, or genre)
- **Borrow** any available book (max 3 at a time)
  - Auto-assigns borrow date and due date (borrow + 7 days)
- **Return** a borrowed book
  - Shows `"Returned on time"` or `"Late by X day(s)"` message
- View personal borrow history with overdue indicators

### 🔧 Admin Features
- Dedicated admin login (`admin` / `admin123`)
- Add new e-books (auto-generates Book ID)
- View all books with availability status
- View all borrow records across all users
  - Filter by active borrows only
  - Color-coded: Active (amber), Overdue (red), Returned (grey)

---

## 🖥️ Screenshots

> _Add screenshots of your app here after running it._
> Suggested: Login screen, Book catalog, My Borrows panel, Admin dashboard.

---

## 🛠️ Tech Stack

| Component      | Technology              |
|----------------|-------------------------|
| Language       | Python 3.8+             |
| GUI Framework  | Tkinter (built-in)      |
| Data Storage   | JSON file (`library_data.json`) |
| Date Logic     | `datetime` module       |
| No. of Files   | 1 (single-file app)     |

---

## 🚀 Getting Started

### Prerequisites

- Python **3.8 or above** installed
- No external packages needed — everything is built into Python

Check your Python version:
```bash
python --version
```

### Installation & Run

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/smart-library-management-system.git
cd smart-library-management-system
```

**2. Run the application**
```bash
python library.py
```

> On first run, `library_data.json` is auto-created with 8 sample e-books.

---

## 🔐 Login Credentials

| Role  | Username | Password   |
|-------|----------|------------|
| Admin | `admin`  | `admin123` |
| User  | Register a new account from the login screen |

---

## 📁 Project Structure
smart-library-management-system/
│
├── library.py # Main application (single file)
├── library_data.json # Auto-generated data file (created on first run)
└── README.md # Project documentation


---

## 📖 How It Works

1.  Launch library.py
    │
    ▼

2.  Login / Register
    │
    ┌────┴────┐
    │ │
    ▼ ▼
    Admin User
    Panel Dashboard
    │ │
    │ ┌────┴────────┐
    │ │ │
    │ Browse My Borrows
    │ Books (Return books)
    │ │
    │ Borrow Book
    │ (Due = Today + 7 days)
    │
    Add Books
    View All Records
    Monitor Overdue


---

## 📋 Borrow Rules

- A user can borrow a maximum of **3 books** at a time
- Borrow period: **7 days**
- On return, overdue days are calculated as:
  overdue_days = current_date - due_date

- If `overdue_days > 0` → warning message is shown
- If `overdue_days == 0` → success message is shown

---

## 🔮 Future Improvements

- [ ] Fine calculator (e.g., ₹2 per overdue day)
- [ ] Replace JSON with SQLite using Python's built-in `sqlite3`
- [ ] Book cover images using `Pillow`
- [ ] Email reminders using `smtplib` before due date
- [ ] Export borrow records to CSV
- [ ] Password hashing using `hashlib`
- [ ] Dark mode toggle

---

## 🤝 Contributing

Contributions are welcome! Feel free to fork the repo and submit a pull request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/YourFeature`)
3. Commit your changes (`git commit -m 'Add YourFeature'`)
4. Push to the branch (`git push origin feature/YourFeature`)
5. Open a Pull Request

---

## 👨‍💻 Author

**Rajat Singh**

---

## 🙏 Acknowledgements

- [Python Docs — Tkinter](https://docs.python.org/3/library/tkinter.html)
- [shields.io](https://shields.io) — for README badges
- [Best-README-Template](https://github.com/othneildrew/Best-README-Template) — for README structure inspiration