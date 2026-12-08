
import tkinter as tk
from tkinter import ttk, messagebox
import tkintermapview

from datetime import datetime, date

from location_service import LocationService
from route_service import RouteService
from fare_calculator import FareCalculator
from database import get_connection


class CustomerDashboard:

    BUTTON_BG = "#FFE699"
    BUTTON_FG = "#252525"
    BUTTON_ACTIVE_BG = "#F5C542"

    def __init__(self, parent, user, logout_callback):

        self.parent = parent
        self.user = user
        self.logout_callback = logout_callback

        self.location_service = LocationService()
        self.route_service = RouteService()
        self.fare_calculator = FareCalculator()

        self.pickup_location = None
        self.destination_location = None

        self.route_data = None
        self.estimated_fare = None

        self.editing_booking_id = None
        self.map_selection_mode = None

        self.window = tk.Toplevel(parent)
        self.window.title("Taxi Booking System - Customer Dashboard")
        self.window.geometry("1200x750")
        self.window.minsize(1000, 650)
        self.window.configure(bg="#111318")

        self.window.protocol("WM_DELETE_WINDOW", self.logout)

        self.create_dashboard()

    # =================================
    # COMMON YELLOW BUTTON
    # =================================

    def create_yellow_button(
        self, parent, text, command, **pack_options
    ):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=self.BUTTON_BG,
            fg=self.BUTTON_FG,
            activebackground=self.BUTTON_ACTIVE_BG,
            activeforeground=self.BUTTON_FG,
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            bd=0,
            highlightthickness=0
        )

        button.pack(**pack_options)

        return button

    # =================================
    # MAIN DASHBOARD
    # =================================

    def create_dashboard(self):

        top_bar = tk.Frame(
            self.window,
            bg="#111318",
            height=75
        )

        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        tk.Label(
            top_bar,
            text="TAXI",
            bg="#111318",
            fg="#FFC400",
            font=("Arial", 23, "bold")
        ).pack(side="left", padx=(30, 5))

        tk.Label(
            top_bar,
            text="BOOKING SYSTEM",
            bg="#111318",
            fg="white",
            font=("Arial", 14, "bold")
        ).pack(side="left")

        tk.Label(
            top_bar,
            text=f"Welcome, {self.user.get('full_name', 'Customer')}",
            bg="#111318",
            fg="#B8BBC4",
            font=("Arial", 11)
        ).pack(side="right", padx=30)

        main_area = tk.Frame(
            self.window,
            bg="#111318"
        )

        main_area.pack(fill="both", expand=True)

        # ---------------------------------
        # FIXED SIDEBAR
        # ---------------------------------

        sidebar = tk.Frame(
            main_area,
            bg="#1C2029",
            width=245
        )

        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="CUSTOMER MENU",
            bg="#1C2029",
            fg="#FFC400",
            font=("Arial", 11, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(35, 25)
        )

        self.create_menu_button(
            sidebar,
            "Dashboard",
            lambda: self.show_page("Dashboard")
        )

        self.create_menu_button(
            sidebar,
            "Book a Taxi",
            lambda: self.show_page("Book a Taxi")
        )

        self.create_menu_button(
            sidebar,
            "My Bookings",
            lambda: self.show_page("My Bookings")
        )

        self.create_menu_button(
            sidebar,
            "My Profile",
            lambda: self.show_page("My Profile")
        )

        self.create_yellow_button(
            sidebar,
            "LOG OUT",
            self.logout,
            side="bottom",
            fill="x",
            padx=20,
            pady=25,
            ipady=10
        )

        # ---------------------------------
        # SCROLLABLE CONTENT
        # ---------------------------------

        content_container = tk.Frame(
            main_area,
            bg="#111318"
        )

        content_container.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.content_canvas = tk.Canvas(
            content_container,
            bg="#111318",
            highlightthickness=0
        )

        self.content_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            content_container,
            orient="vertical",
            command=self.content_canvas.yview
        )

        scrollbar.pack(side="right", fill="y")

        self.content_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.content_frame = tk.Frame(
            self.content_canvas,
            bg="#111318"
        )

        self.canvas_window = self.content_canvas.create_window(
            (0, 0),
            window=self.content_frame,
            anchor="nw"
        )

        self.content_frame.bind(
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

        self.show_page("Dashboard")

    # =================================
    # SCROLLBAR FUNCTIONS
    # =================================

    def update_scroll_region(self, event=None):

        self.content_canvas.configure(
            scrollregion=self.content_canvas.bbox("all")
        )

    def resize_content(self, event):

        self.content_canvas.itemconfig(
            self.canvas_window,
            width=event.width
        )

    def enable_mousewheel(self, event=None):

        self.content_canvas.bind_all(
            "<MouseWheel>",
            self.on_mousewheel
        )

    def disable_mousewheel(self, event=None):

        self.content_canvas.unbind_all("<MouseWheel>")

    def on_mousewheel(self, event):

        if event.delta > 0:
            self.content_canvas.yview_scroll(-1, "units")
        elif event.delta < 0:
            self.content_canvas.yview_scroll(1, "units")

    # =================================
    # SIDEBAR BUTTONS
    # =================================

    def create_menu_button(self, parent, text, command):

        self.create_yellow_button(
            parent,
            text,
            command,
            fill="x",
            padx=15,
            pady=5,
            ipady=12
        )

    # =================================
    # PAGE NAVIGATION
    # =================================

    def show_page(self, page_name):

        for widget in self.content_frame.winfo_children():
            widget.destroy()

        self.content_canvas.yview_moveto(0)

        if page_name == "Dashboard":
            self.show_home_page()

        elif page_name == "Book a Taxi":
            self.show_booking_page()

        elif page_name == "My Bookings":
            self.show_my_bookings()

        elif page_name == "My Profile":
            self.show_profile_page()

    # =================================
    # HOME PAGE
    # =================================

    def show_home_page(self):

        tk.Label(
            self.content_frame,
            text="Customer Dashboard",
            bg="#111318",
            fg="white",
            font=("Arial", 25, "bold")
        ).pack(anchor="w", padx=35, pady=(35, 8))

        tk.Label(
            self.content_frame,
            text="Manage your taxi journeys from one place.",
            bg="#111318",
            fg="#AEB4C0",
            font=("Arial", 12)
        ).pack(anchor="w", padx=35, pady=(0, 25))

        welcome_frame = tk.Frame(
            self.content_frame,
            bg="#252932"
        )

        welcome_frame.pack(fill="x", padx=35, pady=10)

        tk.Label(
            welcome_frame,
            text=f"Hello, {self.user.get('full_name', 'Customer')}!",
            bg="#252932",
            fg="#FFC400",
            font=("Arial", 21, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 8))

        tk.Label(
            welcome_frame,
            text="Ready for your next journey? Book a taxi easily "
                 "and travel with confidence.",
            bg="#252932",
            fg="white",
            font=("Arial", 11),
            wraplength=650,
            justify="left"
        ).pack(anchor="w", padx=25, pady=(0, 25))

        self.create_yellow_button(
            self.content_frame,
            "BOOK A TAXI",
            lambda: self.show_page("Book a Taxi"),
            anchor="w",
            padx=35,
            pady=15,
            ipadx=20,
            ipady=10
        )

        self.create_yellow_button(
            self.content_frame,
            "VIEW MY BOOKINGS",
            lambda: self.show_page("My Bookings"),
            anchor="w",
            padx=35,
            pady=10,
            ipadx=20,
            ipady=10
        )

    # =================================
    # BOOK A TAXI PAGE
    # =================================

    def show_booking_page(self):

        self.pickup_location = None
        self.destination_location = None
        self.route_data = None
        self.estimated_fare = None
        self.map_selection_mode = None

        self.pickup_results = []
        self.destination_results = []

        tk.Label(
            self.content_frame,
            text="Book a Taxi",
            bg="#111318",
            fg="white",
            font=("Arial", 25, "bold")
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            self.content_frame,
            text="Complete all required fields to book your journey.",
            bg="#111318",
            fg="#B8BBC4",
            font=("Arial", 11)
        ).pack(anchor="w", padx=25, pady=(0, 15))

        main_frame = tk.Frame(
            self.content_frame,
            bg="#111318"
        )

        main_frame.pack(
            fill="x",
            padx=20,
            pady=5,
            anchor="n"
        )

        # ---------------------------------
        # LEFT SIDE - BOOKING FORM
        # ---------------------------------

        form_frame = tk.Frame(
            main_frame,
            bg="#252932",
            width=370
        )

        form_frame.pack(
            side="left",
            fill="y",
            padx=(0, 12),
            anchor="n"
        )

        # IMPORTANT:
        # Allow the form to expand to fit ALL buttons and fields.
        form_frame.pack_propagate(True)

        tk.Label(
            form_frame,
            text="JOURNEY DETAILS",
            bg="#252932",
            fg="#FFC400",
            font=("Arial", 13, "bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 15)
        )

        # ---------------------------------
        # PICKUP LOCATION
        # ---------------------------------

        tk.Label(
            form_frame,
            text="PICKUP LOCATION *",
            bg="#252932",
            fg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=18, pady=(5, 5))

        self.pickup_entry = tk.Entry(
            form_frame,
            font=("Arial", 10),
            bg="#373D49",
            fg="white",
            insertbackground="white",
            relief="flat"
        )

        self.pickup_entry.pack(
            fill="x",
            padx=18,
            ipady=9
        )

        self.create_yellow_button(
            form_frame,
            "SEARCH PICKUP",
            lambda: self.search_location("pickup"),
            anchor="w",
            padx=18,
            pady=8,
            ipadx=8,
            ipady=5
        )

        self.pickup_combo = ttk.Combobox(
            form_frame,
            state="readonly",
            font=("Arial", 9)
        )

        self.pickup_combo.pack(
            fill="x",
            padx=18,
            pady=(0, 8)
        )

        self.pickup_combo.bind(
            "<<ComboboxSelected>>",
            self.select_pickup
        )

        self.create_yellow_button(
            form_frame,
            "SELECT PICKUP ON MAP",
            lambda: self.set_map_selection_mode("pickup"),
            anchor="w",
            padx=18,
            pady=(0, 15),
            ipadx=8,
            ipady=5
        )

        # ---------------------------------
        # DESTINATION
        # ---------------------------------

        tk.Label(
            form_frame,
            text="DESTINATION *",
            bg="#252932",
            fg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=18, pady=(5, 5))

        self.destination_entry = tk.Entry(
            form_frame,
            font=("Arial", 10),
            bg="#373D49",
            fg="white",
            insertbackground="white",
            relief="flat"
        )

        self.destination_entry.pack(
            fill="x",
            padx=18,
            ipady=9
        )

        self.create_yellow_button(
            form_frame,
            "SEARCH DESTINATION",
            lambda: self.search_location("destination"),
            anchor="w",
            padx=18,
            pady=8,
            ipadx=8,
            ipady=5
        )

        self.destination_combo = ttk.Combobox(
            form_frame,
            state="readonly",
            font=("Arial", 9)
        )

        self.destination_combo.pack(
            fill="x",
            padx=18,
            pady=(0, 8)
        )

        self.destination_combo.bind(
            "<<ComboboxSelected>>",
            self.select_destination
        )

        self.create_yellow_button(
            form_frame,
            "SELECT DESTINATION ON MAP",
            lambda: self.set_map_selection_mode("destination"),
            anchor="w",
            padx=18,
            pady=(0, 15),
            ipadx=8,
            ipady=5
        )

        # ---------------------------------
        # BOOKING DATE
        # ---------------------------------

        tk.Label(
            form_frame,
            text="BOOKING DATE * (YYYY-MM-DD)",
            bg="#252932",
            fg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=18, pady=(5, 5))

        self.date_entry = tk.Entry(
            form_frame,
            font=("Arial", 10),
            bg="#373D49",
            fg="white",
            insertbackground="white",
            relief="flat"
        )

        self.date_entry.pack(
            fill="x",
            padx=18,
            ipady=9
        )

        tk.Label(
            form_frame,
            text="Example: 2026-12-25",
            bg="#252932",
            fg="#AEB4C0",
            font=("Arial", 8)
        ).pack(anchor="w", padx=18, pady=(3, 10))

        # ---------------------------------
        # BOOKING TIME
        # ---------------------------------

        tk.Label(
            form_frame,
            text="PICKUP TIME * (24-HOUR FORMAT)",
            bg="#252932",
            fg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=18, pady=(5, 5))

        self.time_entry = tk.Entry(
            form_frame,
            font=("Arial", 10),
            bg="#373D49",
            fg="white",
            insertbackground="white",
            relief="flat"
        )

        self.time_entry.pack(
            fill="x",
            padx=18,
            ipady=9
        )

        tk.Label(
            form_frame,
            text="Example: 14:30",
            bg="#252932",
            fg="#AEB4C0",
            font=("Arial", 8)
        ).pack(anchor="w", padx=18, pady=(3, 12))

        # ---------------------------------
        # CALCULATE JOURNEY BUTTON
        # ---------------------------------

        self.create_yellow_button(
            form_frame,
            "CALCULATE JOURNEY",
            self.calculate_journey,
            fill="x",
            padx=18,
            pady=10,
            ipady=10
        )

        # ---------------------------------
        # JOURNEY SUMMARY
        # ---------------------------------

        tk.Label(
            form_frame,
            text="JOURNEY SUMMARY",
            bg="#252932",
            fg="#FFC400",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=18, pady=(12, 10))

        self.distance_label = tk.Label(
            form_frame,
            text="Distance: Not calculated",
            bg="#252932",
            fg="white",
            font=("Arial", 10)
        )

        self.distance_label.pack(
            anchor="w",
            padx=18,
            pady=5
        )

        self.duration_label = tk.Label(
            form_frame,
            text="Estimated travel time: Not calculated",
            bg="#252932",
            fg="white",
            font=("Arial", 10)
        )

        self.duration_label.pack(
            anchor="w",
            padx=18,
            pady=5
        )

        self.fare_label = tk.Label(
            form_frame,
            text="Estimated fare: NPR --",
            bg="#252932",
            fg="#FFC400",
            font=("Arial", 14, "bold")
        )

        self.fare_label.pack(
            anchor="w",
            padx=18,
            pady=(8, 15)
        )

        # ---------------------------------
        # CONFIRM BOOKING BUTTON
        # ---------------------------------

        button_text = (
            "UPDATE BOOKING"
            if self.editing_booking_id
            else "CONFIRM BOOKING"
        )

        self.confirm_button = tk.Button(
            form_frame,
            text=button_text,
            command=self.confirm_booking,
            bg=self.BUTTON_BG,
            fg=self.BUTTON_FG,
            activebackground=self.BUTTON_ACTIVE_BG,
            activeforeground=self.BUTTON_FG,
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            bd=0,
            highlightthickness=0,
            state="disabled"
        )

        self.confirm_button.pack(
            fill="x",
            padx=18,
            pady=(0, 20),
            ipady=11
        )

        # ---------------------------------
        # RIGHT SIDE - MAP
        # ---------------------------------

        map_frame = tk.Frame(
            main_frame,
            bg="#252932"
        )

        map_frame.pack(
            side="right",
            fill="both",
            expand=True
        )

        tk.Label(
            map_frame,
            text="YOUR JOURNEY MAP",
            bg="#252932",
            fg="#FFC400",
            font=("Arial", 12, "bold")
        ).pack(
            anchor="w",
            padx=12,
            pady=10
        )

        self.map_widget = tkintermapview.TkinterMapView(
            map_frame,
            corner_radius=0,
            height=550
        )

        self.map_widget.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 8)
        )

        self.map_widget.set_position(27.7172, 85.3240)
        self.map_widget.set_zoom(12)

        self.map_widget.add_left_click_map_command(
            self.on_map_click
        )

        self.map_instruction = tk.Label(
            map_frame,
            text="Select pickup or destination above, "
                 "then click the map.",
            bg="#252932",
            fg="#FFC400",
            font=("Arial", 9),
            wraplength=450
        )

        self.map_instruction.pack(
            padx=10,
            pady=5
        )

        tk.Label(
            map_frame,
            text="Map data © OpenStreetMap contributors",
            bg="#252932",
            fg="#B8BBC4",
            font=("Arial", 8)
        ).pack(anchor="e", padx=10, pady=(0, 5))

        if self.editing_booking_id:
            self.load_editing_details()

    # =================================
    # SEARCH LOCATIONS
    # =================================

    def search_location(self, location_type):

        if location_type == "pickup":

            search_text = self.pickup_entry.get().strip()
            combo = self.pickup_combo

        else:

            search_text = self.destination_entry.get().strip()
            combo = self.destination_combo

        if not search_text:

            messagebox.showwarning(
                "Missing Location",
                "Please enter a location to search.",
                parent=self.window
            )

            return

        try:

            self.window.config(cursor="watch")
            self.window.update_idletasks()

            results = self.location_service.search_location(
                search_text
            )

        except Exception as error:

            messagebox.showerror(
                "Location Search Error",
                str(error),
                parent=self.window
            )

            return

        finally:

            self.window.config(cursor="")

        if not results:

            messagebox.showinfo(
                "No Results",
                "No matching locations were found. "
                "Please try another search.",
                parent=self.window
            )

            return

        if location_type == "pickup":
            self.pickup_results = results
        else:
            self.destination_results = results

        combo["values"] = [
            location["display_name"] for location in results
        ]

        combo.current(0)

        if location_type == "pickup":
            self.select_pickup()
        else:
            self.select_destination()

    # =================================
    # SELECT PICKUP
    # =================================

    def select_pickup(self, event=None):

        selected_name = self.pickup_combo.get()

        for location in self.pickup_results:

            if location["display_name"] == selected_name:

                self.pickup_location = location

                self.pickup_entry.delete(0, tk.END)
                self.pickup_entry.insert(
                    0, location["display_name"]
                )

                self.map_widget.set_position(
                    location["latitude"],
                    location["longitude"]
                )

                self.map_widget.set_zoom(15)

                break

        self.reset_route()
        self.draw_location_markers()

    # =================================
    # SELECT DESTINATION
    # =================================

    def select_destination(self, event=None):

        selected_name = self.destination_combo.get()

        for location in self.destination_results:

            if location["display_name"] == selected_name:

                self.destination_location = location

                self.destination_entry.delete(0, tk.END)
                self.destination_entry.insert(
                    0, location["display_name"]
                )

                self.map_widget.set_position(
                    location["latitude"],
                    location["longitude"]
                )

                self.map_widget.set_zoom(15)

                break

        self.reset_route()
        self.draw_location_markers()

    # =================================
    # MAP SELECTION
    # =================================

    def set_map_selection_mode(self, location_type):

        self.map_selection_mode = location_type

        if location_type == "pickup":

            self.map_instruction.config(
                text="PICKUP MODE: Click your pickup point on the map."
            )

        else:

            self.map_instruction.config(
                text="DESTINATION MODE: Click your destination "
                     "point on the map."
            )

    def on_map_click(self, coordinates):

        if not self.map_selection_mode:

            messagebox.showinfo(
                "Select Location Type",
                "Please select either pickup or destination "
                "before clicking the map.",
                parent=self.window
            )

            return

        latitude, longitude = coordinates
        location_type = self.map_selection_mode

        try:

            self.window.config(cursor="watch")
            self.window.update_idletasks()

            address = self.location_service.reverse_geocode(
                latitude,
                longitude
            )

        except Exception as error:

            messagebox.showerror(
                "Map Selection Error",
                str(error),
                parent=self.window
            )

            return

        finally:

            self.window.config(cursor="")

        if not address:

            messagebox.showerror(
                "Address Not Found",
                "Unable to find a readable address. "
                "Please try another map location.",
                parent=self.window
            )

            return

        selected_location = {
            "display_name": address,
            "latitude": float(latitude),
            "longitude": float(longitude)
        }

        if location_type == "pickup":

            self.pickup_location = selected_location

            self.pickup_entry.delete(0, tk.END)
            self.pickup_entry.insert(0, address)

            self.pickup_combo.set("Map selected location")

        else:

            self.destination_location = selected_location

            self.destination_entry.delete(0, tk.END)
            self.destination_entry.insert(0, address)

            self.destination_combo.set("Map selected location")

        self.map_selection_mode = None

        self.map_instruction.config(
            text=f"Selected address: {address}"
        )

        self.reset_route()
        self.draw_location_markers()

    # =================================
    # DRAW MARKERS
    # =================================

    def draw_location_markers(self):

        self.map_widget.delete_all_marker()
        self.map_widget.delete_all_path()

        if self.pickup_location:

            self.map_widget.set_marker(
                self.pickup_location["latitude"],
                self.pickup_location["longitude"],
                text="Pickup"
            )

        if self.destination_location:

            self.map_widget.set_marker(
                self.destination_location["latitude"],
                self.destination_location["longitude"],
                text="Destination"
            )

    # =================================
    # RESET ROUTE
    # =================================

    def reset_route(self):

        self.route_data = None
        self.estimated_fare = None

        self.distance_label.config(
            text="Distance: Not calculated"
        )

        self.duration_label.config(
            text="Estimated travel time: Not calculated"
        )

        self.fare_label.config(
            text="Estimated fare: NPR --"
        )

        self.confirm_button.config(
            state="disabled"
        )

    # =================================
    # VALIDATE BOOKING DATE AND TIME
    # =================================

    def validate_booking_datetime(self):

        date_text = self.date_entry.get().strip()
        time_text = self.time_entry.get().strip()

        try:

            booking_date = datetime.strptime(
                date_text,
                "%Y-%m-%d"
            ).date()

        except ValueError:

            messagebox.showwarning(
                "Invalid Date",
                "Enter the booking date in YYYY-MM-DD format.",
                parent=self.window
            )

            return None

        try:

            booking_time = datetime.strptime(
                time_text,
                "%H:%M"
            ).time()

        except ValueError:

            messagebox.showwarning(
                "Invalid Time",
                "Enter the pickup time in HH:MM format.",
                parent=self.window
            )

            return None

        if booking_date < date.today():

            messagebox.showwarning(
                "Invalid Date",
                "You cannot book a taxi for a past date.",
                parent=self.window
            )

            return None

        booking_datetime = datetime.combine(
            booking_date,
            booking_time
        )

        if booking_datetime <= datetime.now():

            messagebox.showwarning(
                "Invalid Time",
                "Please select a future date and time.",
                parent=self.window
            )

            return None

        return booking_date, booking_time

    # =================================
    # CALCULATE JOURNEY
    # =================================

    def calculate_journey(self):

        if not self.pickup_location or not self.destination_location:

            messagebox.showwarning(
                "Missing Information",
                "Please select both pickup and destination locations.",
                parent=self.window
            )

            return

        if (
            self.pickup_location["latitude"]
            == self.destination_location["latitude"]
            and
            self.pickup_location["longitude"]
            == self.destination_location["longitude"]
        ):

            messagebox.showwarning(
                "Invalid Journey",
                "Pickup and destination cannot be the same.",
                parent=self.window
            )

            return

        schedule = self.validate_booking_datetime()

        if schedule is None:
            return

        try:

            self.window.config(cursor="watch")
            self.window.update_idletasks()

            route = self.route_service.calculate_route(
                self.pickup_location["latitude"],
                self.pickup_location["longitude"],
                self.destination_location["latitude"],
                self.destination_location["longitude"]
            )

        except Exception as error:

            messagebox.showerror(
                "Route Error",
                str(error),
                parent=self.window
            )

            return

        finally:

            self.window.config(cursor="")

        if not route:

            messagebox.showerror(
                "Route Error",
                "Unable to calculate the journey. Please try again.",
                parent=self.window
            )

            return

        self.route_data = route

        self.estimated_fare = self.fare_calculator.calculate_fare(
            route["distance_km"]
        )

        self.distance_label.config(
            text=f"Distance: {route['distance_km']} km"
        )

        self.duration_label.config(
            text=f"Estimated travel time: "
                 f"{route['duration_minutes']} minutes"
        )

        self.fare_label.config(
            text=f"Estimated fare: NPR {self.estimated_fare:.2f}"
        )

        # Draw the road route

        self.map_widget.delete_all_marker()
        self.map_widget.delete_all_path()

        route_positions = [
            (latitude, longitude)
            for longitude, latitude in route["route_coordinates"]
        ]

        self.map_widget.set_path(
            route_positions,
            color="#FFC400",
            width=5
        )

        self.map_widget.set_marker(
            self.pickup_location["latitude"],
            self.pickup_location["longitude"],
            text="Pickup"
        )

        self.map_widget.set_marker(
            self.destination_location["latitude"],
            self.destination_location["longitude"],
            text="Destination"
        )

        self.map_widget.fit_bounding_box(
            (
                self.destination_location["latitude"],
                self.destination_location["longitude"]
            ),
            (
                self.pickup_location["latitude"],
                self.pickup_location["longitude"]
            )
        )

        self.confirm_button.config(
            state="normal"
        )

    # =================================
    # CONFIRM OR UPDATE BOOKING
    # =================================

    def confirm_booking(self):

        if not self.route_data or self.estimated_fare is None:

            messagebox.showwarning(
                "Calculate Journey",
                "Please calculate your journey first.",
                parent=self.window
            )

            return

        schedule = self.validate_booking_datetime()

        if schedule is None:
            return

        booking_date, booking_time = schedule

        pickup_address = self.pickup_location["display_name"]
        destination_address = self.destination_location["display_name"]

        action = (
            "update this booking"
            if self.editing_booking_id
            else "confirm this booking"
        )

        confirm = messagebox.askyesno(
            "Review Booking",
            f"PICKUP:\n{pickup_address}\n\n"
            f"DESTINATION:\n{destination_address}\n\n"
            f"DATE: {booking_date}\n"
            f"TIME: {booking_time.strftime('%H:%M')}\n\n"
            f"DISTANCE: {self.route_data['distance_km']} km\n"
            f"ESTIMATED TRAVEL TIME: "
            f"{self.route_data['duration_minutes']} minutes\n"
            f"ESTIMATED FARE: NPR {self.estimated_fare:.2f}\n\n"
            f"Do you want to {action}?",
            parent=self.window
        )

        if not confirm:
            return

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:
                raise Exception("Unable to connect to the database.")

            cursor = connection.cursor()

            if self.editing_booking_id:

                query = """
                    UPDATE bookings
                    SET
                        pickup_address = %s,
                        dropoff_address = %s,
                        booking_date = %s,
                        booking_time = %s,
                        journey_distance = %s,
                        journey_duration_minutes = %s,
                        estimated_fare = %s
                    WHERE booking_id = %s
                    AND customer_id = %s
                    AND booking_status = 'Pending'
                """

                values = (
                    pickup_address,
                    destination_address,
                    booking_date,
                    booking_time,
                    self.route_data["distance_km"],
                    self.route_data["duration_minutes"],
                    self.estimated_fare,
                    self.editing_booking_id,
                    self.user["user_id"]
                )

                cursor.execute(query, values)

                if cursor.rowcount == 0:

                    connection.rollback()

                    messagebox.showwarning(
                        "Update Failed",
                        "This booking is no longer available for editing.",
                        parent=self.window
                    )

                    return

                connection.commit()

                messagebox.showinfo(
                    "Booking Updated",
                    "Your booking has been updated successfully.",
                    parent=self.window
                )

                self.editing_booking_id = None

            else:

                query = """
                    INSERT INTO bookings (
                        customer_id,
                        pickup_address,
                        dropoff_address,
                        booking_date,
                        booking_time,
                        journey_distance,
                        journey_duration_minutes,
                        estimated_fare,
                        booking_status
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """

                values = (
                    self.user["user_id"],
                    pickup_address,
                    destination_address,
                    booking_date,
                    booking_time,
                    self.route_data["distance_km"],
                    self.route_data["duration_minutes"],
                    self.estimated_fare,
                    "Pending"
                )

                cursor.execute(query, values)
                connection.commit()

                booking_id = cursor.lastrowid

                messagebox.showinfo(
                    "Booking Successful",
                    f"Your taxi booking has been submitted!\n\n"
                    f"Booking ID: {booking_id}\n"
                    f"Status: Pending\n"
                    f"Date: {booking_date}\n"
                    f"Time: {booking_time.strftime('%H:%M')}\n"
                    f"Estimated fare: NPR {self.estimated_fare:.2f}\n\n"
                    "Please wait for the administrator to assign a driver.",
                    parent=self.window
                )

            self.show_page("My Bookings")

        except Exception as error:

            if connection:
                connection.rollback()

            messagebox.showerror(
                "Booking Error",
                str(error),
                parent=self.window
            )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # =================================
    # MY BOOKINGS PAGE
    # =================================

    def show_my_bookings(self):

        tk.Label(
            self.content_frame,
            text="My Bookings",
            bg="#111318",
            fg="white",
            font=("Arial", 25, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 10))

        tk.Label(
            self.content_frame,
            text="View, update or cancel your pending bookings.",
            bg="#111318",
            fg="#B8BBC4",
            font=("Arial", 10)
        ).pack(anchor="w", padx=25, pady=(0, 15))

        table_frame = tk.Frame(
            self.content_frame,
            bg="#252932"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        columns = (
            "booking_id",
            "pickup",
            "destination",
            "date",
            "time",
            "distance",
            "fare",
            "status"
        )

        style = ttk.Style()

        style.configure(
            "Treeview",
            background="#252932",
            foreground="white",
            fieldbackground="#252932",
            rowheight=35
        )

        style.configure(
            "Treeview.Heading",
            background="#FFE699",
            foreground="#252525",
            font=("Arial", 9, "bold")
        )

        self.booking_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10
        )

        headings = {
            "booking_id": "ID",
            "pickup": "Pickup",
            "destination": "Destination",
            "date": "Date",
            "time": "Time",
            "distance": "Distance",
            "fare": "Fare (NPR)",
            "status": "Status"
        }

        widths = {
            "booking_id": 50,
            "pickup": 160,
            "destination": 160,
            "date": 90,
            "time": 65,
            "distance": 75,
            "fare": 85,
            "status": 85
        }

        for column in columns:

            self.booking_tree.heading(
                column,
                text=headings[column]
            )

            self.booking_tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.booking_tree.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.booking_tree.xview
        )

        self.booking_tree.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.booking_tree.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal_scrollbar.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Action buttons

        button_frame = tk.Frame(
            self.content_frame,
            bg="#111318"
        )

        button_frame.pack(
            anchor="w",
            padx=25,
            pady=15
        )

        self.create_yellow_button(
            button_frame,
            "UPDATE SELECTED BOOKING",
            self.edit_selected_booking,
            side="left",
            padx=5,
            pady=5,
            ipady=8
        )

        self.create_yellow_button(
            button_frame,
            "CANCEL SELECTED BOOKING",
            self.cancel_selected_booking,
            side="left",
            padx=5,
            pady=5,
            ipady=8
        )

        self.create_yellow_button(
            button_frame,
            "REFRESH",
            lambda: self.show_page("My Bookings"),
            side="left",
            padx=5,
            pady=5,
            ipady=8
        )

        self.load_customer_bookings()

    # =================================
    # LOAD BOOKINGS FROM DATABASE
    # =================================

    def load_customer_bookings(self):

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:
                raise Exception("Unable to connect to database.")

            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    booking_id,
                    pickup_address,
                    dropoff_address,
                    booking_date,
                    booking_time,
                    journey_distance,
                    estimated_fare,
                    booking_status
                FROM bookings
                WHERE customer_id = %s
                ORDER BY created_at DESC
            """

            cursor.execute(
                query,
                (self.user["user_id"],)
            )

            bookings = cursor.fetchall()

            for booking in bookings:

                booking_date = booking["booking_date"]
                booking_time = booking["booking_time"]

                if booking_date:
                    booking_date = booking_date.strftime("%Y-%m-%d")

                if booking_time:
                    booking_time = str(booking_time)[:5]

                self.booking_tree.insert(
                    "",
                    "end",
                    values=(
                        booking["booking_id"],
                        booking["pickup_address"],
                        booking["dropoff_address"],
                        booking_date or "Not set",
                        booking_time or "Not set",
                        booking["journey_distance"],
                        booking["estimated_fare"],
                        booking["booking_status"]
                    )
                )

            if not bookings:

                tk.Label(
                    self.content_frame,
                    text="You have not made any bookings yet.",
                    bg="#111318",
                    fg="#B8BBC4",
                    font=("Arial", 11)
                ).pack(anchor="w", padx=25, pady=15)

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.window
            )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # =================================
    # GET SELECTED BOOKING
    # =================================

    def get_selected_booking_id(self):

        selected = self.booking_tree.selection()

        if not selected:

            messagebox.showwarning(
                "Select Booking",
                "Please select a booking from the table first.",
                parent=self.window
            )

            return None

        values = self.booking_tree.item(
            selected[0],
            "values"
        )

        return int(values[0])

    # =================================
    # EDIT SELECTED BOOKING
    # =================================

    def edit_selected_booking(self):

        booking_id = self.get_selected_booking_id()

        if booking_id is None:
            return

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:
                raise Exception("Unable to connect to database.")

            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT booking_id
                FROM bookings
                WHERE booking_id = %s
                AND customer_id = %s
                AND booking_status = 'Pending'
                """,
                (booking_id, self.user["user_id"])
            )

            booking = cursor.fetchone()

            if not booking:

                messagebox.showwarning(
                    "Cannot Update",
                    "Only pending bookings can be updated.",
                    parent=self.window
                )

                return

            self.editing_booking_id = booking_id

            self.show_page("Book a Taxi")

        except Exception as error:

            messagebox.showerror(
                "Update Error",
                str(error),
                parent=self.window
            )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # =================================
    # LOAD EDITING DETAILS
    # =================================

    def load_editing_details(self):

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:
                raise Exception("Unable to connect to database.")

            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT *
                FROM bookings
                WHERE booking_id = %s
                AND customer_id = %s
                AND booking_status = 'Pending'
                """,
                (self.editing_booking_id, self.user["user_id"])
            )

            booking = cursor.fetchone()

            if not booking:
                raise Exception("This booking is no longer editable.")

            self.pickup_entry.insert(
                0,
                booking["pickup_address"]
            )

            self.destination_entry.insert(
                0,
                booking["dropoff_address"]
            )

            if booking["booking_date"]:

                self.date_entry.insert(
                    0,
                    booking["booking_date"].strftime("%Y-%m-%d")
                )

            if booking["booking_time"]:

                self.time_entry.insert(
                    0,
                    str(booking["booking_time"])[:5]
                )

            messagebox.showinfo(
                "Update Booking",
                "Your previous booking details have been loaded.\n\n"
                "Please search and select both locations again "
                "or choose them on the map. Then calculate "
                "the journey before saving your changes.",
                parent=self.window
            )

        except Exception as error:

            messagebox.showerror(
                "Booking Error",
                str(error),
                parent=self.window
            )

            self.editing_booking_id = None
            self.show_page("My Bookings")

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # =================================
    # CANCEL SELECTED BOOKING
    # =================================

    def cancel_selected_booking(self):

        booking_id = self.get_selected_booking_id()

        if booking_id is None:
            return

        confirm = messagebox.askyesno(
            "Cancel Booking",
            f"Are you sure you want to cancel booking #{booking_id}?",
            parent=self.window
        )

        if not confirm:
            return

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:
                raise Exception("Unable to connect to database.")

            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE bookings
                SET booking_status = 'Cancelled'
                WHERE booking_id = %s
                AND customer_id = %s
                AND booking_status = 'Pending'
                """,
                (booking_id, self.user["user_id"])
            )

            if cursor.rowcount == 0:

                connection.rollback()

                messagebox.showwarning(
                    "Cannot Cancel",
                    "Only pending bookings can be cancelled.",
                    parent=self.window
                )

                return

            connection.commit()

            messagebox.showinfo(
                "Booking Cancelled",
                f"Booking #{booking_id} has been cancelled.",
                parent=self.window
            )

            self.show_page("My Bookings")

        except Exception as error:

            if connection:
                connection.rollback()

            messagebox.showerror(
                "Cancellation Error",
                str(error),
                parent=self.window
            )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # =================================
    # CUSTOMER PROFILE
    # =================================

    def show_profile_page(self):

        tk.Label(
            self.content_frame,
            text="My Profile",
            bg="#111318",
            fg="white",
            font=("Arial", 25, "bold")
        ).pack(
            anchor="w",
            padx=35,
            pady=(40, 25)
        )

        details = [
            ("Full Name", self.user.get("full_name", "Not available")),
            ("Email Address", self.user.get("email", "Not available")),
            ("Account Role", self.user.get("role", "Customer")),
            ("User ID", str(self.user.get("user_id", "Not available")))
        ]

        for label, value in details:

            row = tk.Frame(
                self.content_frame,
                bg="#252932"
            )

            row.pack(
                fill="x",
                padx=35,
                pady=7
            )

            tk.Label(
                row,
                text=label,
                bg="#252932",
                fg="#FFC400",
                font=("Arial", 11, "bold"),
                width=18,
                anchor="w"
            ).pack(
                side="left",
                padx=15,
                pady=15
            )

            tk.Label(
                row,
                text=value,
                bg="#252932",
                fg="white",
                font=("Arial", 11)
            ).pack(
                side="left",
                padx=10
            )

    # =================================
    # LOGOUT
    # =================================

    def logout(self):

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to log out?",
            parent=self.window
        )

        if confirm:

            self.disable_mousewheel()
            self.window.destroy()
            self.logout_callback()
