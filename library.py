# ============================================================
#   Smart Library Management System (E-Book Lending)
#   Built with Python + Tkinter | Single-file desktop app
#   Data stored in library_data.json
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime, timedelta

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
DATA_FILE     = "library_data.json"   # JSON file for persistent storage
BORROW_DAYS   = 7                     # How many days a user can keep a book
ADMIN_USER    = "admin"               # Hardcoded admin credentials
ADMIN_PASS    = "admin123"

# ─────────────────────────────────────────────
#  COLOR PALETTE  (clean, modern look)
# ─────────────────────────────────────────────
BG_MAIN       = "#F0F4F8"   # Light blue-grey background
BG_CARD       = "#FFFFFF"   # White card surfaces
BG_SIDEBAR    = "#1E3A5F"   # Dark navy sidebar
FG_SIDEBAR    = "#FFFFFF"   # White text on sidebar
ACCENT        = "#2563EB"   # Blue accent (buttons, highlights)
ACCENT_HOVER  = "#1D4ED8"
SUCCESS       = "#16A34A"   # Green for available / success
WARNING       = "#D97706"   # Amber for borrowed
ERROR         = "#DC2626"   # Red for overdue / danger
TEXT_MAIN     = "#1E293B"   # Near-black body text
TEXT_MUTED    = "#64748B"   # Grey secondary text
FONT_BODY     = ("Segoe UI", 10)
FONT_HEAD     = ("Segoe UI", 12, "bold")
FONT_TITLE    = ("Segoe UI", 16, "bold")
FONT_SMALL    = ("Segoe UI", 9)

# ══════════════════════════════════════════════════════════════
#  DATA LAYER  — load / save / seed default books
# ══════════════════════════════════════════════════════════════

def load_data():
    """Load data from JSON file, or create fresh data if file doesn't exist."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    # ── First-run: seed with sample books ──
    return {
        "users": {},           # { username: { password, name } }
        "books": {             # { book_id: { title, author, genre, available } }
            "B001": {"title": "The Pragmatic Programmer", "author": "Hunt & Thomas",    "genre": "Technology",  "available": True},
            "B002": {"title": "Clean Code",               "author": "Robert C. Martin", "genre": "Technology",  "available": True},
            "B003": {"title": "Atomic Habits",            "author": "James Clear",      "genre": "Self-Help",   "available": True},
            "B004": {"title": "Sapiens",                  "author": "Yuval Noah Harari","genre": "History",     "available": True},
            "B005": {"title": "Deep Work",                "author": "Cal Newport",      "genre": "Self-Help",   "available": True},
            "B006": {"title": "The Alchemist",            "author": "Paulo Coelho",     "genre": "Fiction",     "available": True},
            "B007": {"title": "1984",                     "author": "George Orwell",    "genre": "Fiction",     "available": True},
            "B008": {"title": "Introduction to Algorithms","author":"CLRS",             "genre": "Technology",  "available": True},
        },
        "borrowed": []         # list of borrow records (dicts)
    }

def save_data(data):
    """Write the current data dictionary to the JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ══════════════════════════════════════════════════════════════
#  HELPER UTILITIES
# ══════════════════════════════════════════════════════════════

def today_str():
    """Return today's date as YYYY-MM-DD string."""
    return datetime.today().strftime("%Y-%m-%d")

def days_overdue(due_date_str):
    """Return how many days past the due date we are (0 if on time)."""
    due  = datetime.strptime(due_date_str, "%Y-%m-%d")
    diff = (datetime.today() - due).days
    return max(0, diff)

def next_book_id(books: dict) -> str:
    """Generate the next book ID like B009, B010, etc."""
    if not books:
        return "B001"
    nums = [int(k[1:]) for k in books.keys() if k.startswith("B")]
    return f"B{(max(nums) + 1):03d}"

def make_btn(parent, text, command, bg=ACCENT, fg="white", width=18):
    """Factory function — creates a consistently styled button."""
    btn = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, font=FONT_BODY,
        relief="flat", cursor="hand2",
        padx=10, pady=6, width=width,
        activebackground=ACCENT_HOVER, activeforeground="white"
    )
    return btn

def make_entry(parent, show=None, width=28):
    """Factory function — creates a consistently styled entry field."""
    e = tk.Entry(parent, font=FONT_BODY, width=width,
                 bg=BG_CARD, relief="solid", bd=1,
                 insertbackground=ACCENT)
    if show:
        e.config(show=show)
    return e

