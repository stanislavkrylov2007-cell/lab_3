"""Логика тренировки без зависимости от графического интерфейса."""

TEXTS = [
    ("Разминка", "мяч летит через сетку"),
    ("Предложение", "Игрок принял подачу и точно передал мяч."),
    ("Числа и знаки", "В 18:30 начался матч. Счёт первой партии - 25:21."),
    ("English", "Practice makes progress. Keep your eyes on the ball."),
]


class Lesson:
    def __init__(self, text):
        if not text:
            raise ValueError("Нужен непустой текст.")
        self.text = text
        self.pos = self.errors = 0
        self.start = self.finish = None
        self.wrong = False

    @property
    def done(self):
        return self.pos == len(self.text)

    def press(self, char, now):
        # Служебные клавиши и вставка строки не являются попытками.
        if self.done or len(char) != 1 or not char.isprintable():
            return
        if self.start is None:
            self.start = now
        self.wrong = char != self.text[self.pos]
        if self.wrong:
            self.errors += 1
        else:
            self.pos += 1
            if self.done:
                self.finish = now

    def stats(self, now):
        end = self.finish if self.done else now
        seconds = 0 if self.start is None else max(0, end - self.start)
        tries = self.pos + self.errors
        accuracy = self.pos * 100 / tries if tries else None
        # До первой секунды оценка скорости слишком нестабильна.
        speed = round(self.pos * 60 / seconds) if seconds >= 1 else 0
        return seconds, speed, accuracy, self.errors
