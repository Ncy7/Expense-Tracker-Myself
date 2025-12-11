# For the Graphical User Interface using Tkinter

import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from datetime import date
import expense_tracker as et  # import the modified expense_tracker.py

class ExpenseTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker GUI")
        self.df = et.load_expenses()

        # --- Buttons ---
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Add Expense", width=15, command=self.add_expense).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="View Expenses", width=15, command=self.view_expenses).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Summary", width=15, command=self.show_summary).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Delete Selected", width=15, command=self.delete_expense).grid(row=0, column=3, padx=5)

        # --- Treeview ---
        columns = ("#", "Date", "Category", "Amount", "Note")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", selectmode="extended")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        self.view_expenses()  # initial load

    # ----------------- GUI Methods -----------------
    def add_expense(self):
        try:
            exp_date = simpledialog.askstring("Date", f"Enter date (YYYY-MM-DD) or leave empty for today ({date.today()}):")
            if not exp_date:
                exp_date = date.today().isoformat()

            amount = simpledialog.askfloat("Amount", "Enter amount:")
            if amount is None:
                return

            category = simpledialog.askstring("Category", "Enter category:")
            if not category:
                return

            note = simpledialog.askstring("Note", "Optional note:")
            if not note:
                note = ""

            self.df = et.add_expense(self.df, date_str=exp_date, amount=amount, category=category, note=note)
            et.save_expenses(self.df)
            self.view_expenses()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def view_expenses(self):
        month = simpledialog.askstring("Month Filter", "Enter month (YYYY-MM) or leave empty for all:")
        df_view = et.filter_by_month(self.df, month)

        # Clear treeview
        for row in self.tree.get_children():
            self.tree.delete(row)

        for i, row in df_view.iterrows():
            self.tree.insert("", "end", iid=i, values=(i+1, row['date'], row['category'], row['amount'], row['note']))

    def show_summary(self):
        month = simpledialog.askstring("Month Filter", "Enter month (YYYY-MM) or leave empty for all:")
        summary_data = et.summary_by_category(self.df, month)
        if not summary_data:
            messagebox.showinfo("Summary", f"No data found for {month}")
            return
        summary = summary_data["summary"]
        total = summary_data["total"]

        msg = f"SUMMARY BY CATEGORY\n{'-'*30}\n"
        for cat, amt in summary.items():
            msg += f"{cat.capitalize():<15} ${amt:.2f}\n"
        msg += f"\nTotal: ${total:.2f}"
        messagebox.showinfo("Summary", msg)

    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Delete", "No expense selected!")
            return

        confirm = messagebox.askyesno("Delete", f"Are you sure you want to delete {len(selected)} expense(s)?")
        if not confirm:
            return

        indices = [int(iid) for iid in selected]
        self.df = et.delete_expense(self.df, indices)
        et.save_expenses(self.df)
        self.view_expenses()

# ----------------- Run Application -----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTrackerGUI(root)
    root.mainloop()
