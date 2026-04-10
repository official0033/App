# app.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import connect_db, init_db
from datetime import datetime, timedelta

# Ensure DB/tables exist before app runs
init_db()

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("1050x650")
        self.dark_mode = False

        # ttk style
        self.style = ttk.Style()
        try:
            self.style.theme_use('default')
        except Exception:
            pass

        # create UI
        self.create_tabs()
        # load initial data
        self.load_books()
        self.load_members()
        self.load_issued()
        self.update_dashboard()
        self.apply_theme()  # apply theme to created widgets

    # ----------------- Theme / style -----------------
    def apply_theme(self):
        if self.dark_mode:
            bg = "#141414"
            fg = "#eaeaea"
            entry_bg = "#202020"
            tree_bg = "#1e1e1e"
            sel_bg = "#355070"
        else:
            bg = "#f5f5f5"
            fg = "#222222"
            entry_bg = "#ffffff"
            tree_bg = "#ffffff"
            sel_bg = "#347083"

        # root background
        try:
            self.root.configure(bg=bg)
        except Exception:
            pass

        # Notebook style
        try:
            self.style.configure("TNotebook", background=bg)
            self.style.configure("TNotebook.Tab", padding=[8,4])
            self.style.configure("Treeview", background=tree_bg, fieldbackground=tree_bg, foreground=fg, rowheight=22)
            self.style.map("Treeview", background=[('selected', sel_bg)])
        except Exception:
            pass

        # update some widgets if they exist
        label_attrs = ['lbl_total_books','lbl_total_members','lbl_issued_books','lbl_total_fines']
        for name in label_attrs:
            w = getattr(self, name, None)
            if isinstance(w, tk.Label):
                try:
                    w.config(bg=bg, fg=fg)
                except Exception:
                    pass

        # entries to color
        entry_names = [
            'book_title','book_author','book_isbn','book_copies',
            'member_name','member_email','member_phone',
            'issue_book_id','issue_member_id',
            'return_issue_id','fine_input','search_book','search_member'
        ]
        for name in entry_names:
            w = getattr(self, name, None)
            if isinstance(w, tk.Entry):
                try:
                    w.config(bg=entry_bg, fg=fg, insertbackground=fg)
                except Exception:
                    pass

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    # ----------------- Tabs -----------------
    def create_tabs(self):
        self.tabControl = ttk.Notebook(self.root)

        self.tab_dashboard = tk.Frame(self.tabControl)
        self.tab_books = tk.Frame(self.tabControl)
        self.tab_members = tk.Frame(self.tabControl)
        self.tab_issued = tk.Frame(self.tabControl)
        self.tab_return = tk.Frame(self.tabControl)

        self.tabControl.add(self.tab_dashboard, text="Dashboard")
        self.tabControl.add(self.tab_books, text="Books")
        self.tabControl.add(self.tab_members, text="Members")
        self.tabControl.add(self.tab_issued, text="Issue Book")
        self.tabControl.add(self.tab_return, text="Return Book")
        self.tabControl.pack(expand=1, fill="both")

        # individual tab setups
        self.setup_dashboard()
        self.setup_books_tab()
        self.setup_members_tab()
        self.setup_issue_tab()
        self.setup_return_tab()

    # ----------------- Dashboard -----------------
    def setup_dashboard(self):
        top_frame = tk.Frame(self.tab_dashboard)
        top_frame.pack(fill="x", pady=8)
        tk.Button(top_frame, text="Toggle Dark Mode", command=self.toggle_theme).pack(side="right", padx=8)
        tk.Button(top_frame, text="Refresh", command=self.update_dashboard).pack(side="right")

        stats_frame = tk.Frame(self.tab_dashboard)
        stats_frame.pack(pady=20)
        self.lbl_total_books = tk.Label(stats_frame, text="📚 Total Books: 0", font=("Arial", 18))
        self.lbl_total_members = tk.Label(stats_frame, text="👥 Total Members: 0", font=("Arial", 18))
        self.lbl_issued_books = tk.Label(stats_frame, text="📖 Books Issued: 0", font=("Arial", 18))
        self.lbl_total_fines = tk.Label(stats_frame, text="💰 Total Fines: ₹0", font=("Arial", 18))

        self.lbl_total_books.pack(pady=6)
        self.lbl_total_members.pack(pady=6)
        self.lbl_issued_books.pack(pady=6)
        self.lbl_total_fines.pack(pady=6)

    def update_dashboard(self):
        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute("SELECT SUM(total_copies) FROM books")
            total_books = cursor.fetchone()[0] or 0
            cursor.execute("SELECT COUNT(*) FROM members")
            total_members = cursor.fetchone()[0] or 0
            cursor.execute("SELECT COUNT(*) FROM issued WHERE return_date IS NULL")
            active_issues = cursor.fetchone()[0] or 0
            cursor.execute("SELECT SUM(total_fines) FROM members")
            total_fines = cursor.fetchone()[0] or 0
        finally:
            try:
                db.close()
            except Exception:
                pass

        self.lbl_total_books.config(text=f"📚 Total Books: {total_books}")
        self.lbl_total_members.config(text=f"👥 Total Members: {total_members}")
        self.lbl_issued_books.config(text=f"📖 Books Issued: {active_issues}")
        self.lbl_total_fines.config(text=f"💰 Total Fines: ₹{total_fines}")

    # ----------------- Books tab -----------------
    def setup_books_tab(self):
        top_frame = tk.Frame(self.tab_books)
        top_frame.pack(fill="x", pady=6)

        tk.Label(top_frame, text="Title").grid(row=0, column=0, padx=6)
        tk.Label(top_frame, text="Author").grid(row=0, column=1, padx=6)
        tk.Label(top_frame, text="ISBN").grid(row=0, column=2, padx=6)
        tk.Label(top_frame, text="Copies").grid(row=0, column=3, padx=6)

        self.book_title = tk.Entry(top_frame, width=30)
        self.book_author = tk.Entry(top_frame, width=25)
        self.book_isbn = tk.Entry(top_frame, width=20)
        self.book_copies = tk.Entry(top_frame, width=8)

        self.book_title.grid(row=1, column=0, padx=6, pady=6)
        self.book_author.grid(row=1, column=1, padx=6, pady=6)
        self.book_isbn.grid(row=1, column=2, padx=6, pady=6)
        self.book_copies.grid(row=1, column=3, padx=6, pady=6)

        ttk.Button(top_frame, text="Save Book", command=self.save_book).grid(row=1, column=4, padx=8)
        ttk.Button(top_frame, text="Delete Selected Book", command=self.delete_selected_book).grid(row=1, column=5, padx=8)

        # Search
        search_frame = tk.Frame(self.tab_books)
        search_frame.pack(fill="x", pady=6)
        tk.Label(search_frame, text="Search Title:").pack(side="left", padx=6)
        self.search_book = tk.Entry(search_frame, width=40)
        self.search_book.pack(side="left", padx=6)
        ttk.Button(search_frame, text="Search", command=self.search_books).pack(side="left", padx=6)
        ttk.Button(search_frame, text="Clear", command=self.load_books).pack(side="left", padx=6)

        # Treeview
        columns = ("ID","Title","Author","ISBN","Available")
        self.books_table = ttk.Treeview(self.tab_books, columns=columns, show="headings", height=14)
        for c in columns:
            self.books_table.heading(c, text=c)
            if c == "ID":
                self.books_table.column(c, width=60, anchor='w')
            else:
                self.books_table.column(c, width=180, anchor='w')
        self.books_table.pack(fill="both", expand=True, padx=10, pady=10)

    def save_book(self):
        title = self.book_title.get().strip()
        author = self.book_author.get().strip()
        isbn = self.book_isbn.get().strip()
        copies = self.book_copies.get().strip()
        if not title or not copies:
            messagebox.showerror("Error", "Please provide title and copies.")
            return
        try:
            copies_int = int(copies)
        except ValueError:
            messagebox.showerror("Error", "Copies must be an integer.")
            return

        db = connect_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO books(title, author, isbn, total_copies, available_copies) VALUES (?,?,?,?,?)",
                       (title, author, isbn, copies_int, copies_int))
        db.commit()
        db.close()
        self.book_title.delete(0, tk.END)
        self.book_author.delete(0, tk.END)
        self.book_isbn.delete(0, tk.END)
        self.book_copies.delete(0, tk.END)

        self.load_books()
        self.update_dashboard()
        messagebox.showinfo("Success", "Book saved.")

    def load_books(self):
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT book_id, title, author, isbn, available_copies FROM books")
        rows = cursor.fetchall()
        db.close()
        for r in self.books_table.get_children():
            self.books_table.delete(r)
        for row in rows:
            self.books_table.insert("", tk.END, values=row)

    def search_books(self):
        kw = self.search_book.get().strip()
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT book_id, title, author, isbn, available_copies FROM books WHERE title LIKE ?", ('%'+kw+'%',))
        rows = cursor.fetchall()
        db.close()
        for r in self.books_table.get_children():
            self.books_table.delete(r)
        for row in rows:
            self.books_table.insert("", tk.END, values=row)

    def delete_selected_book(self):
        sel = self.books_table.selection()
        if not sel:
            messagebox.showerror("Error", "Select a book to delete.")
            return
        item = self.books_table.item(sel[0])
        book_id = item['values'][0]
        # check issued copies
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) FROM issued WHERE book_id = ? AND return_date IS NULL", (book_id,))
        c = cursor.fetchone()[0] or 0
        if c > 0:
            db.close()
            messagebox.showerror("Error", "Cannot delete: active issued copies exist.")
            return

        if not messagebox.askyesno("Confirm", f"Delete book ID {book_id}?"):
            db.close()
            return

        cursor.execute("DELETE FROM books WHERE book_id = ?", (book_id,))
        db.commit()
        db.close()
        self.load_books()
        self.update_dashboard()
        messagebox.showinfo("Deleted", "Book removed.")

    # ----------------- Members -----------------
    def setup_members_tab(self):
        top_frame = tk.Frame(self.tab_members)
        top_frame.pack(fill="x", pady=6)
        tk.Label(top_frame, text="Name").grid(row=0, column=0, padx=6)
        tk.Label(top_frame, text="Email").grid(row=0, column=1, padx=6)
        tk.Label(top_frame, text="Phone").grid(row=0, column=2, padx=6)

        self.member_name = tk.Entry(top_frame, width=30)
        self.member_email = tk.Entry(top_frame, width=30)
        self.member_phone = tk.Entry(top_frame, width=15)
        self.member_name.grid(row=1, column=0, padx=6, pady=6)
        self.member_email.grid(row=1, column=1, padx=6, pady=6)
        self.member_phone.grid(row=1, column=2, padx=6, pady=6)
        ttk.Button(top_frame, text="Save Member", command=self.save_member).grid(row=1, column=3, padx=8)

        search_frame = tk.Frame(self.tab_members)
        search_frame.pack(fill="x", pady=6)
        tk.Label(search_frame, text="Search Name:").pack(side="left", padx=6)
        self.search_member = tk.Entry(search_frame, width=40)
        self.search_member.pack(side="left", padx=6)
        ttk.Button(search_frame, text="Search", command=self.search_members).pack(side="left", padx=6)
        ttk.Button(search_frame, text="Clear", command=self.load_members).pack(side="left", padx=6)

        columns = ("ID","Name","Email","Phone")
        self.members_table = ttk.Treeview(self.tab_members, columns=columns, show="headings", height=14)
        for c in columns:
            self.members_table.heading(c, text=c)
            self.members_table.column(c, width=200 if c!="ID" else 60, anchor='w')
        self.members_table.pack(fill="both", expand=True, padx=10, pady=10)

    def save_member(self):
        name = self.member_name.get().strip()
        email = self.member_email.get().strip()
        phone = self.member_phone.get().strip()
        if not name:
            messagebox.showerror("Error", "Please provide a name.")
            return
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO members(name, email, phone) VALUES (?,?,?)", (name, email, phone))
        db.commit()
        db.close()
        self.member_name.delete(0, tk.END)
        self.member_email.delete(0, tk.END)
        self.member_phone.delete(0, tk.END)
        self.load_members()
        self.update_dashboard()
        messagebox.showinfo("Success", "Member saved.")

    def load_members(self):
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT member_id, name, email, phone FROM members")
        rows = cursor.fetchall()
        db.close()
        for r in self.members_table.get_children():
            self.members_table.delete(r)
        for row in rows:
            self.members_table.insert("", tk.END, values=row)

    def search_members(self):
        kw = self.search_member.get().strip()
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT member_id, name, email, phone FROM members WHERE name LIKE ?", ('%'+kw+'%',))
        rows = cursor.fetchall()
        db.close()
        for r in self.members_table.get_children():
            self.members_table.delete(r)
        for row in rows:
            self.members_table.insert("", tk.END, values=row)

    # ----------------- Issue -----------------
    def setup_issue_tab(self):
        frame = tk.Frame(self.tab_issued)
        frame.pack(pady=8)
        tk.Label(frame, text="Book ID").grid(row=0, column=0, padx=6)
        tk.Label(frame, text="Member ID").grid(row=0, column=1, padx=6)
        self.issue_book_id = tk.Entry(frame, width=15)
        self.issue_member_id = tk.Entry(frame, width=15)
        self.issue_book_id.grid(row=1, column=0, padx=6, pady=6)
        self.issue_member_id.grid(row=1, column=1, padx=6, pady=6)
        ttk.Button(frame, text="Issue Book", command=self.issue_book).grid(row=1, column=2, padx=8)

        columns = ("ID","Book","Member","Issue Date","Due Date")
        self.issued_table = ttk.Treeview(self.tab_issued, columns=columns, show="headings", height=14)
        for c in columns:
            self.issued_table.heading(c, text=c)
            self.issued_table.column(c, width=160 if c!="ID" else 60, anchor='w')
        self.issued_table.pack(fill="both", expand=True, padx=10, pady=10)

    def issue_book(self):
        book_id = self.issue_book_id.get().strip()
        member_id = self.issue_member_id.get().strip()
        if not book_id or not member_id:
            messagebox.showerror("Error", "Provide both Book ID and Member ID.")
            return

        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT available_copies FROM books WHERE book_id = ?", (book_id,))
        r = cursor.fetchone()
        if not r:
            db.close()
            messagebox.showerror("Error", "Book ID not found.")
            return
        if r[0] <= 0:
            db.close()
            messagebox.showerror("Error", "No copies available.")
            return

        issue_dt = datetime.now().isoformat()
        due_dt = (datetime.now() + timedelta(days=14)).isoformat()
        cursor.execute("INSERT INTO issued(book_id, member_id, issue_date, due_date) VALUES (?,?,?,?)",
                       (book_id, member_id, issue_dt, due_dt))
        cursor.execute("UPDATE books SET available_copies = available_copies - 1 WHERE book_id = ?", (book_id,))
        db.commit()
        db.close()

        self.issue_book_id.delete(0, tk.END)
        self.issue_member_id.delete(0, tk.END)
        self.load_issued()
        self.load_books()
        self.update_dashboard()
        messagebox.showinfo("Success", "Book issued.")

    def load_issued(self):
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT issue_id, book_id, member_id, issue_date, due_date FROM issued WHERE return_date IS NULL")
        rows = cursor.fetchall()
        db.close()
        for r in self.issued_table.get_children():
            self.issued_table.delete(r)
        for row in rows:
            issue_date = row[3][:19].replace('T',' ') if row[3] else ''
            due_date = row[4][:19].replace('T',' ') if row[4] else ''
            self.issued_table.insert("", tk.END, values=(row[0], row[1], row[2], issue_date, due_date))

    # ----------------- Return -----------------
    def setup_return_tab(self):
        top = tk.Frame(self.tab_return)
        top.pack(fill="x", pady=8)
        tk.Label(top, text="Issue ID").grid(row=0, column=0, padx=6)
        self.return_issue_id = tk.Entry(top, width=15)
        self.return_issue_id.grid(row=0, column=1, padx=6)
        tk.Label(top, text="Fine/day (₹)").grid(row=0, column=2, padx=6)
        self.fine_input = tk.Entry(top, width=8)
        self.fine_input.insert(0, "10")
        self.fine_input.grid(row=0, column=3, padx=6)
        ttk.Button(top, text="Return Book", command=self.return_book).grid(row=0, column=4, padx=8)

        columns = ("ID","Book","Member","Issue Date","Due Date")
        self.return_table = ttk.Treeview(self.tab_return, columns=columns, show="headings", height=14)
        for c in columns:
            self.return_table.heading(c, text=c)
            self.return_table.column(c, width=150 if c!="ID" else 60, anchor='w')
        self.return_table.pack(fill="both", expand=True, padx=10, pady=10)

        self.load_pending_returns()

    def load_pending_returns(self):
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT issue_id, book_id, member_id, issue_date, due_date FROM issued WHERE return_date IS NULL")
        rows = cursor.fetchall()
        db.close()
        for r in self.return_table.get_children():
            self.return_table.delete(r)
        for row in rows:
            issue_date = row[3][:19].replace('T',' ') if row[3] else ''
            due_date = row[4][:19].replace('T',' ') if row[4] else ''
            self.return_table.insert("", tk.END, values=(row[0], row[1], row[2], issue_date, due_date))

    def return_book(self):
        issue_id = self.return_issue_id.get().strip()
        if not issue_id:
            messagebox.showerror("Error", "Provide issue ID.")
            return
        try:
            fine_per_day = float(self.fine_input.get())
        except ValueError:
            messagebox.showerror("Error", "Fine per day must be a number.")
            return

        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT book_id, member_id, due_date FROM issued WHERE issue_id = ? AND return_date IS NULL", (issue_id,))
        r = cursor.fetchone()
        if not r:
            db.close()
            messagebox.showerror("Error", "Invalid issue ID or already returned.")
            return

        book_id, member_id, due_date = r
        try:
            due_dt = datetime.fromisoformat(due_date)
        except Exception:
            due_dt = datetime.fromisoformat(due_date.replace(' ', 'T'))

        now = datetime.now()
        days_late = (now - due_dt).days
        fine = max(0, days_late * fine_per_day)

        cursor.execute("UPDATE issued SET return_date = ?, fine = ? WHERE issue_id = ?", (now.isoformat(), fine, issue_id))
        cursor.execute("UPDATE books SET available_copies = available_copies + 1 WHERE book_id = ?", (book_id,))
        cursor.execute("UPDATE members SET total_fines = total_fines + ? WHERE member_id = ?", (fine, member_id))
        db.commit()
        db.close()

        self.return_issue_id.delete(0, tk.END)
        self.load_pending_returns()
        self.load_issued()
        self.load_books()
        self.update_dashboard()
        messagebox.showinfo("Returned", f"Book returned. Fine: ₹{fine}")

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