# ══════════════════════════════════════════════════════════════
#  MAIN APPLICATION CLASS
# ══════════════════════════════════════════════════════════════

class LibraryApp(tk.Tk):
    """
    Root application window.
    Manages which 'screen' (frame) is currently visible.
    Screens:  LoginScreen → DashboardScreen  (or AdminDashboard)
    """

    def __init__(self):
        super().__init__()
        self.title("📚 Smart Library Management System")
        self.geometry("1000x650")
        self.resizable(True, True)
        self.configure(bg=BG_MAIN)

        # ── Load persistent data ──
        self.data          = load_data()
        self.current_user  = None   # username of logged-in user (or "admin")
        self.is_admin      = False

        # ── Container that holds all screens ──
        container = tk.Frame(self, bg=BG_MAIN)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # ── Instantiate all screens ──
        self.frames = {}
        for Screen in (LoginScreen, RegisterScreen,
                       DashboardScreen, AdminDashboard):
            frame = Screen(container, self)
            self.frames[Screen] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(LoginScreen)

    # ── Screen switcher ──────────────────────────────────────
    def show_frame(self, screen_class):
        """Bring a screen to the front and call its refresh() if it has one."""
        frame = self.frames[screen_class]
        frame.tkraise()
        if hasattr(frame, "refresh"):
            frame.refresh()

    # ── Auth helpers ─────────────────────────────────────────
    def login(self, username, password):
        """Validate credentials and navigate to the correct dashboard."""
        # Admin shortcut
        if username == ADMIN_USER and password == ADMIN_PASS:
            self.current_user = ADMIN_USER
            self.is_admin     = True
            self.show_frame(AdminDashboard)
            return True

        # Regular user
        users = self.data["users"]
        if username in users and users[username]["password"] == password:
            self.current_user = username
            self.is_admin     = False
            self.show_frame(DashboardScreen)
            return True

        return False   # Bad credentials

    def logout(self):
        """Clear session and go back to login."""
        self.current_user = None
        self.is_admin     = False
        self.show_frame(LoginScreen)

    # ── Book actions ─────────────────────────────────────────
    def borrow_book(self, book_id):
        """
        Record a borrow:
          • Mark book unavailable
          • Add record to borrowed list
          • Save data
        Returns (True, message) or (False, error).
        """
        book = self.data["books"].get(book_id)
        if not book:
            return False, "Book not found."
        if not book["available"]:
            return False, "This book is currently not available."

        # Check user hasn't already borrowed 3 books
        user_active = [r for r in self.data["borrowed"]
                       if r["username"] == self.current_user
                       and r["returned"] is False]
        if len(user_active) >= 3:
            return False, "You can borrow at most 3 books at a time."

        borrow_date = today_str()
        due_date    = (datetime.today() + timedelta(days=BORROW_DAYS)).strftime("%Y-%m-%d")

        record = {
            "username":    self.current_user,
            "book_id":     book_id,
            "title":       book["title"],
            "borrow_date": borrow_date,
            "due_date":    due_date,
            "returned":    False
        }
        book["available"] = False
        self.data["borrowed"].append(record)
        save_data(self.data)
        return True, (f"✅ '{book['title']}' borrowed!\n"
                      f"Due by: {due_date}")

    def return_book(self, book_id):
        """
        Process a return:
          • Find the active borrow record
          • Mark book available again
          • Calculate overdue days
          • Save data
        Returns (True, message) or (False, error).
        """
        # Find the active borrow record for this user & book
        record = next(
            (r for r in self.data["borrowed"]
             if r["username"] == self.current_user
             and r["book_id"] == book_id
             and r["returned"] is False),
            None
        )
        if not record:
            return False, "No active borrow record found."

        overdue = days_overdue(record["due_date"])
        record["returned"]     = True
        record["return_date"]  = today_str()
        self.data["books"][book_id]["available"] = True
        save_data(self.data)

        if overdue == 0:
            msg = f"✅ '{record['title']}'\nReturned on time. Thank you!"
        else:
            msg = (f"⚠️ '{record['title']}'\n"
                   f"Returned late by {overdue} day(s).\n"
                   f"Please return books on time next time.")
        return True, msg

# ══════════════════════════════════════════════════════════════
#  SCREEN 1 — LOGIN
# ══════════════════════════════════════════════════════════════

