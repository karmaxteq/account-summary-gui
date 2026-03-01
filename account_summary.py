import re
import tkinter as tk
from tkinter import scrolledtext, messagebox
import json


class AccountSummaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Account Summary")
        self.root.geometry("800x600")

        # Map of ID -> cumulative amount.
        self.accounts = {}
        # Buffered rows that have not been summarized yet.
        self.current_data = []

        # Build the UI.
        self.create_widgets()

    def create_widgets(self):
        # Input row for IDs and amount.
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=(10, 5), padx=10, fill=tk.X)

        id_label = tk.Label(input_frame, text="IDs (comma-separated)", font=("Arial", 12))
        id_label.grid(row=0, column=0, padx=5)

        amount_label = tk.Label(input_frame, text="Amount", font=("Arial", 12))
        amount_label.grid(row=0, column=1, padx=5)

        # Text entries for IDs and amount.
        self.id_entry = tk.Entry(input_frame, width=40, font=("Arial", 12))
        self.id_entry.grid(row=1, column=0, padx=5)

        self.amount_entry = tk.Entry(input_frame, width=15, font=("Arial", 12))
        self.amount_entry.grid(row=1, column=1, padx=5)

        # Button to append the current row.
        add_row_button = tk.Button(input_frame, text="Add Row", command=self.add_row, font=("Arial", 12))
        add_row_button.grid(row=1, column=2, padx=5)

        # Input data display header.
        input_data_frame = tk.Frame(self.root)
        input_data_frame.pack(pady=5, padx=10, fill=tk.X)

        input_data_label = tk.Label(input_data_frame, text="Pending rows:", font=("Arial", 12))
        input_data_label.pack(side=tk.LEFT)

        # Button to clear pending rows.
        clear_input_button = tk.Button(input_data_frame, text="Clear input", command=self.clear_input, font=("Arial", 12))
        clear_input_button.pack(side=tk.RIGHT, padx=5)

        # Text area showing buffered rows.
        self.input_data_text = scrolledtext.ScrolledText(self.root, height=5, width=80, font=("Arial", 12))
        self.input_data_text.pack(pady=5, padx=10, fill=tk.X)

        # Action buttons.
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=5, padx=10, fill=tk.X)

        summarize_button = tk.Button(button_frame, text="Summarize", command=self.summarize_accounts, font=("Arial", 12))
        summarize_button.pack(side=tk.LEFT, padx=5)

        clear_button = tk.Button(button_frame, text="Clear totals", command=self.clear_accounts, font=("Arial", 12))
        clear_button.pack(side=tk.LEFT, padx=5)

        # Result area header.
        result_label = tk.Label(self.root, text="Summary:", font=("Arial", 12))
        result_label.pack(pady=(10, 5), padx=10, anchor="w")

        # Text area for results.
        self.result_text = scrolledtext.ScrolledText(self.root, height=15, width=80, font=("Arial", 12))
        self.result_text.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)

        # Export button.
        export_button = tk.Button(self.root, text="Export Results", command=self.export_results, font=("Arial", 12))
        export_button.pack(pady=5, padx=10)

        # Status bar.
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_label = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Arial", 10),
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
        )
        status_label.pack(side=tk.BOTTOM, fill=tk.X)

    def add_row(self):
        '''Add a pending row from the input fields.'''
        ids = self.id_entry.get().strip()
        amount_str = self.amount_entry.get().strip()

        if not ids or not amount_str:
            messagebox.showwarning("Missing input", "Please enter IDs and amount.")
            return

        try:
            amount = int(amount_str)
        except ValueError:
            messagebox.showwarning("Invalid amount", "Amount must be an integer.")
            return

        # Split comma-separated IDs and remove empty entries.
        id_list = [id_item.strip() for id_item in ids.split(",") if id_item.strip()]
        if not id_list:
            messagebox.showwarning("Missing IDs", "Please enter at least one ID.")
            return

        self.current_data.append((id_list, amount))

        # Refresh the pending list display.
        self.update_input_data_display()

        # Clear entry fields for the next row.
        self.id_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)

        self.status_var.set(f"Added: {', '.join(id_list)} => {amount}")

    def update_input_data_display(self):
        '''Refresh the pending rows text box.'''
        self.input_data_text.delete("1.0", tk.END)

        for i, (id_list, amount) in enumerate(self.current_data):
            ids_str = ", ".join(id_list)
            self.input_data_text.insert(
                tk.END, f"{i + 1}. {ids_str} => {amount}\n"
            )

    def clear_input(self):
        '''Clear pending rows without touching totals.'''
        self.current_data = []
        self.update_input_data_display()
        self.status_var.set("Input cleared")

    def summarize_accounts(self):
        '''Aggregate pending rows into the total table.'''
        if not self.current_data:
            messagebox.showwarning("No data", "Add rows before summarizing.")
            return

        # Accumulate amounts per ID.
        for id_list, amount in self.current_data:
            for id_item in id_list:
                id_item = id_item.strip()
                if not id_item:
                    continue

                if id_item in self.accounts:
                    self.accounts[id_item] += amount
                else:
                    self.accounts[id_item] = amount

        # Clear pending rows and refresh the UI.
        self.current_data = []
        self.update_input_data_display()

        # Update the summary panel.
        self.update_result()
        self.status_var.set("Summary updated")

    def update_result(self):
        '''Render the sorted account totals into the result box.'''
        self.result_text.delete("1.0", tk.END)

        # Sort the accounts by ID for readability.
        sorted_accounts = dict(sorted(self.accounts.items(), key=lambda x: x[0]))

        for id_item, amount in sorted_accounts.items():
            self.result_text.insert(tk.END, f"{id_item}: {amount}\n")

        total = sum(sorted_accounts.values())
        self.result_text.insert(tk.END, f"\nTotal: {total}\n")

    def clear_accounts(self):
        '''Reset all accumulated totals.'''
        self.accounts = {}
        self.update_result()
        self.status_var.set("Totals cleared")

    def export_results(self):
        '''Export the summary to a text file.'''
        try:
            with open("account_summary.txt", "w", encoding="utf-8") as f:
                # Reuse the same sorted ordering as the UI.
                sorted_accounts = dict(sorted(self.accounts.items(), key=lambda x: x[0]))

                for id_item, amount in sorted_accounts.items():
                    f.write(f"{id_item}: {amount}\n")

                total = sum(sorted_accounts.values())
                f.write(f"\nTotal: {total}\n")

            self.status_var.set("Saved to account_summary.txt")
        except Exception as e:
            self.status_var.set(f"Export error: {str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AccountSummaryApp(root)
    root.mainloop()
