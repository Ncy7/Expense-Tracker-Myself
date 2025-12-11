# 04-Expense-Tracker/expense_tracker.py
import pandas as pd
from datetime import date
import os

FILE_NAME = "expenses.xlsx"

def load_expenses():
    if not os.path.exists(FILE_NAME):
        print("No previous data found – starting fresh!\n")
        return pd.DataFrame(columns=["date", "category", "amount", "note"])
    
    # Explicitly specify engine
    xls = pd.ExcelFile(FILE_NAME, engine='openpyxl')
    df = pd.concat([xls.parse(sheet_name) for sheet_name in xls.sheet_names], ignore_index=True)
    print(f"Loaded {len(df)} expense(s)!\n")
    return df

def save_expenses(df):
    if df.empty:
        # Create an empty sheet with headers
        df_empty = pd.DataFrame(columns=["date", "category", "amount", "note"])
        with pd.ExcelWriter(FILE_NAME, engine="openpyxl") as writer:
            df_empty.to_excel(writer, sheet_name="Empty", index=False)
        return

    # Save each month as a separate sheet
    with pd.ExcelWriter(FILE_NAME, engine="openpyxl") as writer:
        for month, group in df.groupby(df['date'].str[:7]):
            group.to_excel(writer, sheet_name=month, index=False)

def add_expense(df):
    print("\n--- Add New Expense ---")
    
    # Date input (optional)
    while True:
        date_str = input(f"Date (YYYY-MM-DD, leave empty for today {date.today()}): ").strip()
        if not date_str:
            expense_date = date.today().isoformat()
            break
        try:
            expense_date = pd.to_datetime(date_str, format="%Y-%m-%d").date().isoformat()
            break
        except ValueError:
            print("Invalid date format! Please enter YYYY-MM-DD.")
    
    # Amount input
    while True:
        try:
            amount = float(input("Amount: $"))
            break
        except ValueError:
            print("Invalid amount! Please enter a number.")
    
    category = input("Category (food/transport/etc): ").strip().lower()
    note = input("Note (optional): ").strip()
    
    expense = {
        "date": expense_date,
        "category": category,
        "amount": amount,
        "note": note
    }
    df = pd.concat([df, pd.DataFrame([expense])], ignore_index=True)
    print("Expense added!\n")
    return df

def show_expenses(df):
    if df.empty:
        print("No expenses recorded yet!\n")
        return
    
    month = input("Enter month to view (YYYY-MM, or leave empty for all): ").strip()
    if month:
        df_month = df[df['date'].str.startswith(month)]
    else:
        df_month = df.copy()
    
    if df_month.empty:
        print(f"No expenses found for {month}!\n")
        return
    
    print("="*60)
    print(f"{'#':<3} {'Date':<12} {'Category':<15} {'Amount':>8}  {'Note'}")
    print("-"*60)
    
    total = 0
    for i, row in df_month.iterrows():
        print(f"{i+1:<3} {row['date']:<12} {row['category']:<15} ${row['amount']:>7.2f}  {row['note']}")
        total += row['amount']
    
    print("-"*60)
    print(f"{'TOTAL':<38} ${total:>7.2f}\n")

def show_summary(df):
    if df.empty:
        print("No data to summarize!\n")
        return
    
    month = input("Enter month to summarize (YYYY-MM, or leave empty for all): ").strip()
    if month:
        df_month = df[df['date'].str.startswith(month)]
    else:
        df_month = df.copy()
    
    if df_month.empty:
        print(f"No expenses found for {month}!\n")
        return
    
    summary = df_month.groupby('category')['amount'].sum().sort_values(ascending=False)
    
    print("SUMMARY BY CATEGORY")
    print("-" * 40)
    for cat, amt in summary.items():
        print(f"{cat.capitalize():<20} ${amt:>8.2f}")
    print("-" * 40)
    
    total = df_month['amount'].sum()
    if month:
        print(f"Total for {month}: ${total:.2f}\n")
    else:
        print(f"Total for all time: ${total:.2f}\n")

def delete_expense(df):
    if df.empty:
        print("No expenses to delete!\n")
        return df
    
    show_expenses(df)
    
    indices_str = input("Enter # of expenses to delete (comma-separated, or 0 to cancel): ").strip()
    if indices_str == "0":
        print("Cancelled.\n")
        return df

    try:
        indices = [int(x) - 1 for x in indices_str.split(",")]
        # Validate indices
        invalid = [i for i in indices if i < 0 or i >= len(df)]
        if invalid:
            print(f"Invalid indices: {', '.join(str(i+1) for i in invalid)}")
            return df
        
        # Show selected rows for confirmation
        print("\nYou are about to delete:")
        for i in indices:
            row = df.iloc[i]
            print(f"{i+1}: {row['category']} ${row['amount']} on {row['date']} - {row['note']}")
        
        confirm = input("Are you sure? (y/n): ").lower()
        if confirm == 'y':
            df = df.drop(df.index[indices]).reset_index(drop=True)
            print("Selected expenses deleted!\n")
        else:
            print("Cancelled.\n")
            
    except ValueError:
        print("Invalid input! Please enter numbers separated by commas.")
    
    return df

def main():
    print("Personal Expense Tracker v4".center(50, "="))
    df = load_expenses()
    
    while True:
        print("1. Add expense")
        print("2. View expenses")
        print("3. View summary")
        print("4. Delete expense")
        print("5. Quit")
        choice = input("\nChoose (1-5): ").strip()
        
        if choice == "1":
            df = add_expense(df)
            save_expenses(df)
        elif choice == "2":
            show_expenses(df)
        elif choice == "3":
            show_summary(df)
        elif choice == "4":
            df = delete_expense(df)
            save_expenses(df)
        elif choice == "5":
            print("Goodbye! All data saved.")
            break
        else:
            print("Invalid choice!\n")

if __name__ == "__main__":
    main()