class LoginScreen(tk.Frame):

    def __init__(self, parent, app: LibraryApp):
        super().__init__(parent, bg=BG_MAIN)
        self.app = app
        self._build_ui()

    def _build_ui(self):
        # ── Outer centering ──
        wrapper = tk.Frame(self, bg=BG_MAIN)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        # ── Card ──
        card = tk.Frame(wrapper, bg=BG_CARD, padx=40, pady=40,
                        relief="flat", bd=0)
        card.configure(highlightthickness=1,
                       highlightbackground="#CBD5E1")
        card.pack()

        # Logo / title
        tk.Label(card, text="📚", font=("Segoe UI", 36),
                 bg=BG_CARD).pack()
        tk.Label(card, text="Smart Library",
                 font=("Segoe UI", 20, "bold"),
                 fg=TEXT_MAIN, bg=BG_CARD).pack()
        tk.Label(card, text="Management System",
                 font=FONT_BODY, fg=TEXT_MUTED, bg=BG_CARD).pack(pady=(0,20))

        # Username
        tk.Label(card, text="Username", font=FONT_BODY,
                 fg=TEXT_MAIN, bg=BG_CARD, anchor="w").pack(fill="x")
        self.entry_user = make_entry(card)
        self.entry_user.pack(pady=(2, 10))

        # Password
        tk.Label(card, text="Password", font=FONT_BODY,
                 fg=TEXT_MAIN, bg=BG_CARD, anchor="w").pack(fill="x")
        self.entry_pass = make_entry(card, show="•")
        self.entry_pass.pack(pady=(2, 20))

        # Buttons
        make_btn(card, "Login", self._do_login).pack(fill="x", pady=(0, 8))
        make_btn(card, "Register New Account",
                 lambda: self.app.show_frame(RegisterScreen),
                 bg="#6B7280").pack(fill="x")

        # Admin hint
        tk.Label(card, text="Admin: admin / admin123",
                 font=FONT_SMALL, fg=TEXT_MUTED, bg=BG_CARD).pack(pady=(16,0))

        # Bind Enter key
        self.entry_pass.bind("<Return>", lambda e: self._do_login())

    def _do_login(self):
        u = self.entry_user.get().strip()
        p = self.entry_pass.get().strip()
        if not u or not p:
            messagebox.showwarning("Missing Info", "Please enter username and password.")
            return
        if not self.app.login(u, p):
            messagebox.showerror("Login Failed", "Invalid username or password.")
        # Clear fields
        self.entry_user.delete(0, tk.END)
        self.entry_pass.delete(0, tk.END)

# ══════════════════════════════════════════════════════════════
#  SCREEN 2 — REGISTER
# ══════════════════════════════════════════════════════════════

class RegisterScreen(tk.Frame):

    def __init__(self, parent, app: LibraryApp):
        super().__init__(parent, bg=BG_MAIN)
        self.app = app
        self._build_ui()

    def _build_ui(self):
        wrapper = tk.Frame(self, bg=BG_MAIN)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(wrapper, bg=BG_CARD, padx=40, pady=40)
        card.configure(highlightthickness=1,
                       highlightbackground="#CBD5E1")
        card.pack()

        tk.Label(card, text="Create Account",
                 font=FONT_TITLE, fg=TEXT_MAIN, bg=BG_CARD).pack(pady=(0,20))

        fields = [
            ("Full Name",        "entry_name", False),
            ("Username",         "entry_user", False),
            ("Password",         "entry_pass", True),
            ("Confirm Password", "entry_conf", True),
        ]
        for label, attr, secret in fields:
            tk.Label(card, text=label, font=FONT_BODY,
                     fg=TEXT_MAIN, bg=BG_CARD, anchor="w").pack(fill="x")
            e = make_entry(card, show="•" if secret else None)
            e.pack(pady=(2,10))
            setattr(self, attr, e)

        make_btn(card, "Register",  self._do_register).pack(fill="x", pady=(10,8))
        make_btn(card, "← Back to Login",
                 lambda: self.app.show_frame(LoginScreen),
                 bg="#6B7280").pack(fill="x")

    def _do_register(self):
        name = self.entry_name.get().strip()
        user = self.entry_user.get().strip()
        pw1  = self.entry_pass.get().strip()
        pw2  = self.entry_conf.get().strip()

        if not all([name, user, pw1, pw2]):
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return
        if pw1 != pw2:
            messagebox.showerror("Error", "Passwords do not match.")
            return
        if user in self.app.data["users"] or user == ADMIN_USER:
            messagebox.showerror("Error", "Username already taken.")
            return
        if len(pw1) < 4:
            messagebox.showwarning("Weak Password",
                                   "Password must be at least 4 characters.")
            return

        # Save the new user
        self.app.data["users"][user] = {"password": pw1, "name": name}
        save_data(self.app.data)
        messagebox.showinfo("Success", f"Account created for {name}!\nYou can now log in.")
        self.app.show_frame(LoginScreen)

