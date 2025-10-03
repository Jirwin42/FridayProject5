import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
# Created by Gemmni

class CustomerViewerApp:
    def __init__(self, root):
        """
        Initializes the main application window and layout.
        """
        self.root = root
        self.root.title("Customer Database Viewer")
        self.root.geometry("800x600")
        self.root.columnconfigure(0, weight=2) # Warehouse panel
        self.root.columnconfigure(1, weight=1) # Details panel
        self.root.rowconfigure(0, weight=1)

        self.customers = []
        self.warehouse_buttons = []
        self.current_selection = (0, 0) # (row, col)
        self.grid_columns = 5 # Number of "boxes" per row

        # --- Style Configuration ---
        style = ttk.Style(self.root)
        style.configure('TLabel', font=('Helvetica', 11))
        style.configure('TEntry', font=('Helvetica', 11))
        style.configure('TButton', font=('Helvetica', 10), padding=10)
        style.configure('Header.TLabel', font=('Helvetica', 14, 'bold'))

        # --- Layout Frames ---
        # Warehouse Frame (Left)
        warehouse_frame = ttk.Frame(self.root, padding="10")
        warehouse_frame.grid(row=0, column=0, sticky="nsew")
        warehouse_frame.rowconfigure(1, weight=1)
        warehouse_frame.columnconfigure(0, weight=1)

        # Details Frame (Right)
        details_frame = ttk.Frame(self.root, padding="20", relief="groove")
        details_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        # --- Warehouse Widgets ---
        ttk.Label(warehouse_frame, text="Customers in Database", style='Header.TLabel').grid(row=0, column=0, pady=(0, 10))
        self.canvas_frame = ttk.Frame(warehouse_frame)
        self.canvas_frame.grid(row=1, column=0, sticky="nsew")
        self.canvas_frame.columnconfigure(0, weight=1)

        # Add Delete Button
        delete_button = ttk.Button(warehouse_frame, text="Delete Selected Customer", command=self.delete_selected_customer)
        delete_button.grid(row=2, column=0, pady=(10, 0), sticky="ew")

        # --- Details Widgets ---
        self.detail_widgets = {}
        fields = ["ID", "Name", "Birthday", "Email", "Phone Number", "Address", "Preferred contact"]

        ttk.Label(details_frame, text="Customer Details", style='Header.TLabel').pack(pady=(0, 20))

        for i, field in enumerate(fields):
            row_frame = ttk.Frame(details_frame)
            row_frame.pack(fill="x", pady=4)
            
            label = ttk.Label(row_frame, text=f"{field}:", width=20)
            label.pack(side="left")

            entry = ttk.Entry(row_frame, state="readonly", font=('Helvetica', 11))
            entry.pack(side="left", expand=True, fill="x")
            self.detail_widgets[field] = entry

        # --- Data Loading and Event Binding ---
        self.load_customers_from_db()
        self.populate_warehouse()

        # Bind arrow keys for navigation
        self.root.bind("<KeyPress-Up>", self.handle_key_nav)
        self.root.bind("<KeyPress-Down>", self.handle_key_nav)
        self.root.bind("<KeyPress-Left>", self.handle_key_nav)
        self.root.bind("<KeyPress-Right>", self.handle_key_nav)
        
        # Select the first customer by default if any exist
        if self.warehouse_buttons:
            self.warehouse_buttons[0][0].focus_set()
            self.warehouse_buttons[0][0].invoke()


    def load_customers_from_db(self):
        """Connects to the database and fetches all customer records."""
        try:
            conn = sqlite3.connect('customers.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, Name, Birthday, Email, PhoneNumber, Address, PreferredContact FROM Customer")
            self.customers = cursor.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to load data: {e}")
            self.customers = []
        finally:
            if conn:
                conn.close()

    def populate_warehouse(self):
        """Creates a grid of buttons representing each customer."""
        row, col = 0, 0
        current_row_buttons = []
        for i, customer in enumerate(self.customers):
            customer_id = customer[0]
            customer_name = customer[1]
            
            # Use a lambda to capture the correct customer data for the command
            button = ttk.Button(
                self.canvas_frame,
                text=f"ID: {customer_id}\n{customer_name}",
                command=lambda cust=customer: self.display_details(cust)
            )
            button.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)
            self.canvas_frame.columnconfigure(col, weight=1)
            current_row_buttons.append(button)
            
            col += 1
            if col >= self.grid_columns:
                self.warehouse_buttons.append(current_row_buttons)
                current_row_buttons = []
                col = 0
                row += 1
        
        # Add the last partial row if it exists
        if current_row_buttons:
            self.warehouse_buttons.append(current_row_buttons)


    def display_details(self, customer_data):
        """Updates the read-only fields with the selected customer's data."""
        (cust_id, name, bday, email, phone, addr, preferred) = customer_data
        
        details = {
            "ID": cust_id, "Name": name, "Birthday": bday, "Email": email,
            "Phone Number": phone, "Address": addr, "Preferred contact": preferred
        }

        for field, widget in self.detail_widgets.items():
            widget.config(state="normal")
            widget.delete(0, tk.END)
            widget.insert(0, details.get(field, ""))
            widget.config(state="readonly")

        # Find the button to update selection state
        for r, row_buttons in enumerate(self.warehouse_buttons):
            for c, button in enumerate(row_buttons):
                if button.cget('text').startswith(f"ID: {cust_id}"):
                    self.current_selection = (r, c)
                    return

    def handle_key_nav(self, event):
        """Handles navigation between customer 'boxes' using arrow keys."""
        if not self.warehouse_buttons:
            return

        row, col = self.current_selection
        
        if event.keysym == "Up":
            row = max(0, row - 1)
        elif event.keysym == "Down":
            row = min(len(self.warehouse_buttons) - 1, row + 1)
        elif event.keysym == "Left":
            col = max(0, col - 1)
        elif event.keysym == "Right":
            col = min(len(self.warehouse_buttons[row]) - 1, col + 1)
        
        # Ensure the column is valid for the new row
        if col >= len(self.warehouse_buttons[row]):
            col = len(self.warehouse_buttons[row]) - 1
            
        self.current_selection = (row, col)
        
        # Set focus to the new button and invoke its command
        new_button = self.warehouse_buttons[row][col]
        new_button.focus_set()
        new_button.invoke()

    def delete_selected_customer(self):
        """Deletes the currently selected customer after confirmation."""
        if not self.customers or not self.warehouse_buttons:
            messagebox.showwarning("No Selection", "There are no customers to delete.")
            return

        # Calculate the index of the selected customer
        row, col = self.current_selection
        index = row * self.grid_columns + col
        
        # Ensure index is valid
        if index >= len(self.customers):
            messagebox.showerror("Error", "Could not find the selected customer.")
            return
            
        selected_customer = self.customers[index]
        customer_id = selected_customer[0]
        customer_name = selected_customer[1]

        # Confirmation dialog
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to permanently delete '{customer_name}' (ID: {customer_id})?"
        )

        if confirm:
            try:
                conn = sqlite3.connect('customers.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Customer WHERE id = ?", (customer_id,))
                conn.commit()
                messagebox.showinfo("Success", f"Customer '{customer_name}' has been deleted.")
                self.refresh_customer_view()
            except sqlite3.Error as e:
                messagebox.showerror("Database Error", f"Failed to delete customer: {e}")
            finally:
                if conn:
                    conn.close()

    def refresh_customer_view(self):
        """Clears and reloads the customer warehouse view from the database."""
        # Clear existing buttons
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        
        # Clear details panel
        for field, widget in self.detail_widgets.items():
            widget.config(state="normal")
            widget.delete(0, tk.END)
            widget.config(state="readonly")

        # Reset internal lists and selection
        self.customers = []
        self.warehouse_buttons = []
        self.current_selection = (0, 0)

        # Reload data and repopulate UI
        self.load_customers_from_db()
        self.populate_warehouse()

        # Select the first customer by default if any exist
        if self.warehouse_buttons:
            self.warehouse_buttons[0][0].focus_set()
            self.warehouse_buttons[0][0].invoke()


if __name__ == "__main__":
    root = tk.Tk()
    app = CustomerViewerApp(root)
    root.mainloop()

