import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import csv
import os
import base64
from io import BytesIO

EMBEDDED_BG_IMAGE = b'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'

USERS_FILE = 'users.csv'
BOOKS_FILE = 'books.csv'

def load_data(filename):
    if not os.path.exists(filename):
        return []
    with open(filename, 'r', newline='') as f:
        reader = csv.DictReader(f)
        return list(reader)

def save_data(filename, data, fieldnames):
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

class LibrarySystem(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("🏛️ Library Management System")
        self.geometry("750x520")

        # ---------------------------
        # FIXED: BACKGROUND IMAGE
        # ---------------------------
        bg_data = base64.b64decode(EMBEDDED_BG_IMAGE)
        bg_image = Image.open(BytesIO(bg_data))
        bg_image = bg_image.resize((750, 520))
        self.bg_photo = ImageTk.PhotoImage(bg_image)

        # background stays forever
        self.bg_label = tk.Label(self, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # This frame will hold widgets for every screen
        self.content_frame = tk.Frame(self, bg="white")  
        self.content_frame.place(relx=0.5, rely=0.5, anchor="center")

        self.users = load_data(USERS_FILE)
        self.books = load_data(BOOKS_FILE)

        self.user_fieldnames = ['Role', 'Username', 'Password']
        self.book_fieldnames = ['ID', 'Title', 'Author', 'Status', 'Borrower_ID']

        self.current_user = None

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=('Times New Roman', 12, 'bold'), padding=4)
        style.configure("TLabel", font=('Times New Roman', 12))

        self.show_login_register()

    # ---------------------------
    # FIXED CLEAR FRAME
    # ---------------------------
    def clear_frame(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    # ---------------------------
    # LOGIN SCREEN
    # ---------------------------
    def show_login_register(self):
        """Display the login and registration options."""
        self.clear_frame()
        tk.Label(self, text="Welcome to the Library \n📖", 
                 font=('Brush Script MT', 30, 'bold'), fg="#ECF0F1", bg="#2C3E50").pack(pady=20)

        form_frame = tk.Frame(self, bg="#2C3E50")
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Username:", fg="white", bg="#2C3E50", font=('Comic Sans MS', 12)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.username_entry = ttk.Entry(form_frame, width=25)
        self.username_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Password:", fg="white", bg="#2C3E50", font=('Comic Sans MS', 12)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.password_entry = ttk.Entry(form_frame, show="*", width=25)
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(self, text=" Login", command=self.login).pack(pady=10)
        ttk.Button(self, text=" Register New User", command=self.show_register).pack(pady=5)

    def show_register(self):
        """Open a new window for user registration."""
        register_window = tk.Toplevel(self)
        register_window.title("Register")
        register_window.geometry("350x250")
        register_window.configure(bg="#34495E")

        form_frame = tk.Frame(register_window, bg="#34495E")
        form_frame.pack(pady=10, padx=10)

        tk.Label(form_frame, text="Username:", fg="white", bg="#34495E").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        reg_user = ttk.Entry(form_frame)
        reg_user.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Password:", fg="white", bg="#34495E").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        reg_pass = ttk.Entry(form_frame, show="*")
        reg_pass.grid(row=1, column=1, padx=5, pady=5)

        role_var = tk.StringVar(register_window)
        role_var.set("Member")
        tk.Label(form_frame, text="Role:", fg="white", bg="#34495E").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        ttk.OptionMenu(form_frame, role_var, "Member", "Admin").grid(row=2, column=1, padx=5, pady=5)

        def register_user():
            username = reg_user.get()
            password = reg_pass.get()
            role = role_var.get()

            if not username or not password:
                messagebox.showerror("Error", "Username and password cannot be empty.")
                return
            if any(user['Username'] == username for user in self.users):
                messagebox.showerror("Error", "Username already exists.")
                return

            new_user = {'Role': role, 'Username': username, 'Password': password}
            self.users.append(new_user)
            save_data(USERS_FILE, self.users, self.user_fieldnames)
            self.users = load_data(USERS_FILE)
            messagebox.showinfo("Success", f"{role} registered successfully!")
            register_window.destroy()

        ttk.Button(register_window, text="✅ Submit Registration", command=register_user).pack(pady=15)

    def login(self):
        """Authenticate user and show appropriate dashboard."""
        self.users = load_data(USERS_FILE)
        username = self.username_entry.get()
        password = self.password_entry.get()
        user = next((u for u in self.users if u['Username'] == username and u['Password'] == password), None)

        if user:
            self.current_user = user
            messagebox.showinfo("Success", f"Logged in as {user['Role']}")
            if user['Role'] == 'Admin':
                self.show_admin_dashboard()
            else:
                self.show_member_dashboard()
        else:
            messagebox.showerror("Error", "Invalid username or password.")

    def logout(self):
        """Log out the current user and return to login screen."""
        self.current_user = None
        messagebox.showinfo("Logout", "You have been logged out.")
        self.show_login_register()

    # --- Admin Dashboard ---
    
    def show_admin_dashboard(self):
        admin_win = tk.Toplevel(self)
        admin_win.title("Admin Dashboard")
        admin_win.geometry("400x400")

        tk.Label(admin_win, text=f"Admin Dashboard for {self.current_user['Username']}",
             font=('Arial', 14, 'bold')).pack(pady=10)

        tasks = [
            ("Add New Book", self.add_book),
            ("Remove Book", self.remove_book),
            ("View All Books", lambda: self.view_books_list(admin_view=True)),
            ("View Borrowers List", self.view_borrowers_list),
            ("Borrow Book (as Admin)", self.handle_borrow_return),
            ("Return Book (as Admin)", self.handle_borrow_return_admin),
        ]

        for text, command in tasks:
            tk.Button(admin_win, text=text, command=command, width=30).pack(pady=5)

        tk.Button(admin_win, text="Logout", command=self.logout,
              bg='red', fg='white').pack(pady=20)

        
    def add_book(self):
        """Prompts the admin to add a new book."""
        book_id = simpledialog.askstring("Add Book", "Enter Book ID (e.g., 103):")
        if not book_id: return

        if any(book['ID'] == book_id for book in self.books):
            messagebox.showerror("Error", "Book ID already exists.")
            return

        title = simpledialog.askstring("Add Book", "Enter Book Title:")
        author = simpledialog.askstring("Add Book", "Enter Author Name:")
        
        if title and author:
            new_book = {'ID': book_id, 'Title': title, 'Author': author, 'Status': 'Available', 'Borrower_ID': 'N/A'}
            self.books.append(new_book)
            save_data(BOOKS_FILE, self.books, self.book_fieldnames)
            messagebox.showinfo("Success", f"Book '{title}' added successfully.")
        
    def remove_book(self):
        """Prompts the admin to remove an existing book."""
        book_id = simpledialog.askstring("Remove Book", "Enter Book ID to remove:")
        if not book_id: return
        
        original_len = len(self.books)
        self.books = [book for book in self.books if book['ID'] != book_id]
        
        if len(self.books) < original_len:
            save_data(BOOKS_FILE, self.books, self.book_fieldnames)
            messagebox.showinfo("Success", f"Book ID {book_id} removed successfully.")
        else:
            messagebox.showerror("Error", f"Book ID {book_id} not found.")

    def view_borrowers_list(self):
        """Displays a list of all currently borrowed books and who has them."""
        borrowed_books = [book for book in self.books if book['Status'] == 'Borrowed']
        
        if not borrowed_books:
            messagebox.showinfo("Borrowers List", "No books are currently borrowed.")
            return

        list_window = tk.Toplevel(self)
        list_window.title("Current Borrowers")
        
        text_content = "ID | Title | Borrower Username\n"
        text_content += "--------------------------------------\n"
        for book in borrowed_books:
            text_content += f"{book['ID']} | {book['Title']} | {book['Borrower_ID']}\n"

        tk.Label(list_window, text=text_content, justify=tk.LEFT, font=('Courier', 10)).pack(padx=10, pady=10)

    def handle_borrow_return_admin(self):
        """Admin can return a book for any user."""
        book_id = simpledialog.askstring("Return Book", "Enter Book ID to return:")
        if not book_id: return
        
        book = next((b for b in self.books if b['ID'] == book_id), None)
        
        if book is None:
            messagebox.showerror("Error", f"Book ID {book_id} not found.")
            return
            
        if book['Status'] == 'Available':
            messagebox.showinfo("Info", f"Book '{book['Title']}' is already available.")
            return

        # Perform the return action
        borrower = book['Borrower_ID']
        book['Status'] = 'Available'
        book['Borrower_ID'] = 'N/A'
        save_data(BOOKS_FILE, self.books, self.book_fieldnames)
        messagebox.showinfo("Success", f"Book '{book['Title']}' returned by user '{borrower}'.")


    # --- Member Dashboard & Shared Logic ---
    
    def show_member_dashboard(self):
        member_win = tk.Toplevel(self)
        member_win.title("Member Dashboard")
        member_win.geometry("400x350")

        tk.Label(member_win, text=f"Member Dashboard for {self.current_user['Username']}",
             font=('Arial', 14, 'bold')).pack(pady=10)

        tk.Button(member_win, text="View Available Books",
              command=lambda: self.view_books_list(admin_view=False),
              width=30).pack(pady=5)

        tk.Button(member_win, text="Borrow Book",
              command=lambda: self.handle_borrow_return(action='borrow'),
              width=30).pack(pady=5)

        tk.Button(member_win, text="Return Book",
              command=lambda: self.handle_borrow_return(action='return'),
              width=30).pack(pady=5)

        tk.Button(member_win, text="Logout", command=self.logout,
              bg='red', fg='white').pack(pady=20)


    def view_books_list(self, admin_view=False):
        """Displays the book list in a new window."""
        list_window = tk.Toplevel(self)
        list_window.title("Available Books" if not admin_view else "All Books")
        
        # Determine which books to show
        if not admin_view:
            display_books = [b for b in self.books if b['Status'] == 'Available']
            headers = "ID | Title | Author"
        else:
            display_books = self.books
            headers = "ID | Title | Author | Status | Borrower_ID"

        if not display_books:
            messagebox.showinfo("Book List", "No books available/registered.")
            return

        text_content = headers + "\n"
        text_content += "--------------------------------------\n"
        
        for book in display_books:
            if not admin_view:
                text_content += f"{book['ID']} | {book['Title']} | {book['Author']}\n"
            else:
                text_content += f"{book['ID']} | {book['Title']} | {book['Author']} | {book['Status']} | {book['Borrower_ID']}\n"

        tk.Label(list_window, text=text_content, justify=tk.LEFT, font=('Courier', 10)).pack(padx=10, pady=10)

    def handle_borrow_return(self, action=None):
        """Handles both borrow and return actions for a member."""
        
        # If Admin called it without action, ask
        if self.current_user['Role'] == 'Admin' and action is None:
            action = simpledialog.askstring("Action", "Type 'borrow' or 'return':").lower()
            if action not in ['borrow', 'return']: return

        # Ask for the book ID
        book_id = simpledialog.askstring(f"{action.title()} Book", "Enter Book ID:")
        if not book_id: return
        
        book = next((b for b in self.books if b['ID'] == book_id), None)
        
        if book is None:
            messagebox.showerror("Error", f"Book ID {book_id} not found.")
            return

        # --- Borrow Logic ---
        if action == 'borrow':
            if book['Status'] == 'Available':
                book['Status'] = 'Borrowed'
                book['Borrower_ID'] = self.current_user['Username']
                save_data(BOOKS_FILE, self.books, self.book_fieldnames)
                messagebox.showinfo("Success", f"Book '{book['Title']}' borrowed successfully.")
            else:
                messagebox.showerror("Error", f"Book '{book['Title']}' is currently borrowed by {book['Borrower_ID']}.")

        # --- Return Logic ---
        elif action == 'return':
            if book['Status'] == 'Borrowed' and book['Borrower_ID'] == self.current_user['Username']:
                book['Status'] = 'Available'
                book['Borrower_ID'] = 'N/A'
                save_data(BOOKS_FILE, self.books, self.book_fieldnames)
                messagebox.showinfo("Success", f"Book '{book['Title']}' returned successfully.")
            elif book['Status'] == 'Available':
                 messagebox.showinfo("Info", f"Book '{book['Title']}' is already available.")
            else:
                messagebox.showerror("Error", f"You did not borrow this book (currently held by {book['Borrower_ID']}).")
        
# --- Run the Application ---
if __name__ == "__main__":
    # Create initial files if they don't exist
    if not os.path.exists(USERS_FILE):
        initial_users = [
            {'Role': 'Admin', 'Username': 'admin', 'Password': '123'},
            {'Role': 'Member', 'Username': 'member', 'Password': '123'}
        ]
        save_data(USERS_FILE, initial_users, ['Role', 'Username', 'Password'])
    
    if not os.path.exists(BOOKS_FILE):
        initial_books = [
            {'ID': '101', 'Title': 'The Python Handbook', 'Author': 'Guido', 'Status': 'Available', 'Borrower_ID': 'N/A'},
            {'ID': '102', 'Title': 'Modern Tkinter', 'Author': 'T. Kinter', 'Status': 'Available', 'Borrower_ID': 'N/A'}
        ]
        save_data(BOOKS_FILE, initial_books, ['ID', 'Title', 'Author', 'Status', 'Borrower_ID'])
        
    app = LibrarySystem()
    app.mainloop()