# ══════════════════════════════════════════════════════════════
#  SCREEN 3 — USER DASHBOARD
# ══════════════════════════════════════════════════════════════

class DashboardScreen(tk.Frame):
    """
    Main screen for regular users.
    Left sidebar → navigation tabs
    Right area   → swappable content panels (All Books / My Borrows)
    """

    def __init__(self, parent, app: LibraryApp):
        super().__init__(parent, bg=BG_MAIN)
        self.app          = app
        self.active_panel = None
        self._build_ui()

    def _build_ui(self):
        # ── Sidebar (left) ────────────────────────────────
        self.sidebar = tk.Frame(self, bg=BG_SIDEBAR, width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="📚\nLibrary",
                 font=("Segoe UI", 13, "bold"),
                 fg=FG_SIDEBAR, bg=BG_SIDEBAR,
                 pady=20).pack()

        ttk.Separator(self.sidebar, orient="horizontal").pack(
            fill="x", padx=10, pady=5)

        # Sidebar nav buttons
        self.btn_books  = self._nav_btn("📖  All Books",  self.show_books)
        self.btn_mine   = self._nav_btn("🗃️  My Borrows", self.show_my_borrows)

        # Spacer + logout at bottom
        tk.Frame(self.sidebar, bg=BG_SIDEBAR).pack(fill="y", expand=True)
        self._nav_btn("🚪  Logout", self.app.logout, danger=True)

        # User info at very bottom
        self.lbl_user = tk.Label(self.sidebar, text="",
                                 font=FONT_SMALL, fg="#94A3B8",
                                 bg=BG_SIDEBAR, wraplength=170)
        self.lbl_user.pack(pady=10)

        # ── Content area (right) ──────────────────────────
        self.content = tk.Frame(self, bg=BG_MAIN)
        self.content.pack(side="left", fill="both", expand=True)

        # Build both panels inside content
        self.panel_books  = AllBooksPanel(self.content, self.app)
        self.panel_mine   = MyBorrowsPanel(self.content, self.app)

        # Show All Books by default
        self.show_books()

    def _nav_btn(self, text, cmd, danger=False):
        """Create a sidebar navigation button."""
        bg  = "#C0392B" if danger else BG_SIDEBAR
        hov = "#E74C3C" if danger else "#2E4E6E"
        btn = tk.Button(
            self.sidebar, text=text, command=cmd,
            font=FONT_BODY, fg=FG_SIDEBAR, bg=bg,
            relief="flat", cursor="hand2",
            anchor="w", padx=20, pady=10,
            activebackground=hov, activeforeground="white",
            width=22
        )
        btn.pack(fill="x", padx=5, pady=2)
        return btn

    def show_books(self):
        self.panel_mine.pack_forget()
        self.panel_books.pack(fill="both", expand=True)
        self.panel_books.refresh()

    def show_my_borrows(self):
        self.panel_books.pack_forget()
        self.panel_mine.pack(fill="both", expand=True)
        self.panel_mine.refresh()

    def refresh(self):
        """Called every time this screen is shown."""
        name = ""
        if self.app.current_user and self.app.current_user in self.app.data["users"]:
            name = self.app.data["users"][self.app.current_user]["name"]
        self.lbl_user.config(text=f"👤 {name}\n({self.app.current_user})")
        self.show_books()

# ── Sub-panel: All Available Books ──────────────────────────

