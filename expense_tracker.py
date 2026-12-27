import sqlite3
import tkinter as tk
from contextlib import closing
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from tkinter import ttk, messagebox, filedialog

# Data is kept outside the project folder so it cannot be committed by mistake.
DATA_DIR = Path.home() / ".expense_tracker"
DB_PATH = DATA_DIR / "finance_tracker.db"
OLD_DB_PATH = Path(__file__).resolve().parent / "finance_tracker.db"

TYPES = ("Income", "Expense")
CATEGORIES = ("Food", "Transport", "Academic", "Tech/Gadgets", "Savings", "Pocket Money", "Other")
MAX_AMOUNT = Decimal("1000000000")
MAX_CATEGORY = 30
MAX_DESC = 100


def parse_amount(text):
    """Return a positive amount with 2 decimals, or None if the input is invalid."""
    try:
        value = Decimal(str(text).strip())
        if not value.is_finite() or value <= 0 or value > MAX_AMOUNT:
            return None
        value = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        return None
    return value if value > 0 else None


def pdf_safe(value, limit):
    """Built-in PDF fonts support Latin-1 only; replace anything else with '?'."""
    text = " ".join(str(value).split()).replace("₹", "Rs. ")
    text = text.encode("latin-1", "replace").decode("latin-1")
    return text if len(text) <= limit else text[:limit - 3] + "..."


