"""Проверка параметров сцены и форма запуска."""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass, fields
from math import isfinite
from tkinter import ttk

LABELS = {
    "count": "Число шаров",
    "width": "Ширина, пикс.",
    "height": "Высота, пикс.",
    "min_radius": "Минимальный радиус, пикс.",
    "max_radius": "Максимальный радиус, пикс.",
    "min_speed": "Минимальная скорость, пикс./с",
    "max_speed": "Максимальная скорость, пикс./с",
}


@dataclass(frozen=True)
class Settings:
    """Параметры поля и начального распределения шаров."""

    count: int = 50
    width: int = 960
    height: int = 640
    min_radius: float = 5
    max_radius: float = 15
    min_speed: float = 30
    max_speed: float = 120

    def __post_init__(self) -> None:
        """Проверить отдельные значения и границы диапазонов."""
        for name in ("count", "width", "height"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError(f"{LABELS[name]} — введите целое число больше нуля.")
        for name in ("min_radius", "max_radius", "min_speed", "max_speed"):
            if not isfinite(getattr(self, name)):
                raise ValueError(f"{LABELS[name]} — введите конечное число.")
        if self.min_radius <= 0:
            raise ValueError("Минимальный радиус должен быть больше нуля.")
        if self.max_radius < self.min_radius:
            raise ValueError("Максимальный радиус меньше минимального.")
        if self.max_radius * 2 >= min(self.width, self.height):
            raise ValueError("Максимальный диаметр должен быть меньше ширины и высоты поля.")
        if self.min_speed < 0:
            raise ValueError("Минимальная скорость должна быть неотрицательной.")
        if self.max_speed < self.min_speed:
            raise ValueError("Максимальная скорость меньше минимальной.")

    @classmethod
    def from_text(cls, values: dict[str, str]) -> Settings:
        """Преобразовать текстовые поля и указать источник ошибки."""
        parsed = {}
        for name, value in values.items():
            integer = name in ("count", "width", "height")
            try:
                parsed[name] = int(value) if integer else float(value.replace(",", "."))
            except ValueError as error:
                expected = "целое число" if integer else "число"
                raise ValueError(f"{LABELS[name]} — введите {expected}.") from error
        return cls(**parsed)


def ask_settings(initial: Settings = Settings(), message: str = "") -> Settings | None:
    """Получить настройки или вернуть None при закрытии окна."""
    window = tk.Tk()
    window.title("Астероиды")
    frame = ttk.Frame(window, padding=18)
    frame.grid()
    entries = {}
    for row, field in enumerate(fields(initial)):
        ttk.Label(frame, text=LABELS[field.name]).grid(row=row, column=0, sticky="w", pady=4, padx=4)
        entry = ttk.Entry(frame, width=12)
        entry.insert(0, str(getattr(initial, field.name)))
        entry.grid(row=row, column=1)
        entries[field.name] = entry

    notice = ttk.Label(frame, text=message, foreground="#cd4937", wraplength=330)
    notice.grid(columnspan=2, pady=8)
    result = None

    def submit() -> None:
        """Сохранить поля при ошибке и закрыть окно при успехе."""
        nonlocal result
        try:
            result = Settings.from_text({key: box.get() for key, box in entries.items()})
        except ValueError as error:
            notice.configure(text=str(error))
            return
        window.destroy()

    ttk.Button(frame, text="Старт", command=submit).grid(columnspan=2, sticky="ew")
    window.mainloop()
    return result
