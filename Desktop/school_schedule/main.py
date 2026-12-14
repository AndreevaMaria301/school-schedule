import tkinter as tk
import storage
from ui.main_window import MainWindow


def main():
    storage.load()          
    root = tk.Tk()
    root.title("Расписание уроков")
    root.geometry("1100x650")
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
