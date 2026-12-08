
import tkinter as tk
from tkinter import ttk, messagebox

from auth_service import register_customer, register_driver


class RegistrationWindow:

    def __init__(self, parent):

        self.window = tk.Toplevel(parent)
        self.window.title("Taxi Booking System - Registration")
        self.window.geometry("700x750")
        self.window.minsize(600, 600)
        self.window.configure(bg="#111318")

        # Window heading
        tk.Label(
            self.window,
            text="CREATE YOUR ACCOUNT",
            bg="#111318",
            fg="#FFC400",
            font=("Arial", 24, "bold")
        ).pack(pady=(20, 8))

        tk.Label(
            self.window,
            text="Join us and make every journey easier.",
            bg="#111318",
            fg="#B8BBC4",
            font=("Arial", 11)
        ).pack(pady=(0, 15))

        # Notebook styling
        style = ttk.Style()

        style.configure(
            "TNotebook",
            background="#111318",
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            font=("Arial", 11, "bold"),
            padding=[20, 10]
        )

        notebook = ttk.Notebook(self.window)

        notebook.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        # Registration tabs
        customer_tab = tk.Frame(
            notebook,
            bg="#1C2029"
        )

        driver_tab = tk.Frame(
            notebook,
            bg="#1C2029"
        )

        notebook.add(
            customer_tab,
            text="CUSTOMER"
        )

        notebook.add(
            driver_tab,
            text="DRIVER"
        )

        # Create scrollable forms
        customer_form = self.create_scrollable_tab(
            customer_tab
        )

        driver_form = self.create_scrollable_tab(
            driver_tab
        )

        self.create_customer_form(customer_form)
        self.create_driver_form(driver_form)

        # Footer
        tk.Label(
            self.window,
            text="TAXI BOOKING SYSTEM",
            bg="#111318",
            fg="#777D89",
            font=("Arial", 9, "bold")
        ).pack(pady=10)

    # ---------------------------------------
    # SCROLLABLE REGISTRATION TAB
    # ---------------------------------------

    def create_scrollable_tab(self, parent):

        container = tk.Frame(
            parent,
            bg="#1C2029"
        )

        container.pack(
            fill="both",
            expand=True
        )

        canvas = tk.Canvas(
            container,
            bg="#1C2029",
            highlightthickness=0
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        form_frame = tk.Frame(
            canvas,
            bg="#1C2029"
        )

        window_id = canvas.create_window(
            (0, 0),
            window=form_frame,
            anchor="nw"
        )

        def update_scroll_region(event):

            canvas.configure(
                scrollregion=canvas.bbox("all")
            )

        def update_frame_width(event):

            canvas.itemconfigure(
                window_id,
                width=event.width
            )

        form_frame.bind(
            "<Configure>",
            update_scroll_region
        )

        canvas.bind(
            "<Configure>",
            update_frame_width
        )

        # Enable mouse wheel scrolling while
        # the pointer is over this tab's canvas.
        def enable_scrolling(event):

            canvas.bind_all(
                "<MouseWheel>",
                scroll_with_mouse
            )

        def disable_scrolling(event):

            canvas.unbind_all("<MouseWheel>")

        def scroll_with_mouse(event):

            canvas.yview_scroll(
                int(-event.delta / 40),
                "units"
            )

        canvas.bind(
            "<Enter>",
            enable_scrolling
        )

        canvas.bind(
            "<Leave>",
            disable_scrolling
        )

        return form_frame

    # ---------------------------------------
    # FIELD WITH RED STAR AND INSTRUCTION
    # ---------------------------------------

    def create_field(
        self,
        parent,
        label_text,
        instruction,
        show=None
    ):

        # Label container
        label_frame = tk.Frame(
            parent,
            bg="#1C2029"
        )

        label_frame.pack(
            anchor="w",
            padx=35,
            pady=(13, 0)
        )

        # Field label
        tk.Label(
            label_frame,
            text=label_text,
            bg="#1C2029",
            fg="#FFC400",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        # Red compulsory star
        tk.Label(
            label_frame,
            text=" *",
            bg="#1C2029",
            fg="#FF4545",
            font=("Arial", 12, "bold")
        ).pack(side="left")

        # Instruction beside the field
        tk.Label(
            parent,
            text=instruction,
            bg="#1C2029",
            fg="#AEB4C0",
            font=("Arial", 9),
            anchor="w",
            justify="left",
            wraplength=560
        ).pack(
            anchor="w",
            padx=35,
            pady=(3, 5)
        )

        # Input box
        entry = tk.Entry(
            parent,
            font=("Arial", 12),
            bg="#292E39",
            fg="white",
            insertbackground="white",
            relief="flat",
            bd=0,
            show=show
        )

        entry.pack(
            fill="x",
            padx=35,
            ipady=9
        )

        return entry

    # ---------------------------------------
    # COMPULSORY FIELDS NOTE
    # ---------------------------------------

    def create_required_note(self, parent):

        tk.Label(
            parent,
            text="* All fields are compulsory",
            bg="#1C2029",
            fg="#FF4545",
            font=("Arial", 9, "italic")
        ).pack(pady=8)

    # ---------------------------------------
    # REGISTRATION BUTTON
    # ---------------------------------------

    def create_button(self, parent, text, command):

        tk.Button(
            parent,
            text=text,
            command=command,
            bg="#FFC400",
            fg="#111318",
            activebackground="#E5AD00",
            activeforeground="#111318",
            font=("Arial", 12, "bold"),
            relief="flat",
            cursor="hand2",
            bd=0
        ).pack(
            fill="x",
            padx=35,
            pady=25,
            ipady=10
        )

    # ---------------------------------------
    # CUSTOMER REGISTRATION FORM
    # ---------------------------------------

    def create_customer_form(self, parent):

        tk.Label(
            parent,
            text="Customer Registration",
            bg="#1C2029",
            fg="white",
            font=("Arial", 17, "bold")
        ).pack(pady=(20, 5))

        tk.Label(
            parent,
            text="Create an account to book your taxi.",
            bg="#1C2029",
            fg="#B8BBC4",
            font=("Arial", 10)
        ).pack(pady=(0, 5))

        self.create_required_note(parent)

        # Full name
        self.customer_name = self.create_field(
            parent,
            "FULL NAME",
            "Enter your full legal name as shown on your official ID."
        )

        # Email
        self.customer_email = self.create_field(
            parent,
            "EMAIL ADDRESS",
            "Enter a valid email address that you can access."
        )

        # Phone
        self.customer_phone = self.create_field(
            parent,
            "PHONE NUMBER",
            "Enter your active contact number."
        )

        # Password
        self.customer_password = self.create_field(
            parent,
            "PASSWORD",
            "Create a password containing at least 8 characters.",
            show="*"
        )

        # Confirm password
        self.customer_confirm = self.create_field(
            parent,
            "CONFIRM PASSWORD",
            "Enter the same password again to confirm it.",
            show="*"
        )

        self.create_button(
            parent,
            "CREATE CUSTOMER ACCOUNT",
            self.register_customer_account
        )

    # ---------------------------------------
    # DRIVER REGISTRATION FORM
    # ---------------------------------------

    def create_driver_form(self, parent):

        tk.Label(
            parent,
            text="Driver Registration",
            bg="#1C2029",
            fg="white",
            font=("Arial", 17, "bold")
        ).pack(pady=(15, 5))

        tk.Label(
            parent,
            text="Submit your details for administrator approval.",
            bg="#1C2029",
            fg="#B8BBC4",
            font=("Arial", 10)
        ).pack(pady=(0, 3))

        self.create_required_note(parent)

        # Full name
        self.driver_name = self.create_field(
            parent,
            "FULL NAME",
            "Enter your full legal name as shown on your official documents."
        )

        # Email
        self.driver_email = self.create_field(
            parent,
            "EMAIL ADDRESS",
            "Enter a valid email address that you can access."
        )

        # Phone
        self.driver_phone = self.create_field(
            parent,
            "PHONE NUMBER",
            "Enter your active contact number."
        )

        # VIN
        self.driver_vin = self.create_field(
            parent,
            "VEHICLE IDENTIFICATION NUMBER (VIN)",
            "Enter your vehicle's 17-character VIN. Find it on your vehicle or vehicle documents. It is different from your number plate."
        )

        # License plate
        self.driver_plate = self.create_field(
            parent,
            "VEHICLE LICENSE PLATE NUMBER",
            "Enter your vehicle's registered number plate."
        )

        # Password
        self.driver_password = self.create_field(
            parent,
            "PASSWORD",
            "Create a password containing at least 8 characters.",
            show="*"
        )

        # Confirm password
        self.driver_confirm = self.create_field(
            parent,
            "CONFIRM PASSWORD",
            "Enter the same password again to confirm it.",
            show="*"
        )

        self.create_button(
            parent,
            "SUBMIT DRIVER APPLICATION",
            self.register_driver_account
        )

    # ---------------------------------------
    # COMMON FORM VALIDATION
    # ---------------------------------------

    def validate_details(
        self,
        name,
        email,
        phone,
        password,
        confirm
    ):

        if not all([
            name,
            email,
            phone,
            password,
            confirm
        ]):

            messagebox.showwarning(
                "Missing Information",
                "Please complete all required fields.",
                parent=self.window
            )

            return False

        if "@" not in email or "." not in email.split("@")[-1]:

            messagebox.showwarning(
                "Invalid Email",
                "Please enter a valid email address.",
                parent=self.window
            )

            return False

        if len(password) < 8:

            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 8 characters.",
                parent=self.window
            )

            return False

        if password != confirm:

            messagebox.showwarning(
                "Password Mismatch",
                "The passwords do not match.",
                parent=self.window
            )

            return False

        return True

    # ---------------------------------------
    # CUSTOMER REGISTRATION
    # ---------------------------------------

    def register_customer_account(self):

        name = self.customer_name.get().strip()
        email = self.customer_email.get().strip()
        phone = self.customer_phone.get().strip()
        password = self.customer_password.get()
        confirm = self.customer_confirm.get()

        if not self.validate_details(
            name,
            email,
            phone,
            password,
            confirm
        ):
            return

        success, message = register_customer(
            name,
            email,
            phone,
            password
        )

        if success:

            messagebox.showinfo(
                "Registration Successful",
                "Your customer account has been created.\n\n"
                "You can now log in.",
                parent=self.window
            )

            self.window.destroy()

        else:

            messagebox.showerror(
                "Registration Failed",
                message,
                parent=self.window
            )

    # ---------------------------------------
    # DRIVER REGISTRATION
    # ---------------------------------------

    def register_driver_account(self):

        name = self.driver_name.get().strip()
        email = self.driver_email.get().strip()
        phone = self.driver_phone.get().strip()

        vin = self.driver_vin.get().strip().upper()
        plate = self.driver_plate.get().strip().upper()

        password = self.driver_password.get()
        confirm = self.driver_confirm.get()

        if not self.validate_details(
            name,
            email,
            phone,
            password,
            confirm
        ):
            return

        # VIN must contain exactly 17 characters
        if len(vin) != 17 or not vin.isalnum():

            messagebox.showwarning(
                "Invalid VIN",
                "VIN must contain exactly 17 letters and numbers.",
                parent=self.window
            )

            return

        # VIN cannot contain I, O or Q
        if any(letter in vin for letter in "IOQ"):

            messagebox.showwarning(
                "Invalid VIN",
                "VIN cannot contain the letters I, O or Q.",
                parent=self.window
            )

            return

        # Check license plate
        if not plate:

            messagebox.showwarning(
                "Missing License Plate",
                "Please enter your vehicle license plate number.",
                parent=self.window
            )

            return

        success, message = register_driver(
            name,
            email,
            phone,
            password,
            vin,
            plate
        )

        if success:

            messagebox.showinfo(
                "Application Submitted",
                "Your driver application has been submitted.\n\n"
                "Your account is waiting for administrator approval.\n"
                "You can log in after approval.",
                parent=self.window
            )

            self.window.destroy()

        else:

            messagebox.showerror(
                "Registration Failed",
                message,
                parent=self.window
            )
