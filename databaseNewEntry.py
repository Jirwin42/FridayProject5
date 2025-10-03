import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re
from datetime import datetime
#Created by Gemini

# --- Main Application Class ---
class CustomerApp:
    def __init__(self, root):
        """
        Initializes the main application window, widgets, and layout.
        """
        self.root = root
        self.root.title("Customer Data Entry")
        self.root.geometry("450x400")
        self.root.columnconfigure(0, weight=1)

        # --- Style Configuration ---
        style = ttk.Style(self.root)
        style.configure('TLabel', font=('Helvetica', 11))
        style.configure('TEntry', font=('Helvetica', 11))
        style.configure('TButton', font=('Helvetica', 11, 'bold'))
        style.configure('TCombobox', font=('Helvetica', 11))

        # --- Main Frame ---
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(1, weight=1)

        # --- Input Fields and Labels ---
        # A dictionary to hold the label text and the created widget
        self.widgets = {}

        # Define the fields to be created
        fields = {
            "Name": "TEntry",
            "Birthday (MM-DD-YYYY)": "TEntry",
            "Email": "TEntry",
            "Phone Number (XXX-XXX-XXXX)": "TEntry",
            "Address": "TEntry",
            "Preferred contact method": "TCombobox"
        }

        # Create and place labels and entry widgets in a loop
        for i, (label_text, widget_type) in enumerate(fields.items()):
            label = ttk.Label(main_frame, text=label_text)
            label.grid(row=i, column=0, sticky=tk.W, pady=5, padx=5)

            if widget_type == "TEntry":
                widget = ttk.Entry(main_frame)
            elif widget_type == "TCombobox":
                widget = ttk.Combobox(
                    main_frame,
                    values=["Email", "Phone", "Mail"],
                    state="readonly" # Prevents user from typing custom values
                )
                widget.set("Email") # Set a default value

            widget.grid(row=i, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
            # We use the original label text as the key for easier access later
            self.widgets[label_text.split(" ")[0]] = widget


        # --- Submit Button ---
        submit_button = ttk.Button(main_frame, text="Submit", command=self.submit_data)
        submit_button.grid(row=len(fields), column=0, columnspan=2, pady=20)


    def validate_inputs(self, data):
        """
        Validates the user-entered data.
        Returns True if valid, False otherwise.
        """
        # 1. Check for empty fields
        for key, value in data.items():
            if not value:
                messagebox.showerror("Validation Error", f"The '{key}' field cannot be empty.")
                return False

        # 2. Validate Email Format
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, data["Email"]):
            messagebox.showerror("Validation Error", "Please enter a valid email address.")
            return False

        # 3. Validate Birthday Format
        try:
            datetime.strptime(data["Birthday"], '%m-%d-%Y')
        except ValueError:
            messagebox.showerror("Validation Error", "Please use the MM-DD-YYYY format for the birthday.")
            return False

        # 4. Validate Phone Number Format
        phone_regex = r'^\d{3}-\d{3}-\d{4}$'
        if not re.match(phone_regex, data["Phone"]):
            messagebox.showerror("Validation Error", "Please use the XXX-XXX-XXXX format for the phone number.")
            return False

        return True

    def clear_fields(self):
        """
        Clears all the input fields after successful submission.
        """
        for widget in self.widgets.values():
            if isinstance(widget, ttk.Entry):
                widget.delete(0, tk.END)
            elif isinstance(widget, ttk.Combobox):
                widget.set("Email") # Reset to default


    def submit_data(self):
        """
        Handles data validation, database insertion, and clearing fields.
        """
        # Get data from widgets
        data = {key: widget.get() for key, widget in self.widgets.items()}

        # Validate the inputs
        if not self.validate_inputs(data):
            return # Stop execution if validation fails

        # --- Database Insertion ---
        try:
            conn = sqlite3.connect('customers.db')
            cursor = conn.cursor()

            insert_query = """
            INSERT INTO Customer (Name, Birthday, Email, PhoneNumber, Address, PreferredContact)
            VALUES (?, ?, ?, ?, ?, ?);
            """

            # The order of values must match the columns in the query
            cursor.execute(insert_query, (
                data["Name"],
                data["Birthday"],
                data["Email"],
                data["Phone"],
                data["Address"],
                data["Preferred"] # "Preferred contact method" -> key "Preferred"
            ))

            conn.commit()
            messagebox.showinfo("Success", "Customer data has been saved successfully.")
            # Fields are now cleared only on success
            self.clear_fields()

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"An error occurred: {e}")

        finally:
            if conn:
                conn.close()
            # Clear fields call has been moved


# --- Application Entry Point ---
if __name__ == "__main__":
    root = tk.Tk()
    app = CustomerApp(root)
    root.mainloop()


