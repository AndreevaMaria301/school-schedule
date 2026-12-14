import tkinter as tk
from tkinter import ttk, messagebox
import storage


class LessonDialog(tk.Toplevel):
    def __init__(self, master, class_id, day, lesson, existing=None, on_save=None):
        super().__init__(master)
        self.title("Урок")
        self.resizable(False, False)
        self.class_id = class_id
        self.day = day
        self.lesson = lesson
        self.existing = existing
        self.on_save = on_save

        self.teachers = storage.fetch_all("teachers")
        self.subjects = storage.fetch_all("subjects")
        self.rooms = storage.fetch_all("rooms")

        if not self.teachers or not self.subjects or not self.rooms:
            messagebox.showwarning(
                "Не хватает данных",
                "Сначала заполните справочники учителей, предметов и кабинетов.",
                parent=master,
            )
            self.destroy()
            return

        pad = {"padx": 8, "pady": 4}
        ttk.Label(self, text=f"{storage.DAYS[day]}, урок {lesson}").grid(
            row=0, column=0, columnspan=2, pady=8
        )

        ttk.Label(self, text="Предмет:").grid(row=1, column=0, sticky="e", **pad)
        self.subject_cb = ttk.Combobox(self, state="readonly",
                                       values=[s["name"] for s in self.subjects])
        self.subject_cb.grid(row=1, column=1, **pad)

        ttk.Label(self, text="Учитель:").grid(row=2, column=0, sticky="e", **pad)
        self.teacher_cb = ttk.Combobox(self, state="readonly",
                                       values=[t["full_name"] for t in self.teachers])
        self.teacher_cb.grid(row=2, column=1, **pad)

        ttk.Label(self, text="Кабинет:").grid(row=3, column=0, sticky="e", **pad)
        self.room_cb = ttk.Combobox(self, state="readonly",
                                    values=[r["number"] for r in self.rooms])
        self.room_cb.grid(row=3, column=1, **pad)

        if existing:
            self.subject_cb.set(existing["subject"])
            self.teacher_cb.set(existing["teacher"])
            self.room_cb.set(existing["room"])

        btns = ttk.Frame(self)
        btns.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(btns, text="Сохранить", command=self.save).pack(side="left", padx=6)
        if existing:
            ttk.Button(btns, text="Удалить", command=self.delete).pack(side="left", padx=6)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="left", padx=6)

        self.grab_set()

    def _selected_id(self, combobox, items):
        idx = combobox.current()
        if idx < 0:
            return None
        return items[idx]["id"]

    def save(self):
        subject_id = self._selected_id(self.subject_cb, self.subjects)
        teacher_id = self._selected_id(self.teacher_cb, self.teachers)
        room_id = self._selected_id(self.room_cb, self.rooms)

        if not all([subject_id, teacher_id, room_id]):
            messagebox.showwarning("Внимание", "Выберите предмет, учителя и кабинет", parent=self)
            return

        exclude_id = self.existing["id"] if self.existing else None
        conflicts = storage.check_conflicts(
            self.class_id, teacher_id, room_id,
            self.day, self.lesson, exclude_id=exclude_id,
        )
        if conflicts:
            messagebox.showwarning("Конфликт", "\n".join(conflicts), parent=self)
            return

        storage.save_lesson(
            self.class_id, teacher_id, subject_id, room_id,
            self.day, self.lesson,
            schedule_id=exclude_id,
        )
        if self.on_save:
            self.on_save()
        self.destroy()

    def delete(self):
        if self.existing and messagebox.askyesno("Удаление", "Удалить урок?", parent=self):
            storage.delete_lesson(self.existing["id"])
            if self.on_save:
                self.on_save()
            self.destroy()
