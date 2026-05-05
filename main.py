import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "weather_data.json"

class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary (Дневник погоды)")
        self.root.geometry("850x520")
        self.records = []
        self.load_data()
        self.setup_ui()
        self.update_table()

    def setup_ui(self):
        # --- Блок ввода ---
        input_frame = ttk.LabelFrame(self.root, text="Добавить запись")
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Дата (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.date_entry = ttk.Entry(input_frame)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Температура (°C):").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.temp_entry = ttk.Entry(input_frame)
        self.temp_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Описание:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.desc_entry = ttk.Entry(input_frame)
        self.desc_entry.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Осадки:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.precip_var = tk.StringVar(value="Нет")
        precip_combo = ttk.Combobox(input_frame, textvariable=self.precip_var, values=["Да", "Нет"], state="readonly")
        precip_combo.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(input_frame, text="Добавить запись", command=self.add_record).grid(row=2, column=3, padx=5, pady=5)

        # --- Блок фильтрации ---
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация")
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="По дате (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5)
        self.filter_date_entry = ttk.Entry(filter_frame)
        self.filter_date_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(filter_frame, text="Температура выше (> °C):").grid(row=0, column=2, padx=5, pady=5)
        self.filter_temp_entry = ttk.Entry(filter_frame)
        self.filter_temp_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filters).grid(row=0, column=4, padx=5, pady=5)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filters).grid(row=0, column=5, padx=5, pady=5)

        # --- Таблица ---
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("id", "date", "temp", "desc", "precip")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура (°C)")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("precip", text="Осадки")
        self.tree.column("id", width=50)
        self.tree.column("date", width=110)
        self.tree.column("temp", width=90)
        self.tree.column("desc", width=400)
        self.tree.column("precip", width=80)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # --- Кнопки сохранения/загрузки ---
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(bottom_frame, text="Сохранить в JSON", command=self.save_data).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="Загрузить из JSON", command=self.load_data).pack(side="left", padx=5)

    def validate_inputs(self):
        date_str = self.date_entry.get().strip()
        temp_str = self.temp_entry.get().strip()
        desc_str = self.desc_entry.get().strip()

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Дата должна быть в формате YYYY-MM-DD")
            return False

        try:
            float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Температура должна быть числом (целым или дробным)")
            return False

        if not desc_str:
            messagebox.showerror("Ошибка ввода", "Поле описания не может быть пустым")
            return False

        return True

    def add_record(self):
        if not self.validate_inputs():
            return

        record = {
            "id": len(self.records) + 1,
            "date": self.date_entry.get().strip(),
            "temp": float(self.temp_entry.get().strip()),
            "desc": self.desc_entry.get().strip(),
            "precip": self.precip_var.get()
        }
        self.records.append(record)
        self.save_data()  # Автосохранение
        self.update_table()
        self.clear_inputs()
        messagebox.showinfo("Успех", "Запись успешно добавлена!")

    def clear_inputs(self):
        self.date_entry.delete(0, tk.END)
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precip_var.set("Нет")

    def apply_filters(self):
        filter_date = self.filter_date_entry.get().strip()
        filter_temp_str = self.filter_temp_entry.get().strip()

        filtered = self.records.copy()

        if filter_date:
            try:
                datetime.strptime(filter_date, "%Y-%m-%d")
                filtered = [r for r in filtered if r["date"] == filter_date]
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты в фильтре (YYYY-MM-DD)")
                return

        if filter_temp_str:
            try:
                threshold = float(filter_temp_str)
                filtered = [r for r in filtered if r["temp"] > threshold]
            except ValueError:
                messagebox.showerror("Ошибка", "Температура в фильтре должна быть числом")
                return

        self.update_table(filtered)

    def reset_filters(self):
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.update_table()

    def update_table(self, data=None):
        for i in self.tree.get_children():
            self.tree.delete(i)
        display_data = data if data is not None else self.records
        for record in display_data:
            self.tree.insert("", tk.END, values=(
                record["id"], record["date"], record["temp"], record["desc"], record["precip"]
            ))

    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.records, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            self.records = []
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.records = json.load(f)
            self.update_table()
        except Exception as e:
            messagebox.showerror("Ошибка загрузки", str(e))
            self.records = []

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()