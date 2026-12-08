
import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection
from datetime import datetime, timedelta


class AdminDashboard:

    BUTTON_BG = "#FFE699"
    BUTTON_FG = "#252525"
    BUTTON_ACTIVE_BG = "#F5C542"

    BG = "#111318"
    SIDEBAR_BG = "#191C24"
    HEADER_BG = "#252A35"
    TABLE_BG = "#20232B"
    YELLOW = "#F5C542"
    TEXT = "#FFFFFF"
    MUTED = "#A0A4AE"

    ACTIVE_BOOKING_STATUSES = (
        "Assigned",
        "Arrived",
        "In Progress"
    )

    def __init__(self, parent, user, logout_callback):

        self.parent = parent
        self.user = user
        self.logout_callback = logout_callback

        self.window = tk.Toplevel(parent)
        self.window.title("Taxi Booking System - Administrator Dashboard")
        self.window.geometry("1350x800")
        self.window.minsize(1100, 680)
        self.window.configure(bg=self.BG)

        self.window.protocol("WM_DELETE_WINDOW", self.logout)

        self.setup_styles()
        self.create_layout()
        self.show_dashboard()

    # ==================================================
    # STYLES
    # ==================================================

    def setup_styles(self):

        style = ttk.Style(self.window)
        style.theme_use("clam")

        style.configure(
            "Admin.Treeview",
            background=self.TABLE_BG,
            foreground=self.TEXT,
            fieldbackground=self.TABLE_BG,
            rowheight=38,
            font=("Arial", 10),
            borderwidth=0
        )

        style.configure(
            "Admin.Treeview.Heading",
            background="#30343F",
            foreground=self.YELLOW,
            font=("Arial", 10, "bold"),
            relief="flat",
            padding=10
        )

        style.map(
            "Admin.Treeview",
            background=[("selected", self.YELLOW)],
            foreground=[("selected", self.BG)]
        )

        style.configure(
            "Admin.Vertical.TScrollbar",
            background="#30343F",
            troughcolor="#191C24",
            arrowcolor="white",
            borderwidth=0
        )

        style.configure(
            "Admin.Horizontal.TScrollbar",
            background="#30343F",
            troughcolor="#191C24",
            arrowcolor="white",
            borderwidth=0
        )

        style.configure(
            "Admin.TCombobox",
            fieldbackground="#252A35",
            background="#30343F",
            foreground="white"
        )

    # ==================================================
    # MAIN LAYOUT
    # ==================================================

    def create_layout(self):

        self.sidebar = tk.Frame(
            self.window,
            bg=self.SIDEBAR_BG,
            width=250
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="TAXI ADMIN",
            font=("Arial", 21, "bold"),
            fg=self.YELLOW,
            bg=self.SIDEBAR_BG
        ).pack(pady=(35, 5))

        tk.Label(
            self.sidebar,
            text="MANAGEMENT PANEL",
            font=("Arial", 9, "bold"),
            fg=self.MUTED,
            bg=self.SIDEBAR_BG
        ).pack(pady=(0, 35))

        self.create_sidebar_button("Dashboard", self.show_dashboard)
        self.create_sidebar_button(
            "Driver Applications",
            self.show_driver_applications
        )
        self.create_sidebar_button("Customers", self.show_customers)
        self.create_sidebar_button("Drivers", self.show_drivers)
        self.create_sidebar_button("Bookings", self.show_bookings)

        tk.Frame(
            self.sidebar,
            bg="#30343F",
            height=1
        ).pack(fill="x", padx=20, pady=20)

        self.create_yellow_button(
            self.sidebar,
            "Logout",
            self.logout,
            fill="x",
            padx=20,
            pady=25,
            side="bottom"
        )

        self.main_area = tk.Frame(
            self.window,
            bg=self.BG
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.header = tk.Frame(
            self.main_area,
            bg=self.HEADER_BG,
            height=80
        )

        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.page_title = tk.Label(
            self.header,
            text="Administrator Dashboard",
            font=("Arial", 19, "bold"),
            fg=self.TEXT,
            bg=self.HEADER_BG
        )

        self.page_title.pack(side="left", padx=30)

        tk.Label(
            self.header,
            text=f"Welcome, {self.user['full_name']}",
            font=("Arial", 11, "bold"),
            fg=self.YELLOW,
            bg=self.HEADER_BG
        ).pack(side="right", padx=30)

        self.content = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

    # ==================================================
    # BUTTONS
    # ==================================================

    def create_yellow_button(
        self,
        parent,
        text,
        command,
        fill=None,
        padx=8,
        pady=6,
        side="left",
        ipadx=15,
        ipady=10
    ):

        button = tk.Button(
            parent,
            text=text,
            font=("Arial", 10, "bold"),
            bg=self.BUTTON_BG,
            fg=self.BUTTON_FG,
            activebackground=self.BUTTON_ACTIVE_BG,
            activeforeground=self.BG,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=command
        )

        button.pack(
            side=side,
            fill=fill,
            padx=padx,
            pady=pady,
            ipadx=ipadx,
            ipady=ipady
        )

        return button

    def create_sidebar_button(self, text, command):

        button = tk.Button(
            self.sidebar,
            text=text,
            font=("Arial", 11, "bold"),
            bg=self.BUTTON_BG,
            fg=self.BUTTON_FG,
            activebackground=self.BUTTON_ACTIVE_BG,
            relief="flat",
            bd=0,
            anchor="w",
            cursor="hand2",
            command=command,
            padx=18
        )

        button.pack(
            fill="x",
            padx=15,
            pady=6,
            ipady=12
        )

    # ==================================================
    # COMMON HELPERS
    # ==================================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def create_table(self, parent, columns, headings, widths):

        table_frame = tk.Frame(
            parent,
            bg=self.TABLE_BG
        )

        table_frame.pack(
            fill="both",
            expand=True
        )

        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Admin.Treeview",
            selectmode="browse"
        )

        for column in columns:

            table.heading(
                column,
                text=headings[column]
            )

            table.column(
                column,
                width=widths[column],
                minwidth=75,
                anchor="center"
            )

        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            style="Admin.Vertical.TScrollbar",
            command=table.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            parent,
            orient="horizontal",
            style="Admin.Horizontal.TScrollbar",
            command=table.xview
        )

        table.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        table.pack(
            side="left",
            fill="both",
            expand=True
        )

        vertical_scrollbar.pack(
            side="right",
            fill="y"
        )

        horizontal_scrollbar.pack(fill="x")

        return table

    def clear_table(self, table):

        for item in table.get_children():
            table.delete(item)

    def database_error(self, error):

        messagebox.showerror(
            "Database Error",
            str(error),
            parent=self.window
        )

    # ==================================================
    # BOOKING CONFLICT HELPERS
    # ==================================================

    def get_booking_period(self, booking_date, booking_time, duration):

        if not booking_date or not booking_time or duration is None:
            raise ValueError(
                "The booking is missing its date, time or journey duration."
            )

        duration = float(duration)

        if duration <= 0:
            raise ValueError(
                "The booking has an invalid journey duration."
            )
        if isinstance(booking_time, timedelta):
            total_seconds = int(booking_time.total_seconds()) % 86400
            hours, remainder = divmod(total_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)

            booking_time = datetime.min.replace(
                hour=hours,
                minute=minutes,
                second=seconds
            ).time()
            

        start_time = datetime.combine(
            booking_date,
            booking_time
        )

        end_time = start_time + timedelta(minutes=duration)

        return start_time, end_time

    def find_driver_booking_conflict(
        self,
        cursor,
        driver_id,
        booking_id,
        booking_date,
        booking_time,
        duration
    ):

        new_start, new_end = self.get_booking_period(
            booking_date,
            booking_time,
            duration
        )

        # Find the driver's latest assignment for each booking.
        # Only active bookings are considered.

        cursor.execute("""
            SELECT
                b.booking_id,
                b.booking_date,
                b.booking_time,
                b.journey_duration_minutes,
                b.booking_status
            FROM bookings b
            JOIN driver_assignments da
                ON da.assignment_id = (
                    SELECT MAX(da2.assignment_id)
                    FROM driver_assignments da2
                    WHERE da2.booking_id = b.booking_id
                )
            WHERE da.driver_id = %s
            AND b.booking_id != %s
            AND b.booking_status IN (
                'Assigned',
                'Arrived',
                'In Progress'
            )
        """, (driver_id, booking_id))

        existing_bookings = cursor.fetchall()

        for existing in existing_bookings:

            existing_id = existing[0]
            existing_date = existing[1]
            existing_time = existing[2]
            existing_duration = existing[3]

            try:

                existing_start, existing_end = self.get_booking_period(
                    existing_date,
                    existing_time,
                    existing_duration
                )

            except (ValueError, TypeError):

                return (
                    True,
                    f"Booking #{existing_id} has incomplete scheduling "
                    "information. Its time conflict cannot be verified."
                )

            # Two bookings overlap when each starts before the other ends.

            if (
                new_start < existing_end
                and existing_start < new_end
            ):

                return (
                    True,
                    f"Driver already has booking #{existing_id} "
                    f"from {existing_start.strftime('%d %b %Y, %I:%M %p')} "
                    f"to {existing_end.strftime('%I:%M %p')}."
                )

        return False, None

    def driver_has_other_active_bookings(
        self,
        cursor,
        driver_id,
        exclude_booking_id=None
    ):

        query = """
            SELECT COUNT(*)
            FROM bookings b
            JOIN driver_assignments da
                ON da.assignment_id = (
                    SELECT MAX(da2.assignment_id)
                    FROM driver_assignments da2
                    WHERE da2.booking_id = b.booking_id
                )
            WHERE da.driver_id = %s
            AND b.booking_status IN (
                'Assigned',
                'Arrived',
                'In Progress'
            )
        """

        parameters = [driver_id]

        if exclude_booking_id is not None:
            query += " AND b.booking_id != %s"
            parameters.append(exclude_booking_id)

        cursor.execute(query, tuple(parameters))

        result = cursor.fetchone()

        return result[0] > 0

    # ==================================================
    # DASHBOARD STATISTICS
    # ==================================================

    def get_statistics(self):

        statistics = {
            "customers": 0,
            "drivers": 0,
            "bookings": 0,
            "pending": 0
        }

        connection = get_connection()

        if not connection:
            messagebox.showerror(
                "Database Error",
                "Could not connect to the database.",
                parent=self.window
            )
            return statistics

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'Customer'"
            )
            statistics["customers"] = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM drivers"
            )
            statistics["drivers"] = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM bookings"
            )
            statistics["bookings"] = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM drivers
                WHERE approval_status = 'Pending'
            """)

            statistics["pending"] = cursor.fetchone()[0]

        except Exception as error:
            self.database_error(error)

        finally:

            if cursor:
                cursor.close()

            connection.close()

        return statistics

    # ==================================================
    # DASHBOARD PAGE
    # ==================================================

    def show_dashboard(self):

        self.clear_content()

        self.page_title.config(
            text="Administrator Dashboard"
        )

        tk.Label(
            self.content,
            text="System Overview",
            font=("Arial", 19, "bold"),
            fg=self.TEXT,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 25))

        statistics = self.get_statistics()

        cards_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        cards_frame.pack(fill="x")

        cards = [
            ("Total Customers", statistics["customers"], "#2874A6"),
            ("Total Drivers", statistics["drivers"], "#148F77"),
            ("Total Bookings", statistics["bookings"], "#8E44AD"),
            ("Pending Applications", statistics["pending"], "#D68910")
        ]

        for title, value, color in cards:

            card = tk.Frame(
                cards_frame,
                bg=color,
                height=145
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=7
            )

            card.pack_propagate(False)

            tk.Label(
                card,
                text=title,
                font=("Arial", 10, "bold"),
                fg="white",
                bg=color
            ).pack(pady=(30, 10))

            tk.Label(
                card,
                text=str(value),
                font=("Arial", 29, "bold"),
                fg="white",
                bg=color
            ).pack()

        tk.Label(
            self.content,
            text="Administrator Responsibilities",
            font=("Arial", 17, "bold"),
            fg=self.TEXT,
            bg=self.BG
        ).pack(anchor="w", pady=(45, 18))

        responsibilities = [
            "Review and approve new driver applications.",
            "Manage registered customers and drivers.",
            "Monitor taxi bookings and their progress.",
            "Assign suitable drivers to customer bookings.",
            "Check driver availability and booking time conflicts.",
            "Monitor the overall taxi booking system."
        ]

        for item in responsibilities:

            tk.Label(
                self.content,
                text="•  " + item,
                font=("Arial", 11),
                fg="#C7CAD1",
                bg=self.BG
            ).pack(anchor="w", pady=8)

        self.create_yellow_button(
            self.content,
            "Refresh Dashboard",
            self.show_dashboard,
            side="top",
            padx=0,
            pady=25
        )

    # ==================================================
    # DRIVER APPLICATIONS
    # ==================================================

    def show_driver_applications(self):

        self.clear_content()

        self.page_title.config(text="Driver Applications")

        tk.Label(
            self.content,
            text="Driver Application Management",
            font=("Arial", 19, "bold"),
            fg=self.TEXT,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            self.content,
            text="Review driver information before approving or rejecting applications.",
            font=("Arial", 10),
            fg=self.MUTED,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 20))

        columns = (
            "driver_id", "name", "email", "phone",
            "vin", "plate", "status"
        )

        headings = {
            "driver_id": "Driver ID",
            "name": "Driver Name",
            "email": "Email",
            "phone": "Phone",
            "vin": "VIN",
            "plate": "License Plate",
            "status": "Status"
        }

        widths = {
            "driver_id": 80,
            "name": 150,
            "email": 200,
            "phone": 120,
            "vin": 155,
            "plate": 120,
            "status": 110
        }

        self.application_table = self.create_table(
            self.content,
            columns,
            headings,
            widths
        )

        tk.Label(
            self.content,
            text="Select an application and choose an action.",
            font=("Arial", 11, "bold"),
            fg=self.YELLOW,
            bg=self.BG
        ).pack(anchor="w", pady=(15, 10))

        button_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        button_frame.pack(anchor="w")

        self.create_yellow_button(
            button_frame,
            "Approve Driver",
            lambda: self.update_driver_status("Approved"),
            padx=5,
            pady=5
        )

        self.create_yellow_button(
            button_frame,
            "Reject Application",
            lambda: self.update_driver_status("Rejected"),
            padx=5,
            pady=5
        )

        self.create_yellow_button(
            button_frame,
            "Refresh Applications",
            self.load_driver_applications,
            padx=5,
            pady=5
        )

        self.load_driver_applications()

    def load_driver_applications(self):

        self.clear_table(self.application_table)

        connection = get_connection()

        if not connection:
            messagebox.showerror(
                "Connection Error",
                "Could not connect to the database.",
                parent=self.window
            )
            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    d.driver_id,
                    u.full_name,
                    u.email,
                    u.phone,
                    d.VIN,
                    d.license_plate,
                    d.approval_status
                FROM drivers d
                JOIN users u ON d.user_id = u.user_id
                WHERE d.approval_status = 'Pending'
                ORDER BY d.driver_id DESC
            """)

            applications = cursor.fetchall()

            for application in applications:
                self.application_table.insert(
                    "",
                    "end",
                    values=application
                )

            if not applications:
                messagebox.showinfo(
                    "No Applications",
                    "There are currently no pending driver applications.",
                    parent=self.window
                )

        except Exception as error:
            self.database_error(error)

        finally:

            if cursor:
                cursor.close()

            connection.close()

    def update_driver_status(self, new_status):

        selected_item = self.application_table.selection()

        if not selected_item:
            messagebox.showwarning(
                "No Driver Selected",
                "Please select a driver first.",
                parent=self.window
            )
            return

        selected_data = self.application_table.item(
            selected_item[0],
            "values"
        )

        driver_id = selected_data[0]
        driver_name = selected_data[1]

        confirm = messagebox.askyesno(
            "Confirm Decision",
            f"Are you sure you want to {new_status.lower()} "
            f"{driver_name}'s application?",
            parent=self.window
        )

        if not confirm:
            return

        connection = get_connection()

        if not connection:
            messagebox.showerror(
                "Connection Error",
                "Could not connect to the database.",
                parent=self.window
            )
            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                UPDATE drivers
                SET approval_status = %s
                WHERE driver_id = %s
                AND approval_status = 'Pending'
            """, (new_status, driver_id))

            if cursor.rowcount == 0:
                connection.rollback()
                messagebox.showwarning(
                    "Not Updated",
                    "This application is no longer pending.",
                    parent=self.window
                )
                self.load_driver_applications()
                return

            connection.commit()

            messagebox.showinfo(
                "Application Updated",
                f"{driver_name}'s application has been "
                f"{new_status.lower()} successfully.",
                parent=self.window
            )

            self.show_driver_applications()

        except Exception as error:

            connection.rollback()
            self.database_error(error)

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # CUSTOMER MANAGEMENT
    # ==================================================

    def show_customers(self):

        self.clear_content()

        self.page_title.config(text="Customer Management")

        tk.Label(
            self.content,
            text="Registered Customers",
            font=("Arial", 19, "bold"),
            fg=self.TEXT,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            self.content,
            text="View and search customers registered in the system.",
            font=("Arial", 10),
            fg=self.MUTED,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 18))

        search_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        search_frame.pack(fill="x", pady=(0, 15))

        tk.Label(
            search_frame,
            text="Search Customer:",
            font=("Arial", 10, "bold"),
            fg=self.TEXT,
            bg=self.BG
        ).pack(side="left", padx=(0, 10))

        self.customer_search_var = tk.StringVar()

        search_entry = tk.Entry(
            search_frame,
            textvariable=self.customer_search_var,
            font=("Arial", 11),
            bg=self.HEADER_BG,
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            width=32
        )

        search_entry.pack(side="left", ipady=8)
        search_entry.bind(
            "<Return>",
            lambda event: self.search_customers()
        )

        self.create_yellow_button(
            search_frame,
            "Search",
            self.search_customers,
            padx=10,
            pady=0,
            ipady=7
        )

        self.create_yellow_button(
            search_frame,
            "Show All",
            self.load_customers,
            padx=5,
            pady=0,
            ipady=7
        )

        columns = (
            "customer_id",
            "name",
            "email",
            "phone",
            "status",
            "created_at"
        )

        headings = {
            "customer_id": "Customer ID",
            "name": "Full Name",
            "email": "Email Address",
            "phone": "Phone Number",
            "status": "Account Status",
            "created_at": "Registration Date"
        }

        widths = {
            "customer_id": 100,
            "name": 180,
            "email": 230,
            "phone": 150,
            "status": 140,
            "created_at": 190
        }

        self.customer_table = self.create_table(
            self.content,
            columns,
            headings,
            widths
        )

        self.customer_count_label = tk.Label(
            self.content,
            text="Total Customers: 0",
            font=("Arial", 11, "bold"),
            fg=self.YELLOW,
            bg=self.BG
        )

        self.customer_count_label.pack(
            anchor="w",
            pady=(15, 5)
        )

        self.create_yellow_button(
            self.content,
            "Refresh Customers",
            self.load_customers,
            side="top",
            padx=0,
            pady=10
        )

        self.display_customers()

    def load_customers(self):

        self.customer_search_var.set("")
        self.display_customers()

    def search_customers(self):

        search_text = self.customer_search_var.get().strip()
        self.display_customers(search_text)

    def display_customers(self, search_text=""):

        self.clear_table(self.customer_table)

        connection = get_connection()

        if not connection:
            messagebox.showerror(
                "Connection Error",
                "Could not connect to the database.",
                parent=self.window
            )
            return

        cursor = None

        try:

            cursor = connection.cursor()

            query = """
                SELECT
                    user_id,
                    full_name,
                    email,
                    phone,
                    account_status,
                    created_at
                FROM users
                WHERE role = 'Customer'
            """

            if search_text:

                search_value = f"%{search_text}%"

                cursor.execute(
                    query + """
                        AND (
                            full_name LIKE %s
                            OR email LIKE %s
                            OR phone LIKE %s
                        )
                        ORDER BY user_id DESC
                    """,
                    (search_value, search_value, search_value)
                )

            else:

                cursor.execute(
                    query + " ORDER BY user_id DESC"
                )

            customers = cursor.fetchall()

            for customer in customers:
                self.customer_table.insert(
                    "",
                    "end",
                    values=customer
                )

            self.customer_count_label.config(
                text=f"Total Customers: {len(customers)}"
            )

            if search_text and not customers:
                messagebox.showinfo(
                    "No Results",
                    "No customers matched your search.",
                    parent=self.window
                )

        except Exception as error:
            self.database_error(error)

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # DRIVER MANAGEMENT
    # ==================================================

    def show_drivers(self):

        self.clear_content()

        self.page_title.config(text="Driver Management")

        tk.Label(
            self.content,
            text="Registered Drivers",
            font=("Arial", 19, "bold"),
            fg=self.TEXT,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            self.content,
            text="View driver details, vehicle information, approval and availability.",
            font=("Arial", 10),
            fg=self.MUTED,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 18))

        columns = (
            "driver_id",
            "name",
            "email",
            "phone",
            "vin",
            "plate",
            "approval",
            "availability",
            "location"
        )

        headings = {
            "driver_id": "Driver ID",
            "name": "Driver Name",
            "email": "Email",
            "phone": "Phone",
            "vin": "VIN",
            "plate": "License Plate",
            "approval": "Approval Status",
            "availability": "Availability",
            "location": "Current Location"
        }

        widths = {
            "driver_id": 80,
            "name": 150,
            "email": 200,
            "phone": 120,
            "vin": 155,
            "plate": 120,
            "approval": 125,
            "availability": 120,
            "location": 220
        }

        self.driver_table = self.create_table(
            self.content,
            columns,
            headings,
            widths
        )

        self.driver_count_label = tk.Label(
            self.content,
            text="Total Drivers: 0",
            font=("Arial", 11, "bold"),
            fg=self.YELLOW,
            bg=self.BG
        )

        self.driver_count_label.pack(
            anchor="w",
            pady=(15, 5)
        )

        self.create_yellow_button(
            self.content,
            "Refresh Drivers",
            self.load_drivers,
            side="top",
            padx=0,
            pady=10
        )

        self.load_drivers()

    def load_drivers(self):

        self.clear_table(self.driver_table)

        connection = get_connection()

        if not connection:
            messagebox.showerror(
                "Connection Error",
                "Could not connect to the database.",
                parent=self.window
            )
            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    d.driver_id,
                    u.full_name,
                    u.email,
                    u.phone,
                    d.VIN,
                    d.license_plate,
                    d.approval_status,
                    d.availability,
                    COALESCE(d.current_location, 'Not updated')
                FROM drivers d
                JOIN users u ON d.user_id = u.user_id
                ORDER BY d.driver_id DESC
            """)

            drivers = cursor.fetchall()

            for driver in drivers:
                self.driver_table.insert(
                    "",
                    "end",
                    values=driver
                )

            self.driver_count_label.config(
                text=f"Total Drivers: {len(drivers)}"
            )

        except Exception as error:
            self.database_error(error)

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # BOOKING MANAGEMENT
    # ==================================================

    def show_bookings(self):

        self.clear_content()

        self.page_title.config(text="Booking Management")

        tk.Label(
            self.content,
            text="All Customer Bookings",
            font=("Arial", 19, "bold"),
            fg=self.TEXT,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            self.content,
            text="Monitor bookings, assign drivers and update booking progress.",
            font=("Arial", 10),
            fg=self.MUTED,
            bg=self.BG
        ).pack(anchor="w", pady=(0, 18))

        columns = (
            "booking_id",
            "customer",
            "pickup",
            "destination",
            "date",
            "time",
            "distance",
            "duration",
            "fare",
            "driver",
            "status"
        )

        headings = {
            "booking_id": "Booking ID",
            "customer": "Customer",
            "pickup": "Pickup Location",
            "destination": "Destination",
            "date": "Booking Date",
            "time": "Booking Time",
            "distance": "Distance (km)",
            "duration": "Journey (min)",
            "fare": "Estimated Fare",
            "driver": "Assigned Driver",
            "status": "Booking Status"
        }

        widths = {
            "booking_id": 85,
            "customer": 150,
            "pickup": 210,
            "destination": 210,
            "date": 115,
            "time": 100,
            "distance": 110,
            "duration": 110,
            "fare": 120,
            "driver": 160,
            "status": 130
        }

        self.booking_table = self.create_table(
            self.content,
            columns,
            headings,
            widths
        )

        self.booking_count_label = tk.Label(
            self.content,
            text="Total Bookings: 0",
            font=("Arial", 11, "bold"),
            fg=self.YELLOW,
            bg=self.BG
        )

        self.booking_count_label.pack(
            anchor="w",
            pady=(12, 5)
        )

        action_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        action_frame.pack(
            fill="x",
            pady=(8, 5)
        )

        self.create_yellow_button(
            action_frame,
            "Assign Driver",
            self.open_driver_assignment,
            padx=5,
            pady=4,
            ipady=8
        )

        self.create_yellow_button(
            action_frame,
            "Refresh Bookings",
            self.load_bookings,
            padx=5,
            pady=4,
            ipady=8
        )

        status_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        status_frame.pack(
            fill="x",
            pady=(12, 0)
        )

        tk.Label(
            status_frame,
            text="Update Booking Status:",
            font=("Arial", 10, "bold"),
            fg=self.TEXT,
            bg=self.BG
        ).pack(side="left", padx=(0, 10))

        self.booking_status_var = tk.StringVar(
            value="Pending"
        )

        status_options = [
            "Pending",
            "Assigned",
            "Arrived",
            "In Progress",
            "Completed",
            "Cancelled"
        ]

        self.booking_status_combo = ttk.Combobox(
            status_frame,
            textvariable=self.booking_status_var,
            values=status_options,
            state="readonly",
            width=18,
            style="Admin.TCombobox"
        )

        self.booking_status_combo.pack(
            side="left",
            ipady=5
        )

        self.create_yellow_button(
            status_frame,
            "Update Status",
            self.update_booking_status,
            padx=12,
            pady=0,
            ipady=8
        )

        self.booking_table.bind(
            "<<TreeviewSelect>>",
            self.select_booking
        )

        self.load_bookings()

    # ==================================================
    # LOAD BOOKINGS
    # ==================================================

    def load_bookings(self):

        self.clear_table(self.booking_table)

        connection = get_connection()

        if not connection:
            messagebox.showerror(
                "Connection Error",
                "Could not connect to the database.",
                parent=self.window
            )
            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    b.booking_id,
                    u.full_name,
                    b.pickup_address,
                    b.dropoff_address,
                    b.booking_date,
                    b.booking_time,
                    b.journey_distance,
                    b.journey_duration_minutes,
                    b.estimated_fare,
                    COALESCE(du.full_name, 'Not Assigned'),
                    b.booking_status
                FROM bookings b
                JOIN users u
                    ON b.customer_id = u.user_id
                LEFT JOIN driver_assignments da
                    ON da.assignment_id = (
                        SELECT MAX(da2.assignment_id)
                        FROM driver_assignments da2
                        WHERE da2.booking_id = b.booking_id
                    )
                LEFT JOIN drivers d
                    ON da.driver_id = d.driver_id
                LEFT JOIN users du
                    ON d.user_id = du.user_id
                ORDER BY b.booking_id DESC
            """)

            bookings = cursor.fetchall()

            for booking in bookings:
                self.booking_table.insert(
                    "",
                    "end",
                    values=booking
                )

            self.booking_count_label.config(
                text=f"Total Bookings: {len(bookings)}"
            )

        except Exception as error:
            self.database_error(error)

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # SELECT BOOKING
    # ==================================================

    def select_booking(self, event=None):

        selected_item = self.booking_table.selection()

        if not selected_item:
            return

        booking_data = self.booking_table.item(
            selected_item[0],
            "values"
        )

        current_status = booking_data[10]

        self.booking_status_var.set(current_status)

    # ==================================================
    # DRIVER ASSIGNMENT WINDOW
    # ==================================================

    def open_driver_assignment(self):

        selected_item = self.booking_table.selection()

        if not selected_item:

            messagebox.showwarning(
                "No Booking Selected",
                "Please select a booking before assigning a driver.",
                parent=self.window
            )

            return

        booking_data = self.booking_table.item(
            selected_item[0],
            "values"
        )

        booking_id = booking_data[0]
        booking_status = booking_data[10]

        if booking_status not in ("Pending", "Assigned"):

            messagebox.showwarning(
                "Cannot Assign Driver",
                "A driver can only be assigned to a pending booking "
                "or reassigned to an already assigned booking.",
                parent=self.window
            )

            return

        connection = get_connection()

        if not connection:

            messagebox.showerror(
                "Connection Error",
                "Could not connect to the database.",
                parent=self.window
            )

            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    d.driver_id,
                    u.full_name,
                    d.current_location,
                    d.availability
                FROM drivers d
                JOIN users u ON d.user_id = u.user_id
                WHERE d.approval_status = 'Approved'
                AND d.availability = 'Available'
                ORDER BY d.driver_id
            """)

            available_drivers = cursor.fetchall()

        except Exception as error:

            self.database_error(error)
            return

        finally:

            if cursor:
                cursor.close()

            connection.close()

        if not available_drivers:

            messagebox.showinfo(
                "No Available Drivers",
                "There are currently no approved and available drivers.",
                parent=self.window
            )

            return

        assignment_window = tk.Toplevel(self.window)

        assignment_window.title("Assign Driver")
        assignment_window.geometry("570x390")
        assignment_window.resizable(False, False)
        assignment_window.configure(bg=self.BG)
        assignment_window.transient(self.window)
        assignment_window.grab_set()

        tk.Label(
            assignment_window,
            text=f"Assign Driver to Booking #{booking_id}",
            font=("Arial", 16, "bold"),
            fg=self.YELLOW,
            bg=self.BG
        ).pack(pady=(25, 15))

        tk.Label(
            assignment_window,
            text="Select an approved and available driver.",
            font=("Arial", 10),
            fg=self.MUTED,
            bg=self.BG
        ).pack(pady=(0, 20))

        driver_options = {}

        for driver in available_drivers:

            driver_id = driver[0]
            driver_name = driver[1]
            location = driver[2] or "Location not updated"

            display_text = (
                f"{driver_name} | {location} | Driver ID: {driver_id}"
            )

            driver_options[display_text] = driver_id

        selected_driver_var = tk.StringVar()

        driver_combo = ttk.Combobox(
            assignment_window,
            textvariable=selected_driver_var,
            values=list(driver_options.keys()),
            state="readonly",
            width=62,
            style="Admin.TCombobox"
        )

        driver_combo.pack(
            padx=20,
            pady=10,
            ipady=8
        )

        driver_combo.current(0)

        def confirm_assignment():

            selected_driver = selected_driver_var.get()

            if not selected_driver:
                messagebox.showwarning(
                    "Select Driver",
                    "Please select a driver.",
                    parent=assignment_window
                )
                return

            driver_id = driver_options[selected_driver]

            confirm = messagebox.askyesno(
                "Confirm Assignment",
                f"Assign {selected_driver} to booking #{booking_id}?",
                parent=assignment_window
            )

            if not confirm:
                return

            db = get_connection()

            if not db:

                messagebox.showerror(
                    "Connection Error",
                    "Could not connect to the database.",
                    parent=assignment_window
                )

                return

            db_cursor = None

            try:

                db_cursor = db.cursor()

                # Lock and retrieve the booking.

                db_cursor.execute("""
                    SELECT
                        booking_status,
                        booking_date,
                        booking_time,
                        journey_duration_minutes
                    FROM bookings
                    WHERE booking_id = %s
                    FOR UPDATE
                """, (booking_id,))

                booking_record = db_cursor.fetchone()

                if not booking_record or booking_record[0] not in (
                    "Pending", "Assigned"
                ):

                    db.rollback()

                    messagebox.showwarning(
                        "Booking Changed",
                        "This booking is no longer available for assignment.",
                        parent=assignment_window
                    )

                    return

                booking_date = booking_record[1]
                booking_time = booking_record[2]
                journey_duration = booking_record[3]

                # Check that the driver is still approved and available.
                # Locking the driver row helps prevent simultaneous assignments.

                db_cursor.execute("""
                    SELECT driver_id
                    FROM drivers
                    WHERE driver_id = %s
                    AND approval_status = 'Approved'
                    AND availability = 'Available'
                    FOR UPDATE
                """, (driver_id,))

                driver_record = db_cursor.fetchone()

                if not driver_record:

                    db.rollback()

                    messagebox.showwarning(
                        "Driver Unavailable",
                        "This driver is no longer available. "
                        "Please refresh and select another driver.",
                        parent=assignment_window
                    )

                    return

                # Check the target booking has valid scheduling information.

                try:

                    self.get_booking_period(
                        booking_date,
                        booking_time,
                        journey_duration
                    )

                except (ValueError, TypeError) as error:

                    db.rollback()

                    messagebox.showwarning(
                        "Booking Information Missing",
                        str(error),
                        parent=assignment_window
                    )

                    return

                # Check for overlapping bookings.

                has_conflict, conflict_message = (
                    self.find_driver_booking_conflict(
                        db_cursor,
                        driver_id,
                        booking_id,
                        booking_date,
                        booking_time,
                        journey_duration
                    )
                )

                if has_conflict:

                    db.rollback()

                    messagebox.showwarning(
                        "Booking Time Conflict",
                        "This driver cannot be assigned because "
                        "there is an existing booking conflict.\n\n"
                        + conflict_message,
                        parent=assignment_window
                    )

                    return

                # Find the previous assigned driver if this is a reassignment.

                db_cursor.execute("""
                    SELECT driver_id
                    FROM driver_assignments
                    WHERE booking_id = %s
                    ORDER BY assignment_id DESC
                    LIMIT 1
                """, (booking_id,))

                previous_assignment = db_cursor.fetchone()

                previous_driver_id = (
                    previous_assignment[0]
                    if previous_assignment else None
                )

                # Insert the new assignment.

                db_cursor.execute("""
                    INSERT INTO driver_assignments
                    (booking_id, driver_id, assignment_status)
                    VALUES (%s, %s, 'Assigned')
                """, (booking_id, driver_id))

                # Update booking status.

                db_cursor.execute("""
                    UPDATE bookings
                    SET booking_status = 'Assigned'
                    WHERE booking_id = %s
                """, (booking_id,))

                # Mark the newly assigned driver as Busy.

                db_cursor.execute("""
                    UPDATE drivers
                    SET availability = 'Busy'
                    WHERE driver_id = %s
                """, (driver_id,))

                # If this booking was reassigned, release the old driver
                # only when they have no other active bookings.

                if (
                    previous_driver_id
                    and previous_driver_id != driver_id
                ):

                    has_other_bookings = (
                        self.driver_has_other_active_bookings(
                            db_cursor,
                            previous_driver_id,
                            exclude_booking_id=booking_id
                        )
                    )

                    if not has_other_bookings:

                        db_cursor.execute("""
                            UPDATE drivers
                            SET availability = 'Available'
                            WHERE driver_id = %s
                        """, (previous_driver_id,))

                db.commit()

                messagebox.showinfo(
                    "Driver Assigned",
                    "The driver has been successfully assigned. "
                    "The booking time-conflict check passed.",
                    parent=assignment_window
                )

                assignment_window.destroy()
                self.load_bookings()

            except Exception as error:

                db.rollback()

                messagebox.showerror(
                    "Assignment Error",
                    str(error),
                    parent=assignment_window
                )

            finally:

                if db_cursor:
                    db_cursor.close()

                db.close()

        button_frame = tk.Frame(
            assignment_window,
            bg=self.BG
        )

        button_frame.pack(pady=30)

        self.create_yellow_button(
            button_frame,
            "Confirm Assignment",
            confirm_assignment,
            padx=8,
            pady=5
        )

        tk.Button(
            button_frame,
            text="Cancel",
            font=("Arial", 10, "bold"),
            bg="#30343F",
            fg="white",
            activebackground="#454B58",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=assignment_window.destroy
        ).pack(
            side="left",
            padx=8,
            ipadx=15,
            ipady=10
        )

    # ==================================================
    # UPDATE BOOKING STATUS
    # ==================================================

    def update_booking_status(self):

        selected_item = self.booking_table.selection()

        if not selected_item:

            messagebox.showwarning(
                "No Booking Selected",
                "Please select a booking first.",
                parent=self.window
            )

            return

        booking_data = self.booking_table.item(
            selected_item[0],
            "values"
        )

        booking_id = booking_data[0]
        current_status = booking_data[10]
        new_status = self.booking_status_var.get()

        if new_status == current_status:

            messagebox.showinfo(
                "No Change",
                "The booking already has this status.",
                parent=self.window
            )

            return

        if new_status == "Assigned" and booking_data[9] == "Not Assigned":

            messagebox.showwarning(
                "Driver Required",
                "Please assign a driver before setting the booking "
                "status to Assigned.",
                parent=self.window
            )

            return

        if current_status in ("Completed", "Cancelled"):

            messagebox.showwarning(
                "Booking Closed",
                "Completed or cancelled bookings cannot be changed.",
                parent=self.window
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Status Update",
            f"Change booking #{booking_id} from "
            f"{current_status} to {new_status}?",
            parent=self.window
        )

        if not confirm:
            return

        connection = get_connection()

        if not connection:

            messagebox.showerror(
                "Connection Error",
                "Could not connect to the database.",
                parent=self.window
            )

            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                UPDATE bookings
                SET booking_status = %s
                WHERE booking_id = %s
            """, (new_status, booking_id))

            # Release the assigned driver when the booking ends,
            # but only if the driver has no other active bookings.

            if new_status in ("Completed", "Cancelled"):

                cursor.execute("""
                    SELECT driver_id
                    FROM driver_assignments
                    WHERE booking_id = %s
                    ORDER BY assignment_id DESC
                    LIMIT 1
                """, (booking_id,))

                assignment = cursor.fetchone()

                if assignment:

                    driver_id = assignment[0]

                    has_other_bookings = (
                        self.driver_has_other_active_bookings(
                            cursor,
                            driver_id,
                            exclude_booking_id=booking_id
                        )
                    )

                    if not has_other_bookings:

                        cursor.execute("""
                            UPDATE drivers
                            SET availability = 'Available'
                            WHERE driver_id = %s
                        """, (driver_id,))

            connection.commit()

            messagebox.showinfo(
                "Status Updated",
                f"Booking #{booking_id} has been updated to "
                f"{new_status}.",
                parent=self.window
            )

            self.load_bookings()

        except Exception as error:

            connection.rollback()
            self.database_error(error)

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # LOGOUT
    # ==================================================

    def logout(self):

        self.window.destroy()
        self.logout_callback()