def open_database():
    DATA_DIR.mkdir(mode=0o700, exist_ok=True)
    first_run = not DB_PATH.exists()
    conn = sqlite3.connect(DB_PATH)
    if first_run and OLD_DB_PATH.exists():
        # Copy records from the previous version; the old file is left untouched.
        with closing(sqlite3.connect(OLD_DB_PATH)) as old:
            old.backup(conn)
    with conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                type TEXT,
                category TEXT,
                amount REAL,
                description TEXT
            )
        ''')
    return conn


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("950x550")

        self.bg_color = "#F5F7FA"
        self.card_color = "#FFFFFF"
        self.text_color = "#2D3748"
        self.accent_color = "#3182CE"
        self.root.configure(bg=self.bg_color)

        self.conn = open_database()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.setup_styles()
        self.create_gui()
        self.update_dashboard()

    def close(self):
        self.conn.close()
        self.root.destroy()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background=self.bg_color)
        style.configure("Card.TFrame", background=self.card_color)
        style.configure("TLabel", background=self.bg_color, foreground=self.text_color, font=("Segoe UI", 10))
        style.configure("Card.TLabel", background=self.card_color, foreground=self.text_color, font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 24, "bold"), background=self.bg_color, foreground=self.text_color)
        style.configure("TButton", font=("Segoe UI", 10, "bold"), background=self.accent_color, foreground="white", padding=6)
        style.map("TButton", background=[('active', '#2B6CB0')])
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=30, background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#E2E8F0", foreground=self.text_color)

    def make_card(self, parent, title, color, size=16):
        card = ttk.Frame(parent, style="Card.TFrame", padding=(15, 10))
        card.pack(side=tk.LEFT, padx=10)
        ttk.Label(card, text=title, style="Card.TLabel").pack()
        value = ttk.Label(card, text="₹0.00", font=("Segoe UI", size, "bold"),
                          foreground=color, background=self.card_color)
        value.pack()
        return value

    def create_gui(self):
        header = ttk.Frame(self.root, padding=(20, 10))
        header.pack(fill=tk.X)
        ttk.Label(header, text="My Finances", style="Header.TLabel").pack(side=tk.LEFT)
        summary = ttk.Frame(header)
        summary.pack(side=tk.RIGHT)
        self.lbl_income = self.make_card(summary, "Total Income", "#38A169")
        self.lbl_expense = self.make_card(summary, "Total Expense", "#E53E3E")
        self.lbl_balance = self.make_card(summary, "Total Balance", self.accent_color, 18)

        main = ttk.Frame(self.root, padding=20)
        main.pack(fill=tk.BOTH, expand=True)

        form = ttk.Frame(main, style="Card.TFrame", padding=20)
        form.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        ttk.Label(form, text="Add New Transaction", font=("Segoe UI", 14, "bold"),
                  style="Card.TLabel").pack(anchor=tk.W, pady=(0, 15))

        self.type_var = tk.StringVar(value="Expense")
        self.category_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.desc_var = tk.StringVar()

        def label(text):
            ttk.Label(form, text=text, style="Card.TLabel").pack(anchor=tk.W)

        label("Type")
        ttk.Combobox(form, textvariable=self.type_var, values=TYPES, state="readonly").pack(fill=tk.X, pady=(0, 10))
        label("Category")
        ttk.Combobox(form, textvariable=self.category_var, values=CATEGORIES).pack(fill=tk.X, pady=(0, 10))
        label("Amount (₹)")
        ttk.Entry(form, textvariable=self.amount_var).pack(fill=tk.X, pady=(0, 10))
        label("Description")
        ttk.Entry(form, textvariable=self.desc_var).pack(fill=tk.X, pady=(0, 20))
        ttk.Button(form, text="Save Transaction", command=self.add_transaction).pack(fill=tk.X)

        right = ttk.Frame(main)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        toolbar = ttk.Frame(right, padding=(0, 0, 0, 10))
        toolbar.pack(fill=tk.X)
        ttk.Button(toolbar, text="Export to PDF", command=self.export_pdf).pack(side=tk.RIGHT)
        ttk.Button(toolbar, text="Delete Selected", command=self.delete_transaction).pack(side=tk.RIGHT, padx=10)

        table = ttk.Frame(right)
        table.pack(fill=tk.BOTH, expand=True)
        widths = {"ID": 30, "Date": 90, "Type": 70, "Category": 100, "Amount": 80, "Description": 150}
        self.tree = ttk.Treeview(table, columns=tuple(widths), show="headings", selectmode="browse")
        for col, width in widths.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor=tk.CENTER)
        self.tree.tag_configure('evenrow', background='#F9FAFB')
        self.tree.tag_configure('oddrow', background='#FFFFFF')
        self.tree.tag_configure('income_row', background='#C6F6D5')
        self.tree.tag_configure('high_expense_row', background='#FED7D7')
        scrollbar = ttk.Scrollbar(table, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

    def fetch_records(self):
        return self.conn.execute(
            "SELECT id, date, type, category, amount, description FROM transactions ORDER BY id DESC"
        ).fetchall()

    def add_transaction(self):
        trans_type = self.type_var.get()
        category = self.category_var.get().strip()
        desc = self.desc_var.get().strip()
        amount = parse_amount(self.amount_var.get())

        if trans_type not in TYPES or not category:
            messagebox.showerror("Input Error", "Please choose a type and a category.")
            return
        if amount is None:
            messagebox.showerror("Input Error", f"Amount must be between 0.01 and {MAX_AMOUNT}.")
            return
        if len(category) > MAX_CATEGORY or len(desc) > MAX_DESC:
            messagebox.showerror("Input Error",
                                 f"Limit: category {MAX_CATEGORY}, description {MAX_DESC} characters.")
            return

        try:
            with self.conn:
                self.conn.execute(
                    "INSERT INTO transactions (date, type, category, amount, description) VALUES (?, ?, ?, ?, ?)",
                    (datetime.now().strftime("%Y-%m-%d"), trans_type, category, float(amount), desc))
        except sqlite3.Error:
            messagebox.showerror("Database Error", "Could not save the transaction.")
            return

        self.amount_var.set("")
        self.desc_var.set("")
        self.update_dashboard()

    def delete_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select a transaction to delete.")
            return
        record_id = self.tree.item(selected[0], 'values')[0]
        if not messagebox.askyesno("Confirm Delete", f"Delete transaction ID {record_id}?"):
            return
        try:
            with self.conn:
                self.conn.execute("DELETE FROM transactions WHERE id=?", (record_id,))
        except sqlite3.Error:
            messagebox.showerror("Database Error", "Could not delete the record.")
            return
        self.update_dashboard()

    def export_pdf(self):
        try:
            from fpdf import FPDF
        except ImportError:
            messagebox.showerror("Missing Library", "Run: pip install -r requirements.txt")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")], title="Export Data as PDF")
        if not filepath:
            return

        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(190, 10, "Personal Expense Report", align="C", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(5)

            pdf.set_font("Helvetica", "B", 10)
            for title, lbl in (("Income", self.lbl_income), ("Expense", self.lbl_expense),
                               ("Balance", self.lbl_balance)):
                pdf.cell(63, 10, pdf_safe(f"Total {title}: {lbl.cget('text')}", 40), border=1, align="C")
            pdf.ln(20)

            widths = (15, 30, 25, 35, 25, 60)
            limits = (8, 12, 10, 16, 16, 28)

            def row(values, fill=False):
                for value, width, limit in zip(values, widths, limits):
                    pdf.cell(width, 10, pdf_safe(value, limit), border=1, align="C", fill=fill)
                pdf.ln()

            pdf.set_fill_color(226, 232, 240)
            row(("ID", "Date", "Type", "Category", "Amount", "Description"), fill=True)
            pdf.set_font("Helvetica", "", 9)
            for r in self.fetch_records():
                amount = parse_amount(r[4])
                if amount is not None:
                    row((r[0], r[1], r[2], r[3], f"{amount:.2f}", r[5] or ""))

            pdf.output(filepath)
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to generate PDF:\n{e}")
            return
        messagebox.showinfo("Success", f"Data exported to:\n{filepath}")

    def update_dashboard(self):
        self.tree.delete(*self.tree.get_children())
        income = expense = Decimal("0")
        for count, record in enumerate(self.fetch_records()):
            amount = parse_amount(record[4])
            if amount is None:  # skip damaged rows instead of crashing
                continue
            if record[2] == "Income":
                income += amount
                tag = 'income_row'
            else:
                expense += amount
                tag = ('high_expense_row' if amount > 500
                       else 'evenrow' if count % 2 == 0 else 'oddrow')
            values = list(record)
            values[4] = f"₹{amount:.2f}"
            self.tree.insert("", tk.END, values=values, tags=(tag,))

        balance = income - expense
        self.lbl_income.config(text=f"₹{income:.2f}")
        self.lbl_expense.config(text=f"₹{expense:.2f}")
        self.lbl_balance.config(text=f"₹{balance:.2f}",
                                foreground="#E53E3E" if balance < 0 else self.accent_color)


if __name__ == "__main__":
    root = tk.Tk()
    try:
        ExpenseTracker(root)
    except (sqlite3.Error, OSError) as error:
        messagebox.showerror("Startup Error", f"Could not open the database:\n{error}")
        root.destroy()
    else:
        root.mainloop()
