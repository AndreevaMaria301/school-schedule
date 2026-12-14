from tkinter import ttk
from .refs_tab import RefTab
from .schedule_tab import ScheduleTab


class MainWindow(ttk.Frame):
    def __init__(self, root):
        super().__init__(root)
        self.pack(fill="both", expand=True)
        self.root = root

        style = ttk.Style()
        style.theme_use("clam")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=6, pady=6)

        self.schedule_tab = ScheduleTab(notebook)
        notebook.add(self.schedule_tab, text="Расписание")

        self.teachers_tab = RefTab(notebook, "teachers", "ФИО учителя")
        notebook.add(self.teachers_tab, text="Учителя")

        self.subjects_tab = RefTab(notebook, "subjects", "Название предмета")
        notebook.add(self.subjects_tab, text="Предметы")

        self.classes_tab = RefTab(notebook, "classes", "Класс")
        notebook.add(self.classes_tab, text="Классы")

        self.rooms_tab = RefTab(notebook, "rooms", "Номер кабинета")
        notebook.add(self.rooms_tab, text="Кабинеты")
