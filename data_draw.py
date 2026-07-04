# -*- coding: utf-8 -*-
"""
Задание № 4. Разработка системы модификации визуализаций данных.

Приложение создано на основе data_visual.py (задание № 3) и добавляет
инструменты ручного рисования на графиках:
  - кнопка «Рисование» включает и выключает режим рисования; во
    включённом состоянии кнопка «вдавлена», а курсор над графиком
    превращается в карандаш;
  - при удержании левой кнопки мыши над графиком рисуется линия,
    состоящая из квадратиков выбранного цвета и толщины;
  - цвет выбирается стандартным окном выбора цвета tkinter,
    толщина - полем со счётчиком;
  - комбинация клавиш Ctrl+Z отменяет последнюю нарисованную линию
    (только одну и только после завершения рисования линии);
  - режим рисования выключается повторным нажатием кнопки, нажатием
    правой кнопки мыши или сменой колонок графика;
  - нарисованные изменения сохраняются в файл вместе с графиком.

Автор: Борисенко Антон Владимирович
"""

import time
import tkinter
from tkinter import colorchooser

from PIL import ImageDraw

from data_visual import VisualApp

# Индивидуальные требования (студенческий ID 70200859):
# толщина линии по умолчанию - рекурсивная сумма цифр ID (4),
# делённая без остатка на 2, плюс 5: 4 // 2 + 5 = 7
DEFAULT_THICKNESS = 7
# цвет кисти по умолчанию - RGB из последних 6 цифр ID «200859»:
# R = 20, G = 08, B = 59
DEFAULT_COLOR = (20, 8, 59)


