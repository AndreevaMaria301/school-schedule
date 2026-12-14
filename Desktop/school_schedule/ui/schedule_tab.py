import tkinter as tk
from tkinter import ttk
import storage
from .dialogs import LessonDialog


class ScheduleTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=10)
        self.current_class_id = None
        self.classes = []

        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 8))
        ttk.Label(top, text="Класс:").pack(side="left", padx=(0, 6))
        self.class_cb = ttk.Combobox(top, state="readonly", width=15)
        self.class_cb.pack(side="left")
        self.class_cb.bind("<<ComboboxSelected>>", lambda e: self.load_class())
        ttk.Button(top, text="Обновить", command=self.refresh_classes).pack(side="left", padx=8)

        self.tree = ttk.Treeview(
            self,
            columns=["lesson"] + [str(d) for d in storage.DAYS],
            show="headings",
        )
        self.tree.heading("lesson", text="Урок")
        self.tree.column("lesson", width=60, anchor="center")
        for d, name in storage.DAYS.items():
            self.tree.heading(str(d), text=name)
            self.tree.column(str(d), width=150, anchor="center")

        self.tree.tag_configure("odd", background="#f4f6f8")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self.on_double_click)

        self.refresh_classes()

    def refresh_classes(self):
        self.classes = storage.fetch_all("classes")
        self.class_cb["values"] = [c["name"] for c in self.classes]
        if self.classes:
            if self.current_class_id is None:
                self.class_cb.current(0)
            else:
                for i, c in enumerate(self.classes):
                    if c["id"] == self.current_class_id:
                        self.class_cb.current(i)
                        break
            self.load_class()
        else:
            self.current_class_id = None
            self.render({})

    def load_class(self):
        idx = self.class_cb.current()
        if idx < 0:
            return
        self.current_class_id = self.classes[idx]["id"]
        self.render(storage.get_schedule_for_class(self.current_class_id))

    def render(self, schedule_map):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for lesson in storage.LESSONS:
            values = [str(lesson)]
            for d in storage.DAYS:
                row = schedule_map.get((d, lesson))
                values.append(f"{row['subject']} / {row['teacher']}" if row else "")
            tag = "odd" if lesson % 2 == 0 else ""
            self.tree.insert("", "end", iid=str(lesson), values=values, tags=(tag,))

    def on_double_click(self, event):
        if self.current_class_id is None:
            return
        if self.tree.identify("region", event.x, event.y) != "cell":
            return
        col = self.tree.identify_column(event.x)
        row = self.tree.identify_row(event.y)
        if not row or col == "#1":
            return
        day = int(col[1:]) - 1
        lesson = int(row)

        schedule_map = storage.get_schedule_for_class(self.current_class_id)
        existing = schedule_map.get((day, lesson))

        LessonDialog(
            self, self.current_class_id, day, lesson,
            existing=existing, on_save=self.load_class,
        )
