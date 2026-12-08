
import tkinter as tk
from tkinter import ttk, messagebox
import tkintermapview

from database import get_connection
from location_service import LocationService


class DriverDashboard:

    # ==================================================
    # COLOURS
    # ==================================================

    BG = "#111318"
    SIDEBAR_BG = "#191C24"
    HEADER_BG = "#252A35"
    CARD_BG = "#20232B"
    TEXT_GREY = "#A0A4AE"
    YELLOW = "#F5C542"

    BUTTON_BG = "#FFE699"
    BUTTON_FG = "#252525"
    BUTTON_ACTIVE_BG = "#F5C542"

    # ==================================================
    # INITIALIZATION
    # ==================================================

    def __init__(self, root, user, logout_callback):

        self.root = root
        self.user = user
        self.logout_callback = logout_callback

        self.location_service = LocationService()

        self.driver_info = {}

        self.selected_latitude = None
        self.selected_longitude = None
        self.selected_address = ""

        self.search_results_data = []

        self.window = tk.Toplevel(self.root)

        self.window.title("Taxi Booking System - Driver Dashboard")
        self.window.geometry("1350x800")
        self.window.minsize(1050, 650)
        self.window.configure(bg=self.BG)

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.logout
        )

        self.driver_info = self.get_driver_info()

        self.setup_styles()
        self.create_layout()
        self.show_dashboard()

    # ==================================================
    # DATABASE
    # ==================================================

    def get_driver_info(self):

        connection = get_connection()

        if not connection:
            return {}

        cursor = None

        try:

            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    d.driver_id,
                    d.current_location,
                    d.availability,
                    d.vin,
                    d.license_plate,
                    d.approval_status
                FROM drivers d
                WHERE d.user_id = %s
            """, (self.user["user_id"],))

            return cursor.fetchone() or {}

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                f"Unable to load driver information:\n{error}",
                parent=self.window
            )

            return {}

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # STYLES
    # ==================================================

    def setup_styles(self):

        style = ttk.Style(self.window)
        style.theme_use("clam")

        style.configure(
            "Driver.Treeview",
            background=self.CARD_BG,
            foreground="white",
            fieldbackground=self.CARD_BG,
            rowheight=40,
            font=("Arial", 10),
            borderwidth=0
        )

        style.configure(
            "Driver.Treeview.Heading",
            background="#30343F",
            foreground=self.YELLOW,
            font=("Arial", 10, "bold"),
            relief="flat",
            padding=10
        )

        style.map(
            "Driver.Treeview",
            background=[("selected", self.YELLOW)],
            foreground=[("selected", self.BG)]
        )

        style.configure(
            "Driver.Vertical.TScrollbar",
            background="#30343F",
            troughcolor=self.SIDEBAR_BG,
            arrowcolor="white",
            borderwidth=0
        )

    # ==================================================
    # MAIN LAYOUT
    # ==================================================

    def create_layout(self):

        # SIDEBAR

        self.sidebar = tk.Frame(
            self.window,
            bg=self.SIDEBAR_BG,
            width=250
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="TAXI DRIVER",
            font=("Arial", 21, "bold"),
            fg=self.YELLOW,
            bg=self.SIDEBAR_BG
        ).pack(pady=(35, 5))

        tk.Label(
            self.sidebar,
            text="DRIVER MANAGEMENT PANEL",
            font=("Arial", 9, "bold"),
            fg=self.TEXT_GREY,
            bg=self.SIDEBAR_BG
        ).pack(pady=(0, 35))

        self.create_sidebar_button(
            "Dashboard",
            self.show_dashboard
        )

        self.create_sidebar_button(
            "My Bookings",
            self.show_bookings
        )

        self.create_sidebar_button(
            "My Profile",
            self.show_profile
        )

        self.create_sidebar_button(
            "Update Location",
            self.show_location
        )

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

        # MAIN AREA

        self.main_area = tk.Frame(
            self.window,
            bg=self.BG
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        # HEADER

        self.header = tk.Frame(
            self.main_area,
            bg=self.HEADER_BG,
            height=80
        )

        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.page_title = tk.Label(
            self.header,
            text="Driver Dashboard",
            font=("Arial", 19, "bold"),
            fg="white",
            bg=self.HEADER_BG
        )

        self.page_title.pack(
            side="left",
            padx=30
        )

        tk.Label(
            self.header,
            text=f"Welcome, {self.user.get('full_name', 'Driver')}",
            font=("Arial", 11, "bold"),
            fg=self.YELLOW,
            bg=self.HEADER_BG
        ).pack(
            side="right",
            padx=30
        )

        # SCROLLABLE CONTENT

        self.body_frame = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        self.body_frame.pack(
            fill="both",
            expand=True
        )

        self.content_canvas = tk.Canvas(
            self.body_frame,
            bg=self.BG,
            highlightthickness=0
        )

        self.content_scrollbar = ttk.Scrollbar(
            self.body_frame,
            orient="vertical",
            style="Driver.Vertical.TScrollbar",
            command=self.content_canvas.yview
        )

        self.content_canvas.configure(
            yscrollcommand=self.content_scrollbar.set
        )

        self.content_scrollbar.pack(
            side="right",
            fill="y"
        )

        self.content_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.content = tk.Frame(
            self.content_canvas,
            bg=self.BG
        )

        self.content_window = self.content_canvas.create_window(
            (0, 0),
            window=self.content,
            anchor="nw"
        )

        self.content.bind(
            "<Configure>",
            self.update_scroll_region
        )

        self.content_canvas.bind(
            "<Configure>",
            self.resize_content
        )

        self.content_canvas.bind(
            "<Enter>",
            self.enable_mousewheel
        )

        self.content_canvas.bind(
            "<Leave>",
            self.disable_mousewheel
        )

    # ==================================================
    # SCROLLING
    # ==================================================

    def update_scroll_region(self, event=None):

        self.content_canvas.configure(
            scrollregion=self.content_canvas.bbox("all")
        )

    def resize_content(self, event):

        self.content_canvas.itemconfigure(
            self.content_window,
            width=event.width
        )

    def enable_mousewheel(self, event=None):

        self.window.bind_all(
            "<MouseWheel>",
            self.on_mousewheel
        )

    def disable_mousewheel(self, event=None):

        self.window.unbind_all("<MouseWheel>")

    def on_mousewheel(self, event):

        if event.delta:

            self.content_canvas.yview_scroll(
                int(-event.delta / 120),
                "units"
            )

    def reset_scroll(self):

        self.content.update_idletasks()

        self.update_scroll_region()

        self.content_canvas.yview_moveto(0)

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
            activeforeground=self.BG,
            relief="flat",
            bd=0,
            cursor="hand2",
            anchor="w",
            padx=18,
            command=command
        )

        button.pack(
            fill="x",
            padx=15,
            pady=6,
            ipady=12
        )

    # ==================================================
    # PAGE MANAGEMENT
    # ==================================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        self.reset_scroll()

    def create_heading(self, heading, description):

        self.page_title.config(text=heading)

        tk.Label(
            self.content,
            text=heading,
            font=("Arial", 19, "bold"),
            fg="white",
            bg=self.BG
        ).pack(
            anchor="w",
            pady=(0, 8)
        )

        tk.Label(
            self.content,
            text=description,
            font=("Arial", 10),
            fg=self.TEXT_GREY,
            bg=self.BG,
            wraplength=850,
            justify="left"
        ).pack(
            anchor="w",
            pady=(0, 20)
        )

    # ==================================================
    # DASHBOARD
    # ==================================================

    def show_dashboard(self):

        self.clear_content()

        self.driver_info = self.get_driver_info()

        self.create_heading(
            "Driver Dashboard",
            "Manage your availability, bookings and driving activities."
        )

        if not self.driver_info:

            tk.Label(
                self.content,
                text="Driver information could not be loaded.",
                fg="#FF7777",
                bg=self.BG
            ).pack(anchor="w")

            return

        cards_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        cards_frame.pack(fill="x")

        cards = [
            (
                "APPROVAL STATUS",
                self.driver_info.get("approval_status", "Unknown"),
                "#2874A6"
            ),
            (
                "AVAILABILITY",
                self.driver_info.get("availability", "Offline"),
                "#148F77"
            ),
            (
                "CURRENT LOCATION",
                self.driver_info.get("current_location") or "Not updated",
                "#8E44AD"
            )
        ]

        for heading, value, color in cards:

            card = tk.Frame(
                cards_frame,
                bg=color,
                height=135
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
                text=heading,
                font=("Arial", 10, "bold"),
                fg="white",
                bg=color
            ).pack(pady=(22, 10))

            tk.Label(
                card,
                text=str(value),
                font=("Arial", 12, "bold"),
                fg="white",
                bg=color,
                wraplength=210
            ).pack(padx=8)

        # AVAILABILITY

        tk.Label(
            self.content,
            text="Manage Your Availability",
            font=("Arial", 16, "bold"),
            fg=self.YELLOW,
            bg=self.BG
        ).pack(
            anchor="w",
            pady=(30, 12)
        )

        availability_frame = tk.Frame(
            self.content,
            bg=self.CARD_BG,
            padx=20,
            pady=20
        )

        availability_frame.pack(fill="x")

        tk.Label(
            availability_frame,
            text="Select your current availability:",
            font=("Arial", 11, "bold"),
            fg="white",
            bg=self.CARD_BG
        ).pack(anchor="w", pady=(0, 12))

        self.availability_var = tk.StringVar(
            value=self.driver_info.get("availability", "Offline")
        )

        availability_row = tk.Frame(
            availability_frame,
            bg=self.CARD_BG
        )

        availability_row.pack(anchor="w")

        ttk.Combobox(
            availability_row,
            textvariable=self.availability_var,
            values=["Available", "Busy", "Offline"],
            state="readonly",
            width=18,
            font=("Arial", 11)
        ).pack(
            side="left",
            padx=(0, 15),
            ipady=5
        )

        self.create_yellow_button(
            availability_row,
            "Save Availability",
            self.update_availability,
            padx=0,
            pady=0
        )

        tk.Label(
            availability_frame,
            text=(
                "Available: Ready for bookings\n"
                "Busy: Currently handling a booking\n"
                "Offline: Not accepting bookings"
            ),
            font=("Arial", 9),
            fg=self.TEXT_GREY,
            bg=self.CARD_BG,
            justify="left"
        ).pack(
            anchor="w",
            pady=(15, 0)
        )

        # QUICK ACTIONS

        tk.Label(
            self.content,
            text="Quick Actions",
            font=("Arial", 16, "bold"),
            fg=self.YELLOW,
            bg=self.BG
        ).pack(
            anchor="w",
            pady=(30, 12)
        )

        actions_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        actions_frame.pack(anchor="w")

        self.create_yellow_button(
            actions_frame,
            "View My Bookings",
            self.show_bookings,
            padx=(0, 12),
            pady=0
        )

        self.create_yellow_button(
            actions_frame,
            "Update My Location",
            self.show_location,
            pady=0
        )

        self.reset_scroll()

    # ==================================================
    # UPDATE AVAILABILITY
    # ==================================================

    def update_availability(self):

        new_status = self.availability_var.get()

        if new_status not in ["Available", "Busy", "Offline"]:
            return

        if self.driver_info.get("approval_status") != "Approved":

            messagebox.showwarning(
                "Not Approved",
                "Your driver account must be approved first.",
                parent=self.window
            )

            return

        connection = get_connection()

        if not connection:

            messagebox.showerror(
                "Database Error",
                "Unable to connect to the database.",
                parent=self.window
            )

            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                UPDATE drivers
                SET availability = %s
                WHERE driver_id = %s
            """, (
                new_status,
                self.driver_info["driver_id"]
            ))

            connection.commit()

            self.driver_info["availability"] = new_status

            messagebox.showinfo(
                "Availability Updated",
                f"Your availability is now {new_status}.",
                parent=self.window
            )

            self.show_dashboard()

        except Exception as error:

            connection.rollback()

            messagebox.showerror(
                "Database Error",
                f"Unable to update availability:\n{error}",
                parent=self.window
            )

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # BOOKINGS
    # ==================================================

    def show_bookings(self):

        self.clear_content()

        self.create_heading(
            "My Bookings",
            "View bookings assigned to you and update their progress."
        )

        table_frame = tk.Frame(
            self.content,
            bg=self.CARD_BG
        )

        table_frame.pack(fill="both", expand=True)

        columns = (
            "booking_id",
            "customer",
            "phone",
            "pickup",
            "destination",
            "date",
            "time",
            "fare",
            "status"
        )

        self.booking_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Driver.Treeview",
            selectmode="browse"
        )

        headings = {
            "booking_id": "Booking ID",
            "customer": "Customer",
            "phone": "Phone",
            "pickup": "Pickup Location",
            "destination": "Destination",
            "date": "Booking Date",
            "time": "Booking Time",
            "fare": "Estimated Fare",
            "status": "Booking Status"
        }

        widths = {
            "booking_id": 85,
            "customer": 150,
            "phone": 120,
            "pickup": 190,
            "destination": 190,
            "date": 110,
            "time": 100,
            "fare": 120,
            "status": 130
        }

        for column in columns:

            self.booking_table.heading(
                column,
                text=headings[column]
            )

            self.booking_table.column(
                column,
                width=widths[column],
                minwidth=75,
                anchor="center"
            )

        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            style="Driver.Vertical.TScrollbar",
            command=self.booking_table.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            self.content,
            orient="horizontal",
            command=self.booking_table.xview
        )

        self.booking_table.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.booking_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        vertical_scrollbar.pack(
            side="right",
            fill="y"
        )

        horizontal_scrollbar.pack(fill="x")

        button_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        button_frame.pack(
            anchor="w",
            pady=15
        )

        self.create_yellow_button(
            button_frame,
            "Refresh Bookings",
            self.load_bookings,
            padx=(0, 12),
            pady=0
        )

        self.create_yellow_button(
            button_frame,
            "Update Booking Status",
            self.update_booking_status,
            pady=0
        )

        self.load_bookings()
        self.reset_scroll()

    # ==================================================
    # LOAD BOOKINGS
    # ==================================================

    def load_bookings(self):

        if not self.driver_info:
            return

        for item in self.booking_table.get_children():
            self.booking_table.delete(item)

        connection = get_connection()

        if not connection:

            messagebox.showerror(
                "Database Error",
                "Unable to connect to the database.",
                parent=self.window
            )

            return

        cursor = None

        try:

            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    b.booking_id,
                    u.full_name AS customer_name,
                    u.phone AS customer_phone,
                    b.pickup_address,
                    b.dropoff_address,
                    b.booking_date,
                    b.booking_time,
                    b.estimated_fare,
                    b.booking_status
                FROM bookings b
                INNER JOIN driver_assignments da
                    ON b.booking_id = da.booking_id
                INNER JOIN users u
                    ON b.customer_id = u.user_id
                WHERE da.driver_id = %s
                ORDER BY da.assigned_at DESC
            """, (self.driver_info["driver_id"],))

            bookings = cursor.fetchall()

            for booking in bookings:

                fare = booking["estimated_fare"]

                fare_text = (
                    f"NPR {fare}"
                    if fare is not None
                    else "Not available"
                )

                self.booking_table.insert(
                    "",
                    "end",
                    values=(
                        booking["booking_id"],
                        booking["customer_name"],
                        booking["customer_phone"],
                        booking["pickup_address"],
                        booking["dropoff_address"],
                        str(booking["booking_date"] or "Not set"),
                        str(booking["booking_time"] or "Not set"),
                        fare_text,
                        booking["booking_status"]
                    )
                )

            if not bookings:

                messagebox.showinfo(
                    "My Bookings",
                    "You do not have any assigned bookings yet.",
                    parent=self.window
                )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                f"Unable to load bookings:\n{error}",
                parent=self.window
            )

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # UPDATE BOOKING STATUS
    # ==================================================

    def update_booking_status(self):

        selected_item = self.booking_table.selection()

        if not selected_item:

            messagebox.showwarning(
                "No Booking Selected",
                "Please select a booking from the table first.",
                parent=self.window
            )

            return

        selected_data = self.booking_table.item(
            selected_item[0],
            "values"
        )

        booking_id = selected_data[0]
        current_status = selected_data[8]

        next_status = {
            "Assigned": "Arrived",
            "Arrived": "In Progress",
            "In Progress": "Completed"
        }

        if current_status not in next_status:

            messagebox.showinfo(
                "Status Cannot Be Updated",
                f"This booking currently has status: {current_status}.",
                parent=self.window
            )

            return

        new_status = next_status[current_status]

        confirm = messagebox.askyesno(
            "Confirm Booking Update",
            f"Change booking #{booking_id} from "
            f"{current_status} to {new_status}?",
            parent=self.window
        )

        if not confirm:
            return

        connection = get_connection()

        if not connection:

            messagebox.showerror(
                "Database Error",
                "Unable to connect to the database.",
                parent=self.window
            )

            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                UPDATE bookings b
                INNER JOIN driver_assignments da
                    ON b.booking_id = da.booking_id
                SET b.booking_status = %s
                WHERE b.booking_id = %s
                  AND da.driver_id = %s
                  AND b.booking_status = %s
            """, (
                new_status,
                booking_id,
                self.driver_info["driver_id"],
                current_status
            ))

            if cursor.rowcount == 0:

                connection.rollback()

                messagebox.showwarning(
                    "Not Updated",
                    "The booking status has changed or this booking "
                    "is no longer assigned to you.",
                    parent=self.window
                )

                self.load_bookings()
                return

            connection.commit()

            messagebox.showinfo(
                "Booking Updated",
                f"Booking #{booking_id} is now {new_status}.",
                parent=self.window
            )

            self.load_bookings()

        except Exception as error:

            connection.rollback()

            messagebox.showerror(
                "Database Error",
                f"Unable to update booking status:\n{error}",
                parent=self.window
            )

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # PROFILE
    # ==================================================

    def show_profile(self):

        self.clear_content()

        self.driver_info = self.get_driver_info()

        self.create_heading(
            "My Profile",
            "View your personal and registered vehicle information."
        )

        profile_details = [
            ("Full Name", self.user.get("full_name")),
            ("Email Address", self.user.get("email")),
            ("Phone Number", self.user.get("phone")),
            ("Role", self.user.get("role")),
            ("VIN Number", self.driver_info.get("vin")),
            ("License Plate", self.driver_info.get("license_plate")),
            ("Approval Status", self.driver_info.get("approval_status")),
            ("Availability", self.driver_info.get("availability")),
            (
                "Current Location",
                self.driver_info.get("current_location") or "Not updated"
            )
        ]

        for heading, value in profile_details:

            self.create_card(
                heading.upper(),
                value or "Not available"
            )

        self.reset_scroll()

    def create_card(self, heading, value):

        card = tk.Frame(
            self.content,
            bg=self.CARD_BG,
            padx=20,
            pady=14
        )

        card.pack(fill="x", pady=5)

        tk.Label(
            card,
            text=heading,
            font=("Arial", 10, "bold"),
            fg=self.YELLOW,
            bg=self.CARD_BG
        ).pack(anchor="w")

        tk.Label(
            card,
            text=str(value),
            font=("Arial", 12, "bold"),
            fg="white",
            bg=self.CARD_BG,
            wraplength=850,
            justify="left"
        ).pack(
            anchor="w",
            pady=(6, 0)
        )

    # ==================================================
    # UPDATE LOCATION PAGE
    # ==================================================

    def show_location(self):

        self.clear_content()

        self.driver_info = self.get_driver_info()

        self.selected_latitude = None
        self.selected_longitude = None
        self.selected_address = ""

        self.create_heading(
            "Update Location",
            "Search for your current location or click directly on the map."
        )

        # SEARCH SECTION

        search_frame = tk.Frame(
            self.content,
            bg=self.CARD_BG,
            padx=18,
            pady=18
        )

        search_frame.pack(
            fill="x",
            pady=(0, 15)
        )

        tk.Label(
            search_frame,
            text="Search Location",
            font=("Arial", 11, "bold"),
            fg="white",
            bg=self.CARD_BG
        ).pack(
            anchor="w",
            pady=(0, 10)
        )

        search_row = tk.Frame(
            search_frame,
            bg=self.CARD_BG
        )

        search_row.pack(fill="x")

        self.location_search_var = tk.StringVar()

        self.location_search_entry = tk.Entry(
            search_row,
            textvariable=self.location_search_var,
            font=("Arial", 11),
            bg="#30343F",
            fg="white",
            insertbackground="white",
            relief="flat"
        )

        self.location_search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=10,
            padx=(0, 10)
        )

        self.create_yellow_button(
            search_row,
            "Search",
            self.search_map_location,
            padx=0,
            pady=0,
            ipady=9
        )

        tk.Label(
            search_frame,
            text="Search Results - Select a result:",
            font=("Arial", 9),
            fg=self.TEXT_GREY,
            bg=self.CARD_BG
        ).pack(
            anchor="w",
            pady=(14, 6)
        )

        self.location_results = tk.Listbox(
            search_frame,
            height=4,
            font=("Arial", 10),
            bg="#30343F",
            fg="white",
            selectbackground=self.YELLOW,
            selectforeground=self.BG,
            relief="flat",
            highlightthickness=0
        )

        self.location_results.pack(fill="x")

        self.location_results.bind(
            "<<ListboxSelect>>",
            self.select_search_result
        )

        # MAP

        tk.Label(
            self.content,
            text="Select Your Location on the Map",
            font=("Arial", 15, "bold"),
            fg=self.YELLOW,
            bg=self.BG
        ).pack(
            anchor="w",
            pady=(10, 12)
        )

        map_frame = tk.Frame(
            self.content,
            bg=self.CARD_BG,
            padx=5,
            pady=5
        )

        map_frame.pack(
            fill="both",
            expand=True,
            pady=(0, 15)
        )

        self.location_map = tkintermapview.TkinterMapView(
            map_frame,
            width=850,
            height=430,
            corner_radius=0
        )

        self.location_map.pack(
            fill="both",
            expand=True
        )

        self.location_map.set_position(27.7172, 85.3240)
        self.location_map.set_zoom(12)

        self.location_map.add_left_click_map_command(
            self.on_map_click
        )

        # SELECTED LOCATION

        selected_frame = tk.Frame(
            self.content,
            bg=self.CARD_BG,
            padx=18,
            pady=18
        )

        selected_frame.pack(
            fill="x",
            pady=(0, 15)
        )

        tk.Label(
            selected_frame,
            text="Selected Location",
            font=("Arial", 11, "bold"),
            fg=self.YELLOW,
            bg=self.CARD_BG
        ).pack(anchor="w")

        self.selected_location_label = tk.Label(
            selected_frame,
            text="No location selected yet",
            font=("Arial", 11),
            fg="white",
            bg=self.CARD_BG,
            wraplength=850,
            justify="left"
        )

        self.selected_location_label.pack(
            anchor="w",
            pady=(8, 12)
        )

        self.create_yellow_button(
            selected_frame,
            "Confirm and Save Location",
            self.save_selected_location,
            side="top",
            padx=0,
            pady=5
        )

        tk.Label(
            self.content,
            text=(
                "Your confirmed readable address will be saved in the "
                "database and can be viewed by the administrator."
            ),
            font=("Arial", 9),
            fg=self.TEXT_GREY,
            bg=self.BG,
            wraplength=850,
            justify="left"
        ).pack(
            anchor="w",
            pady=(0, 20)
        )

        self.reset_scroll()

    # ==================================================
    # SEARCH LOCATION
    # ==================================================

    def search_map_location(self):

        search_text = self.location_search_var.get().strip()

        if not search_text:

            messagebox.showwarning(
                "Missing Location",
                "Please enter a location to search.",
                parent=self.window
            )

            return

        self.location_results.delete(0, tk.END)
        self.search_results_data = []

        try:

            results = self.location_service.search_location(
                search_text
            )

            if not results:

                messagebox.showinfo(
                    "No Results",
                    "No matching locations were found.",
                    parent=self.window
                )

                return

            self.search_results_data = results

            for result in results:

                if isinstance(result, dict):

                    display_name = (
                        result.get("display_name")
                        or result.get("address")
                        or result.get("name")
                        or str(result)
                    )

                else:

                    display_name = str(result)

                self.location_results.insert(
                    tk.END,
                    display_name
                )

        except Exception as error:

            messagebox.showerror(
                "Location Search Error",
                f"Unable to search for the location:\n{error}",
                parent=self.window
            )

    # ==================================================
    # SELECT SEARCH RESULT
    # ==================================================

    def select_search_result(self, event=None):

        selection = self.location_results.curselection()

        if not selection:
            return

        index = selection[0]

        if index >= len(self.search_results_data):
            return

        result = self.search_results_data[index]

        try:

            latitude = None
            longitude = None
            address = "Selected location"

            if isinstance(result, dict):

                latitude = result.get("lat")

                if latitude is None:
                    latitude = result.get("latitude")

                longitude = result.get("lon")

                if longitude is None:
                    longitude = result.get("lng")

                if longitude is None:
                    longitude = result.get("longitude")

                address = (
                    result.get("display_name")
                    or result.get("address")
                    or result.get("name")
                    or address
                )

                # Nested geometry coordinates
                if latitude is None and isinstance(
                    result.get("geometry"), dict
                ):

                    coordinates = result["geometry"].get(
                        "coordinates"
                    )

                    if coordinates and len(coordinates) >= 2:

                        longitude = coordinates[0]
                        latitude = coordinates[1]

                # GeoJSON-style coordinates
                if latitude is None and isinstance(
                    result.get("coordinates"), (list, tuple)
                ):

                    coordinates = result["coordinates"]

                    if len(coordinates) >= 2:

                        longitude = coordinates[0]
                        latitude = coordinates[1]

            elif isinstance(result, (list, tuple)):

                if len(result) >= 2:

                    latitude = result[0]
                    longitude = result[1]

                    if len(result) >= 3:
                        address = str(result[2])

            if latitude is None or longitude is None:

                messagebox.showerror(
                    "Location Error",
                    "Coordinates were not found in this search result.\n\n"
                    f"Returned data:\n{result}",
                    parent=self.window
                )

                return

            latitude = float(latitude)
            longitude = float(longitude)

            if not -90 <= latitude <= 90:
                raise ValueError("Invalid latitude.")

            if not -180 <= longitude <= 180:
                raise ValueError("Invalid longitude.")

            self.set_selected_location(
                latitude,
                longitude,
                address
            )

        except (TypeError, ValueError, IndexError) as error:

            messagebox.showerror(
                "Location Error",
                f"Unable to process the selected location:\n{error}",
                parent=self.window
            )

    # ==================================================
    # MAP CLICK
    # ==================================================

    def on_map_click(self, coordinates):

        latitude, longitude = coordinates

        try:

            address = self.location_service.reverse_geocode(
                latitude,
                longitude
            )

            if isinstance(address, dict):

                address = (
                    address.get("display_name")
                    or address.get("address")
                    or "Selected map location"
                )

            if not address:
                address = "Selected map location"

            self.set_selected_location(
                latitude,
                longitude,
                address
            )

        except Exception as error:

            messagebox.showerror(
                "Map Location Error",
                f"Unable to identify this location:\n{error}",
                parent=self.window
            )

    # ==================================================
    # SET SELECTED LOCATION
    # ==================================================

    def set_selected_location(
        self,
        latitude,
        longitude,
        address
    ):

        self.selected_latitude = latitude
        self.selected_longitude = longitude
        self.selected_address = address

        self.location_map.set_position(
            latitude,
            longitude
        )

        self.location_map.set_zoom(16)

        self.location_map.delete_all_marker()

        self.location_map.set_marker(
            latitude,
            longitude,
            text="Driver's Selected Location"
        )

        self.selected_location_label.config(
            text=address
        )

    # ==================================================
    # SAVE LOCATION
    # ==================================================

    def save_selected_location(self):

        if (
            self.selected_latitude is None
            or self.selected_longitude is None
            or not self.selected_address
        ):

            messagebox.showwarning(
                "No Location Selected",
                "Please search for a location or select one "
                "directly on the map first.",
                parent=self.window
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Location",
            f"Do you want to save this location?\n\n"
            f"{self.selected_address}",
            parent=self.window
        )

        if not confirm:
            return

        if not self.driver_info:

            messagebox.showerror(
                "Driver Error",
                "Driver information is unavailable.",
                parent=self.window
            )

            return

        connection = get_connection()

        if not connection:

            messagebox.showerror(
                "Database Error",
                "Unable to connect to the database.",
                parent=self.window
            )

            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute("""
                UPDATE drivers
                SET current_location = %s,
                    last_location_update = CURRENT_TIMESTAMP
                WHERE driver_id = %s
            """, (
                self.selected_address,
                self.driver_info["driver_id"]
            ))

            connection.commit()

            self.driver_info["current_location"] = (
                self.selected_address
            )

            messagebox.showinfo(
                "Location Saved",
                "Your current location has been updated successfully.",
                parent=self.window
            )

        except Exception as error:

            connection.rollback()

            messagebox.showerror(
                "Database Error",
                f"Unable to save location:\n{error}",
                parent=self.window
            )

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # ==================================================
    # LOGOUT
    # ==================================================

    def logout(self):

        answer = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?",
            parent=self.window
        )

        if answer:

            self.disable_mousewheel()

            self.window.destroy()

            self.logout_callback()
