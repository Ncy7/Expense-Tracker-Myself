# expense_tracker.py
# for the gui interface
import pandas as pd
from datetime import date
import os

FILE_NAME = "expenses.xlsx"

# ---------------------- Data Handling ----------------------

def load_expenses():
    if not os.path.exists(FILE_NAME):
        return pd.DataFrame(columns=["date", "category", "amount", "note"])
    try:
        xls = pd.ExcelFile(FILE_NAME, engine="openpyxl")
        df = pd.concat([xls.parse(sheet_name) for sheet_name in xls.sheet_names], ignore_index=True)
        return df
    except Exception:
        # Corrupted file, start fresh
        return pd.DataFrame(columns=["date", "category", "amount", "note"])

def save_expenses(df):
    if df.empty:
        df_empty = pd.DataFrame(columns=["date", "category", "amount", "note"])
        with pd.ExcelWriter(FILE_NAME, engine="openpyxl") as writer:
            df_empty.to_excel(writer, sheet_name="Empty", index=False)
        return
    with pd.ExcelWriter(FILE_NAME, engine="openpyxl") as writer:
        for month, group in df.groupby(df['date'].str[:7]):
            group.to_excel(writer, sheet_name=month, index=False)

# ---------------------- Expense Operations ----------------------

def add_expense(df, date_str=None, amount=None, category=None, note=""):
    """Add expense to DataFrame. If called from CLI, parameters can be None."""
    # Default date
    if date_str is None:
        date_str = date.today().isoformat()
    # Ensure all required fields are provided
    if amount is None or not category:
        raise ValueError("Amount and category are required")
    expense = {
        "date": date_str,
        "category": category.lower(),
        "amount": float(amount),
        "note": note
    }
    df = pd.concat([df, pd.DataFrame([expense])], ignore_index=True)
    return df

def delete_expense(df, indices):
    """Delete expenses by list of DataFrame indices"""
    df = df.drop(df.index[indices]).reset_index(drop=True)
    return df

def filter_by_month(df, month_str):
    """Return DataFrame filtered by YYYY-MM string"""
    if month_str:
        return df[df['date'].str.startswith(month_str)]
    return df.copy()

def summary_by_category(df, month_str=None):
    """Return summary as dict {category: total_amount}"""
    df_view = filter_by_month(df, month_str)
    if df_view.empty:
        return {}
    summary = df_view.groupby('category')['amount'].sum().sort_values(ascending=False).to_dict()
    total = df_view['amount'].sum()
    return {"summary": summary, "total": total}
