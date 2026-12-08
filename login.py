
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageOps
from auth_service import login_user
import os


class LoginWindow:

    def __init__(self, root):

        self.root = root

        self.root.title("Taxi Booking System - Login")
        self.root.geometry("1150x680")
        self.root.minsize(1000, 600)
        self.root.configure(bg="#111318")

        self.dashboard = None

        # Main window layout
        main_frame = tk.Frame(root, bg="#111318")
        main_frame.pack(fill="both", expand=True)

        # LEFT SIDE - TAXI IMAGE

        left_frame = tk.Frame(
            main_frame,
            bg="#17263A",
            width=650
        )

        left_frame.pack(
            side="left",
            fill="both",
            expand=True
        )

        left_frame.pack_propagate(False)

        image_path = os.path.join(
            os.path.dirname(__file__),
            "taxi_city.png"
        )

        original_image = Image.open(image_path)

        resized_image = ImageOps.fit(
            original_image,
            (650, 680),
            method=Image.Resampling.LANCZOS,
            centering=(0.25, 0.5)
        )

        self.photo = ImageTk.PhotoImage(resized_image)

        image_canvas = tk.Canvas(
            left_frame,
            width=650,
            height=680,
            highlightthickness=0
        )

        image_canvas.pack(fill="both", expand=True)

        image_canvas.create_image(
            0, 0,
            image=self.photo,
            anchor="nw"
        )

        image_canvas.create_rectangle(
            0, 0, 650, 220,
            fill="#101827",
            stipple="gray50",
            outline=""
        )

        image_canvas.create_text(
            40, 65,
            text="TAXI",
            fill="#FFC400",
            font=("Arial", 42, "bold"),
            anchor="w"
        )

        image_canvas.create_text(
            40, 115,
            text="BOOKING SYSTEM",
            fill="white",
            font=("Arial", 25, "bold"),
            anchor="w"
        )

        image_canvas.create_text(
            40, 170,
            text="Your journey, our priority.",
            fill="white",
            font=("Arial", 17, "italic"),
            anchor="w"
        )

        # RIGHT SIDE - LOGIN FORM

        right_frame = tk.Frame(
            main_frame,
            bg="#111318",
            width=500,
            padx=55,
            pady=40
        )

        right_frame.pack(
            side="right",
            fill="both"
        )

        right_frame.pack_propagate(False)

        tk.Label(
            right_frame,
            text="Welcome Back",
            bg="#111318",
            fg="white",
            font=("Arial", 30, "bold")
        ).pack(pady=(65, 8))

        tk.Label(
            right_frame,
            text="Sign in to your account",
            bg="#111318",
            fg="#B8BBC4",
            font=("Arial", 13)
        ).pack(pady=(0, 35))

        tk.Frame(
            right_frame,
            bg="#FFC400",
            height=3
        ).pack(fill="x", pady=(0, 35))

        # EMAIL FIELD

        tk.Label(
            right_frame,
            text="EMAIL ADDRESS",
            bg="#111318",
            fg="#FFC400",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(0, 8))

        self.email_entry = tk.Entry(
            right_frame,
            font=("Arial", 13),
            bg="#252932",
            fg="white",
            insertbackground="white",
            relief="flat",
            bd=0
        )

        self.email_entry.pack(
            fill="x",
            ipady=13,
            pady=(0, 25)
        )

        # PASSWORD FIELD

        tk.Label(
            right_frame,
            text="PASSWORD",
            bg="#111318",
            fg="#FFC400",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(0, 8))

        password_frame = tk.Frame(
            right_frame,
            bg="#252932"
        )

        password_frame.pack(
            fill="x",
            pady=(0, 30)
        )

        self.password_entry = tk.Entry(
            password_frame,
            font=("Arial", 13),
            bg="#252932",
            fg="white",
            insertbackground="white",
            show="*",
            relief="flat",
            bd=0
        )

        self.password_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=13,
            padx=(10, 5)
        )

        self.show_password = False

        self.toggle_password_button = tk.Button(
            password_frame,
            text="SHOW",
            command=self.toggle_password,
            bg="#252932",
            fg="#FFC400",
            activebackground="#252932",
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Arial", 9, "bold")
        )

        self.toggle_password_button.pack(
            side="right",
            padx=10
        )

        # LOGIN BUTTON

        login_button = tk.Button(
            right_frame,
            text="LOGIN",
            command=self.login,
            bg="#FFC400",
            fg="#111318",
            activebackground="#E5AD00",
            activeforeground="#111318",
            font=("Arial", 15, "bold"),
            relief="flat",
            cursor="hand2",
            bd=0
        )

        login_button.pack(
            fill="x",
            ipady=13
        )

        # REGISTRATION SECTION

        tk.Label(
            right_frame,
            text="Don't have an account?",
            bg="#111318",
            fg="#B8BBC4",
            font=("Arial", 11)
        ).pack(pady=(35, 5))

        register_label = tk.Label(
            right_frame,
            text="REGISTER HERE",
            bg="#111318",
            fg="#FFC400",
            font=("Arial", 12, "bold"),
            cursor="hand2"
        )

        register_label.pack()

        register_label.bind(
            "<Button-1>",
            lambda event: self.open_registration()
        )

        # FOOTER

        tk.Label(
            right_frame,
            text="CUSTOMER  |  DRIVER  |  ADMINISTRATOR",
            bg="#111318",
            fg="#777D89",
            font=("Arial", 9)
        ).pack(side="bottom", pady=15)

        self.root.bind(
            "<Return>",
            lambda event: self.login()
        )

    # SHOW / HIDE PASSWORD

    def toggle_password(self):

        if self.show_password:

            self.password_entry.config(show="*")
            self.toggle_password_button.config(text="SHOW")
            self.show_password = False

        else:

            self.password_entry.config(show="")
            self.toggle_password_button.config(text="HIDE")
            self.show_password = True

    # LOGIN FUNCTION

    def login(self):

        email = self.email_entry.get().strip()
        password = self.password_entry.get()

        if not email or not password:

            messagebox.showwarning(
                "Missing Information",
                "Please enter your email and password.",
                parent=self.root
            )

            return

        success, message, user = login_user(
            email,
            password
        )

        if not success:

            messagebox.showerror(
                "Login Failed",
                message,
                parent=self.root
            )

            return

        role = user.get("role")

        # CUSTOMER LOGIN

        if role == "Customer":

            from customer_dashboard import CustomerDashboard

            self.root.withdraw()

            try:

                messagebox.showinfo(
                    "Login Successful",
                    message,
                    parent=self.root
                )

                self.dashboard = CustomerDashboard(
                    self.root,
                    user,
                    self.logout
                )

            except Exception as error:

                self.root.deiconify()

                messagebox.showerror(
                    "Dashboard Error",
                    str(error),
                    parent=self.root
                )

        # DRIVER LOGIN

        elif role == "Driver":

            from driver_dashboard import DriverDashboard

            self.root.withdraw()

            try:

                messagebox.showinfo(
                    "Login Successful",
                    message,
                    parent=self.root
                )

                self.dashboard = DriverDashboard(
                    self.root,
                    user,
                    self.logout
                )

            except Exception as error:

                self.root.deiconify()

                messagebox.showerror(
                    "Dashboard Error",
                    str(error),
                    parent=self.root
                )

        # ADMINISTRATOR LOGIN

        elif role == "Administrator":

            from admin_dashboard import AdminDashboard

            self.root.withdraw()

            try:

                messagebox.showinfo(
                    "Login Successful",
                    message,
                    parent=self.root
                )

                self.dashboard = AdminDashboard(
                    self.root,
                    user,
                    self.logout
                )

            except Exception as error:

                self.root.deiconify()

                messagebox.showerror(
                    "Dashboard Error",
                    str(error),
                    parent=self.root
                )

        else:

            messagebox.showerror(
                "Account Error",
                "Your account has an unrecognised role.",
                parent=self.root
            )

    # LOGOUT FUNCTION

    def logout(self):

        self.root.deiconify()

        self.email_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)

        self.email_entry.focus_set()

        self.dashboard = None

    # REGISTRATION WINDOW

    def open_registration(self):

        from register import RegistrationWindow

        RegistrationWindow(self.root)


if __name__ == "__main__":

    root = tk.Tk()

    app = LoginWindow(root)

    root.mainloop()
