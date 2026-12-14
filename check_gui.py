"""Проверка виджетов на компьютере с графическим дисплеем."""

from types import SimpleNamespace

from main import Trainer

app = Trainer()
try:
    app.update()
    for width, height in [(640, 420), (960, 500), (1200, 680)]:
        app.resize(width, height)
        app.update()
        assert app.sample.winfo_height() > 40
    app.key(SimpleNamespace(char="!"))
    assert app.lesson.errors == 1
    for symbol in app.lesson.text:
        app.key(SimpleNamespace(char=symbol))
    assert app.heading["text"] == "Готово!"
    app.repeat()
    assert app.lesson.start is None
    app.next_text()
    assert app.index == 1
    print("OK")
finally:
    app.destroy()
