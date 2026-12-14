"""Клавиатурный тренажёр. Запуск: python main.py."""

import tkinter as tk
from time import perf_counter
from tkinter import messagebox

from lesson import TEXTS, Lesson

BG = "#eef2f8"
INK = "#192945"
BLUE = "#315dd4"
HELP = (
    "Выберите упражнение в меню «Тренировка».\n"
    "Переключите раскладку и печатайте по образцу.\n"
    "Учитываются регистр, пробелы и знаки препинания.\n"
    "После ошибки нажмите нужную клавишу без Backspace.\n"
    "Время идёт с первой попытки, в том числе в меню.\n"
    "Повтор и смена текста сбрасывают результат."
)


class Trainer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Клавиатурный тренажёр")
        self.configure(bg=BG)
        self.minsize(480, 380)
        self.resize(960, 500)
        self.make_menu()
        self.heading = tk.Label(self, bg=BG, fg=INK, anchor="w")
        self.heading.pack(fill="x", padx=20, pady=10)

        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", padx=16)
        self.values = []
        for i, name in enumerate(("Время", "Знаков/мин", "Точность", "Ошибки")):
            row.columnconfigure(i, weight=1, uniform="stats")
            card = tk.Frame(row, bg="white")
            card.grid(row=0, column=i, padx=4, sticky="ew")
            tk.Label(card, text=name, bg="white", fg=INK,
                     font=("Arial", -14)).pack(pady=4)
            value = tk.Label(card, bg="white", fg=INK)
            value.pack(pady=4)
            self.values.append(value)

        buttons = tk.Frame(self, bg=BG)
        buttons.pack(side="bottom", fill="x", padx=20, pady=12)
        for label, action in [("Повторить", self.repeat),
                              ("Следующий текст", self.next_text)]:
            tk.Button(buttons, text=label, command=action, bg=BLUE,
                      fg="white", relief="flat", padx=14, pady=8,
                      font=("Arial", -16), takefocus=False).pack(
                          side="left", padx=(0, 10))
        self.tip = tk.Label(self, bg="white", font=("Arial", -16), pady=8)
        self.tip.pack(side="bottom", fill="x", padx=20)
        self.sample = tk.Text(self, bg="white", fg=INK, relief="flat",
                              padx=14, pady=12, wrap="word", height=3,
                              width=1, takefocus=False, cursor="arrow")
        self.sample.pack(fill="both", expand=True, padx=20, pady=(14, 0))
        self.sample.tag_configure("ok", foreground="#138060")
        self.sample.tag_configure("here", background=BLUE, foreground="white")
        self.sample.tag_configure("bad", background="#b13230", foreground="white")
        self.select(0)
        self.bind("<Configure>", self.scale_ui)
        self.bind("<KeyPress>", self.key)
        self.sample.bind("<Button-1>", self.focus_input)
        self.after_idle(self.focus_set)
        self.tick()

    def focus_input(self, event):
        self.focus_set()
        return "break"

    def resize(self, width, height):
        w = min(width, int(self.winfo_screenwidth() * 0.92))
        h = min(height, int(self.winfo_screenheight() * 0.84))
        self.geometry(f"{w}x{h}")

    def scale_ui(self, event):
        if event.widget is not self:
            return
        size = max(17, min(36, event.width // 32, event.height // 16))
        self.heading.config(font=("Arial", -size, "bold"))
        self.sample.config(font=("Courier New", -size))
        self.tip.config(wraplength=event.width - 56)
        for value in self.values:
            value.config(font=("Arial", -min(size, 24), "bold"))
        self.sample.see(f"1.{self.lesson.pos}")

    def make_menu(self):
        bar = tk.Menu(self)
        self.config(menu=bar)
        training = tk.Menu(bar, tearoff=False)
        bar.add_cascade(label="Тренировка", menu=training)
        for i, (name, _) in enumerate(TEXTS):
            training.add_command(label=name, command=lambda n=i: self.select(n))
        training.add_separator()
        training.add_command(label="Повторить", command=self.repeat)
        training.add_command(label="Выход", command=self.destroy)
        window = tk.Menu(bar, tearoff=False)
        bar.add_cascade(label="Окно", menu=window)
        for w, h in [(640, 420), (960, 500), (1200, 680)]:
            window.add_command(label=f"{w} × {h}",
                               command=lambda x=w, y=h: self.resize(x, y))
        bar.add_command(label="Справка", command=self.help_dialog)

    def help_dialog(self):
        messagebox.showinfo("Как тренироваться", HELP, parent=self)
        self.focus_set()

    def repeat(self):
        self.select(self.index)

    def next_text(self):
        self.select((self.index + 1) % len(TEXTS))

    def select(self, index):
        name, text = TEXTS[index]
        self.index = index
        self.lesson = Lesson(text)
        self.heading.config(text=name)
        self.focus_set()
        self.draw()

    def key(self, event):
        self.lesson.press(event.char, perf_counter())
        self.draw()
        return "break"

    def draw(self):
        lesson = self.lesson
        pos = lesson.pos
        self.sample.config(state="normal")
        self.sample.delete("1.0", "end")
        self.sample.insert("end", lesson.text[:pos], ("ok",))
        if lesson.done:
            self.heading.config(text="Готово!")
            hint = "Упражнение завершено. Выберите следующий текст."
        else:
            char = lesson.text[pos]
            tag = "bad" if lesson.wrong else "here"
            self.sample.insert("end", char, (tag,))
            self.sample.insert("end", lesson.text[pos + 1:], ())
            target = "пробел" if char == " " else f"«{char}»"
            hint = ("Ошибка. Нажмите " if lesson.wrong else "Нажмите ") + target
        self.sample.config(state="disabled")
        self.sample.see(f"1.{pos}")
        self.tip.config(text=hint, fg="#b13230" if lesson.wrong else BLUE)
        self.update_stats()

    def update_stats(self):
        sec, speed, acc, errors = self.lesson.stats(perf_counter())
        percent = "—" if acc is None else f"{acc:.1f} %"
        for label, value in zip(self.values, (f"{sec:.1f} с", speed,
                                              percent, errors)):
            label.config(text=str(value).replace(".", ","))

    def tick(self):
        # Один таймер на всё окно: повтор не создаёт лишние циклы.
        self.after(200, self.tick)
        if self.lesson.start is not None and not self.lesson.done:
            self.update_stats()

    def report_callback_exception(self, exc, value, tb):
        messagebox.showerror("Ошибка", f"{value}\nПовторите упражнение.",
                             parent=self)


if __name__ == "__main__":
    try:
        Trainer().mainloop()
    except tk.TclError as error:
        print("Не удалось открыть окно Tk:", error)