class AllBooksPanel(tk.Frame):

    def __init__(self, parent, app: LibraryApp):
        super().__init__(parent, bg=BG_MAIN)
        self.app = app
        self._build()

    def _build(self):
        # Header bar
        hdr = tk.Frame(self, bg=BG_CARD, pady=12, padx=20)
        hdr.pack(fill="x")
        tk.Label(hdr, text="📚 All E-Books",
                 font=FONT_TITLE, fg=TEXT_MAIN, bg=BG_CARD).pack(side="left")

        # Search bar
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._populate())
        search_entry = tk.Entry(hdr, textvariable=self.search_var,
                                font=FONT_BODY, width=22,
                                bg=BG_MAIN, relief="solid", bd=1)
        search_entry.pack(side="right", padx=5)
        tk.Label(hdr, text="🔍 Search:",
                 font=FONT_BODY, fg=TEXT_MUTED, bg=BG_CARD).pack(side="right")

        # Treeview table
        cols = ("ID", "Title", "Author", "Genre", "Status")
        self.tree = ttk.Treeview(self, columns=cols,
                                 show="headings", selectmode="browse")
        col_widths = [60, 260, 180, 110, 90]
        for col, w in zip(cols, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="w")

        # Row tags for colour-coding
        self.tree.tag_configure("available", foreground=SUCCESS)
        self.tree.tag_configure("borrowed",  foreground=WARNING)

        # Scrollbar
        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10, side="left")
        vsb.pack(side="right", fill="y", pady=10)

        # Bottom action bar
        action_bar = tk.Frame(self, bg=BG_MAIN, pady=10)
        action_bar.pack(fill="x")
        make_btn(action_bar, "📥 Borrow Selected", self._borrow,
                 bg=SUCCESS).pack(side="left", padx=15)
        tk.Label(action_bar,
                 text="Select a book above then click Borrow",
                 font=FONT_SMALL, fg=TEXT_MUTED, bg=BG_MAIN).pack(side="left")

    def refresh(self):
        self._populate()

    def _populate(self):
        """Fill the treeview with books, filtered by search query."""
        query = self.search_var.get().lower()
        for row in self.tree.get_children():
            self.tree.delete(row)
        for bid, b in self.app.data["books"].items():
            if query and query not in b["title"].lower() \
                     and query not in b["author"].lower() \
                     and query not in b["genre"].lower():
                continue
            status = "✅ Available" if b["available"] else "❌ Borrowed"
            tag    = "available"   if b["available"] else "borrowed"
            self.tree.insert("", "end",
                             values=(bid, b["title"], b["author"],
                                     b["genre"], status),
                             tags=(tag,))

    def _borrow(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select a Book", "Please click on a book row first.")
            return
        book_id = self.tree.item(sel[0])["values"][0]
        ok, msg = self.app.borrow_book(book_id)
        if ok:
            messagebox.showinfo("Borrowed!", msg)
        else:
            messagebox.showerror("Error", msg)
        self._populate()

# ── Sub-panel: My Borrowed Books ────────────────────────────

class MyBorrowsPanel(tk.Frame):

    def __init__(self, parent, app: LibraryApp):
        super().__init__(parent, bg=BG_MAIN)
        self.app = app
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_CARD, pady=12, padx=20)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🗃️ My Borrowed Books",
                 font=FONT_TITLE, fg=TEXT_MAIN, bg=BG_CARD).pack(side="left")
        make_btn(hdr, "🔄 Refresh", self.refresh,
                 bg="#6B7280", width=10).pack(side="right")

        cols = ("Book ID", "Title", "Borrowed On", "Due Date", "Status")
        self.tree = ttk.Treeview(self, columns=cols,
                                 show="headings", selectmode="browse")
        widths = [80, 280, 110, 110, 130]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="w")

        self.tree.tag_configure("ok",      foreground=SUCCESS)
        self.tree.tag_configure("overdue", foreground=ERROR)

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(fill="both", expand=True,
                       padx=10, pady=10, side="left")
        vsb.pack(side="right", fill="y", pady=10)

        action_bar = tk.Frame(self, bg=BG_MAIN, pady=10)
        action_bar.pack(fill="x")
        make_btn(action_bar, "📤 Return Selected", self._return,
                 bg=WARNING).pack(side="left", padx=15)

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in self.app.data["borrowed"]:
            if r["username"] != self.app.current_user:
                continue
            if r["returned"]:
                continue
            overdue = days_overdue(r["due_date"])
            if overdue > 0:
                status = f"⚠️ Overdue {overdue}d"
                tag    = "overdue"
            else:
                status = "✅ On Time"
                tag    = "ok"
            self.tree.insert("", "end",
                             values=(r["book_id"], r["title"],
                                     r["borrow_date"], r["due_date"],
                                     status),
                             tags=(tag,))

    def _return(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select a Book",
                                "Please click on a row first.")
            return
        book_id = self.tree.item(sel[0])["values"][0]
        ok, msg = self.app.return_book(book_id)
        if ok:
            messagebox.showinfo("Returned", msg)
        else:
            messagebox.showerror("Error", msg)
        self.refresh()