class DrawApp(VisualApp):
    """Окно приложения модификации визуализаций данных."""

    def __init__(self, window: tkinter.Tk):
        # состояние инструментов рисования (задаётся до построения
        # окна, так как базовый конструктор перерисовывает график)
        self.draw_mode = False        # включён ли режим рисования
        self.line_in_progress = False # рисуется ли линия сейчас
        self.last_point = None        # предыдущая точка линии
        self.undo_image = None        # копия графика до последней линии
        self.brush_color = DEFAULT_COLOR
        super().__init__(window)
        self.window.title('Модификация визуализаций данных')

    # ------------------------------------------------------------------
    # Построение интерфейса
    # ------------------------------------------------------------------
    def build_interface(self):
        """Дополняет интерфейс инструментами рисования."""
        super().build_interface()

        # кнопка включения режима рисования
        self.draw_button = tkinter.Button(self.top_frame,
                                          text='Рисование',
                                          command=self.toggle_draw_mode)
        self.draw_button.pack(side=tkinter.LEFT, padx=(15, 3))

        # кнопка выбора цвета - цветной квадратик текущего цвета
        self.color_button = tkinter.Button(
            self.top_frame, width=2,
            bg=self.color_to_hex(self.brush_color),
            command=self.choose_color)
        self.color_button.pack(side=tkinter.LEFT, padx=3)

        # поле настройки толщины карандаша
        tkinter.Label(self.top_frame, text='Толщина:').pack(
            side=tkinter.LEFT, padx=(6, 3))
        self.thickness_var = tkinter.IntVar(value=DEFAULT_THICKNESS)
        spin = tkinter.Spinbox(self.top_frame, from_=1, to=50, width=4,
                               textvariable=self.thickness_var)
        spin.pack(side=tkinter.LEFT)

        # события мыши над графиком и отмена последней линии
        self.canvas.bind('<Button-1>', self.on_mouse_down)
        self.canvas.bind('<B1-Motion>', self.on_mouse_move)
        self.canvas.bind('<ButtonRelease-1>', self.on_mouse_up)
        self.canvas.bind('<Button-3>', self.on_right_click)
        self.window.bind('<Control-z>', self.undo_line)

    @staticmethod
    def color_to_hex(color: tuple) -> str:
        """Переводит цвет (R, G, B) в шестнадцатеричную форму #RRGGBB."""
        return '#{:02x}{:02x}{:02x}'.format(*color)

    # ------------------------------------------------------------------
    # Управление режимом рисования
    # ------------------------------------------------------------------
    def toggle_draw_mode(self):
        """Включает или выключает режим рисования."""
        if self.draw_mode:
            self.exit_draw_mode()
        else:
            self.draw_mode = True
            # кнопка переходит во «вдавленное» состояние,
            # курсор над графиком превращается в карандаш
            self.draw_button.config(relief=tkinter.SUNKEN)
            self.canvas.config(cursor='pencil')

    def exit_draw_mode(self):
        """Выключает режим рисования, возвращая кнопку и курсор."""
        self.draw_mode = False
        self.line_in_progress = False
        self.draw_button.config(relief=tkinter.RAISED)
        self.canvas.config(cursor='')

    def choose_color(self):
        """Открывает стандартное окно выбора цвета tkinter."""
        color, _ = colorchooser.askcolor(
            color=self.color_to_hex(self.brush_color),
            title='Выбор цвета карандаша')
        if color is not None:
            self.brush_color = tuple(int(part) for part in color)
            self.color_button.config(
                bg=self.color_to_hex(self.brush_color))

    # ------------------------------------------------------------------
    # Рисование
    # ------------------------------------------------------------------
    def paint_square(self, x: int, y: int):
        """Рисует на графике квадратик из пикселей.

        Размер квадратика соответствует выбранной толщине,
        цвет - выбранному цвету карандаша.
        """
        size = max(1, int(self.thickness_var.get()))
        half = size // 2
        painter = ImageDraw.Draw(self.plot_image)
        painter.rectangle([x - half, y - half,
                           x - half + size - 1, y - half + size - 1],
                          fill=self.brush_color)

    def paint_segment(self, x: int, y: int):
        """Рисует отрезок линии квадратиками от предыдущей точки."""
        if self.last_point is None:
            self.paint_square(x, y)
        else:
            x0, y0 = self.last_point
            steps = max(abs(x - x0), abs(y - y0), 1)
            for step in range(steps + 1):
                self.paint_square(round(x0 + (x - x0) * step / steps),
                                  round(y0 + (y - y0) * step / steps))
        self.last_point = (x, y)
        self.show_image()

    def on_mouse_down(self, event):
        """Начало рисования линии при нажатии левой кнопки мыши."""
        if not self.draw_mode:
            return
        # запоминаем состояние графика для отмены последней линии
        self.undo_image = self.plot_image.copy()
        self.line_in_progress = True
        self.last_point = None
        self.paint_segment(event.x, event.y)

    def on_mouse_move(self, event):
        """Продолжение линии при движении мыши с зажатой кнопкой."""
        if self.draw_mode and self.line_in_progress:
            self.paint_segment(event.x, event.y)

    def on_mouse_up(self, event):
        """Завершение рисования линии при отпускании кнопки мыши."""
        self.line_in_progress = False
        self.last_point = None

    def on_right_click(self, event):
        """Правая кнопка мыши выключает режим рисования."""
        if self.draw_mode:
            self.exit_draw_mode()

    def undo_line(self, event=None):
        """Отменяет последнюю нарисованную линию (Ctrl+Z).

        Отмена не работает в процессе рисования линии; отменить
        можно только одну последнюю нарисованную линию.
        """
        if self.line_in_progress or self.undo_image is None:
            return
        self.plot_image = self.undo_image
        self.undo_image = None
        self.show_image()

    # ------------------------------------------------------------------
    # Переопределение поведения базового приложения
    # ------------------------------------------------------------------
    def redraw(self):
        """Перестраивает график; смена колонок или цветовой схемы
        сбрасывает нарисованное и выключает режим рисования."""
        super().redraw()
        self.undo_image = None
        if self.draw_mode:
            self.exit_draw_mode()

    def save_graph(self):
        """Сохраняет график вместе с нарисованными изменениями."""
        self.plot_image.save(time.strftime('graph%H_%M_%S.png'))


if __name__ == '__main__':
    root = tkinter.Tk()
    app = DrawApp(root)
    root.mainloop()
