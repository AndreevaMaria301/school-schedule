import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import storage


class RefTab(ttk.Frame):
    def __init__(self, master, table, title):
        super().__init__(master, padding=10)
        self.table = table
        self.title = title
        self.field = storage.REF_FIELDS[table]

        self.tree = ttk.Treeview(self, columns=("id", self.field),
                                 show="headings", height=15)
        self.tree.heading("id", text="ID")
        self.tree.heading(self.field, text=title)
        self.tree.column("id", width=60, anchor="center")
        self.tree.column(self.field, width=400)
        self.tree.pack(fill="both", expand=True)

        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=8)
        ttk.Button(btns, text="Добавить", command=self.add_item).pack(side="left", padx=4)
        ttk.Button(btns, text="Удалить", command=self.delete_item).pack(side="left", padx=4)
        ttk.Button(btns, text="Обновить", command=self.refresh).pack(side="left", padx=4)

        self.refresh()

    def refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in storage.fetch_all(self.table):
            self.tree.insert("", "end", values=(row["id"], row[self.field]))

    def add_item(self):
        val = simpledialog.askstring("Добавление", f"Введите {self.title}:", parent=self)
        if not val or not val.strip():
            return
        try:
            storage.add_ref(self.table, val.strip())
            self.refresh()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e), parent=self)

    def delete_item(self):
        sel = self.tree.selection()
        if not sel:
            return
        row_id = self.tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Удаление", "Удалить запись?", parent=self):
            storage.delete_ref(self.table, row_id)
            self.refresh()