# ══════════════════════════════════════════════════════════════
#  SCREEN 4 — ADMIN DASHBOARD
# ══════════════════════════════════════════════════════════════

class AdminDashboard(tk.Frame):
    """
    Admin-only screen.
    Tabs: All Books | Add New Book | All Borrowed Records
    """

    def __init__(self, parent, app: LibraryApp):
        super().__init__(parent, bg=BG_MAIN)
        self.app = app
        self._build_ui()

    def _build_ui(self):
        # ── Top header bar ────────────────────────────────
        topbar = tk.Frame(self, bg=BG_SIDEBAR, pady=12, padx=20)
        topbar.pack(fill="x")
        tk.Label(topbar, text="🔧 Admin Dashboard — Smart Library",
                 font=FONT_TITLE, fg=FG_SIDEBAR, bg=BG_SIDEBAR).pack(side="left")
        make_btn(topbar, "🚪 Logout", self.app.logout,
                 bg=ERROR, width=10).pack(side="right")

        # ── Notebook (tabs) ───────────────────────────────
        style = ttk.Style()
        style.configure("TNotebook",       background=BG_MAIN)
        style.configure("TNotebook.Tab",   padding=[12, 6], font=FONT_BODY)
        style.map("TNotebook.Tab",
                  background=[("selected", BG_CARD)],
                  foreground=[("selected", ACCENT)])

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=15, pady=15)

        self.tab_books    = tk.Frame(nb, bg=BG_MAIN)
        self.tab_add      = tk.Frame(nb, bg=BG_MAIN)
        self.tab_borrowed = tk.Frame(nb, bg=BG_MAIN)

        nb.add(self.tab_books,    text="📚  All Books")
        nb.add(self.tab_add,      text="➕  Add New Book")
        nb.add(self.tab_borrowed, text="📋  Borrowed Records")

        nb.bind("<<NotebookTabChanged>>", self._on_tab_change)

        self._build_tab_books()
        self._build_tab_add()
        self._build_tab_borrowed()

    # ── Tab 1: All Books ─────────────────────────────────────
    def _build_tab_books(self):
        f = self.tab_books

        hdr = tk.Frame(f, bg=BG_CARD, pady=10, padx=15)
        hdr.pack(fill="x")
        tk.Label(hdr, text="All Registered E-Books",
                 font=FONT_HEAD, fg=TEXT_MAIN, bg=BG_CARD).pack(side="left")
        make_btn(hdr, "🔄 Refresh", self._populate_books,
                 bg="#6B7280", width=10).pack(side="right")

        cols = ("ID", "Title", "Author", "Genre", "Status")
        self.tree_books = ttk.Treeview(f, columns=cols,
                                       show="headings", selectmode="browse")
        widths = [70, 270, 180, 110, 100]
        for col, w in zip(cols, widths):
            self.tree_books.heading(col, text=col)
            self.tree_books.column(col, width=w, anchor="w")

        self.tree_books.tag_configure("av", foreground=SUCCESS)
        self.tree_books.tag_configure("na", foreground=WARNING)

        vsb = ttk.Scrollbar(f, orient="vertical",
                            command=self.tree_books.yview)
        self.tree_books.configure(yscrollcommand=vsb.set)
        self.tree_books.pack(fill="both", expand=True,
                             padx=10, pady=10, side="left")
        vsb.pack(side="right", fill="y", pady=10)
        self._populate_books()

    def _populate_books(self):
        for row in self.tree_books.get_children():
            self.tree_books.delete(row)
        for bid, b in self.app.data["books"].items():
            status = "✅ Available" if b["available"] else "❌ Borrowed"
            tag    = "av" if b["available"] else "na"
            self.tree_books.insert("", "end",
                                   values=(bid, b["title"], b["author"],
                                           b["genre"], status),
                                   tags=(tag,))

    # ── Tab 2: Add New Book ──────────────────────────────────
    def _build_tab_add(self):
        f = self.tab_add
        card = tk.Frame(f, bg=BG_CARD, padx=40, pady=30)
        card.configure(highlightthickness=1,
                       highlightbackground="#CBD5E1")
        card.pack(padx=40, pady=30, anchor="nw")

        tk.Label(card, text="Add a New E-Book",
                 font=FONT_TITLE, fg=TEXT_MAIN, bg=BG_CARD).pack(anchor="w", pady=(0,15))

        fields = [("Book Title", "add_title"),
                  ("Author",     "add_author"),
                  ("Genre",      "add_genre")]
        for label, attr in fields:
            tk.Label(card, text=label, font=FONT_BODY,
                     fg=TEXT_MAIN, bg=BG_CARD, anchor="w").pack(fill="x")
            e = make_entry(card, width=34)
            e.pack(pady=(2, 12))
            setattr(self, attr, e)

        make_btn(card, "➕ Add Book", self._add_book, bg=SUCCESS).pack(
            anchor="w", pady=(5, 0))

    def _add_book(self):
        title  = self.add_title.get().strip()
        author = self.add_author.get().strip()
        genre  = self.add_genre.get().strip()

        if not all([title, author, genre]):
            messagebox.showwarning("Missing Info",
                                   "Please fill in all three fields.")
            return

        new_id = next_book_id(self.app.data["books"])
        self.app.data["books"][new_id] = {
            "title":     title,
            "author":    author,
            "genre":     genre,
            "available": True
        }
        save_data(self.app.data)
        messagebox.showinfo("Book Added",
                            f"'{title}' added successfully!\nID: {new_id}")
        # Clear fields
        for attr in ("add_title", "add_author", "add_genre"):
            getattr(self, attr).delete(0, tk.END)
        self._populate_books()

    # ── Tab 3: All Borrowed Records ──────────────────────────
    def _build_tab_borrowed(self):
        f = self.tab_borrowed

        hdr = tk.Frame(f, bg=BG_CARD, pady=10, padx=15)
        hdr.pack(fill="x")
        tk.Label(hdr, text="All Borrow Records",
                 font=FONT_HEAD, fg=TEXT_MAIN, bg=BG_CARD).pack(side="left")

        # Filter toggle
        self.show_active_only = tk.BooleanVar(value=False)
        tk.Checkbutton(hdr, text="Active only",
                       variable=self.show_active_only,
                       command=self._populate_borrowed,
                       bg=BG_CARD, font=FONT_SMALL).pack(side="right")

        cols = ("User", "Book ID", "Title", "Borrowed", "Due", "Status")
        self.tree_borrow = ttk.Treeview(f, columns=cols,
                                        show="headings", selectmode="browse")
        widths = [100, 70, 230, 100, 100, 120]
        for col, w in zip(cols, widths):
            self.tree_borrow.heading(col, text=col)
            self.tree_borrow.column(col, width=w, anchor="w")

        self.tree_borrow.tag_configure("active",   foreground=WARNING)
        self.tree_borrow.tag_configure("returned", foreground=TEXT_MUTED)
        self.tree_borrow.tag_configure("overdue",  foreground=ERROR)

        vsb = ttk.Scrollbar(f, orient="vertical",
                            command=self.tree_borrow.yview)
        self.tree_borrow.configure(yscrollcommand=vsb.set)
        self.tree_borrow.pack(fill="both", expand=True,
                              padx=10, pady=10, side="left")
        vsb.pack(side="right", fill="y", pady=10)

    def _populate_borrowed(self):
        for row in self.tree_borrow.get_children():
            self.tree_borrow.delete(row)
        active_only = self.show_active_only.get()
        for r in self.app.data["borrowed"]:
            if active_only and r["returned"]:
                continue
            if r["returned"]:
                status = "✔ Returned"
                tag    = "returned"
            else:
                overdue = days_overdue(r["due_date"])
                if overdue > 0:
                    status = f"⚠️ Overdue {overdue}d"
                    tag    = "overdue"
                else:
                    status = "📖 Active"
                    tag    = "active"
            self.tree_borrow.insert("", "end",
                                    values=(r["username"], r["book_id"],
                                            r["title"], r["borrow_date"],
                                            r["due_date"], status),
                                    tags=(tag,))

    # ── Refresh all tabs when screen is shown ────────────────
    def refresh(self):
        self._populate_books()
        self._populate_borrowed()

    def _on_tab_change(self, event):
        """Refresh borrowed table whenever that tab is clicked."""
        nb = event.widget
        if nb.index("current") == 2:
            self._populate_borrowed()

# ══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = LibraryApp()
    app.mainloop()