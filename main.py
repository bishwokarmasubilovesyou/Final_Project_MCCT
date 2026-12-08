
from tkinter import Tk
from login import LoginWindow


def main():

    # Create the main application window
    root = Tk()

    # Open the login screen
    app = LoginWindow(root)

    # Keep the application running
    root.mainloop()


if __name__ == "__main__":
    main()
