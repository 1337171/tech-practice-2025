# -*- coding: utf-8 -*-
"""
Задание № 2. Разработка системы первичной визуализации данных.

Приложение с графическим интерфейсом (tkinter), выводящее точечную
диаграмму по двум выбранным счётным колонкам набора данных.

Кнопки слева выбирают колонку для оси ординат (y), кнопки снизу -
для оси абсцисс (x). График строится библиотекой matplotlib,
извлекается в виде картинки и помещается на tkinter.Canvas.
Кнопка «Сохранить график» сохраняет текущую диаграмму в файл
вида graph{HH}_{MM}_{SS}.png.

Автор: Борисенко Антон Владимирович
"""

import io
import time
import tkinter

from matplotlib import figure
from PIL import Image, ImageTk

import dataset

# Индивидуальное требование (студенческий ID 70200859):
# рекурсивная сумма цифр ID: 7+0+2+0+0+8+5+9 = 31 -> 3+1 = 4,
# цифре 4 соответствует стиль маркера «квадрат» ('s')
MARKER = 's'

# Размеры области графика в пикселях
CANVAS_WIDTH = 640
CANVAS_HEIGHT = 480


class ScatterApp:
    """Окно приложения первичной визуализации данных."""

    def __init__(self, window: tkinter.Tk):
        self.window = window
        self.window.title('Первичная визуализация данных')
        self.df = dataset.df

        # колонки, доступные для выбора на осях (только счётные)
        self.plot_columns = self.get_plot_columns()
        # изначально по оси x выбрана первая колонка, по оси y - вторая
        self.x_column = self.plot_columns[0]
        self.y_column = self.plot_columns[1]

        # ссылки на созданные интерфейсом кнопки выбора колонок
        self.y_buttons = {}
        self.x_buttons = {}
        # ссылка на картинку графика (защита от сборщика мусора)
        self.photo_image = None
        # текущий график в виде картинки PIL.Image
        self.plot_image = None
        # текущая фигура matplotlib (используется при сохранении)
        self.fig = None

        self.build_interface()
        self.redraw()

    # ------------------------------------------------------------------
    # Построение интерфейса
    # ------------------------------------------------------------------
    def get_plot_columns(self) -> list:
        """Колонки, выводимые на осях: в задании 2 - только счётные."""
        return dataset.get_numeric_columns(self.df)

    def build_interface(self):
        """Создаёт панели кнопок и область графика."""
        # верхняя панель с кнопкой сохранения графика
        self.top_frame = tkinter.Frame(self.window)
        self.top_frame.grid(row=0, column=0, columnspan=2, sticky='w',
                            padx=5, pady=5)
        save_button = tkinter.Button(self.top_frame,
                                     text='Сохранить график',
                                     command=self.save_graph)
        save_button.pack(side=tkinter.LEFT)

        # левая панель: выбор колонки для оси ординат (y)
        left_frame = tkinter.Frame(self.window)
        left_frame.grid(row=1, column=0, sticky='n', padx=5)
        tkinter.Label(left_frame, text='Ось Y:').pack()
        for column in self.plot_columns:
            button = tkinter.Button(
                left_frame, text=column, anchor='w',
                command=lambda c=column: self.select_y(c))
            button.pack(fill=tkinter.X, pady=1)
            self.y_buttons[column] = button

        # область вывода графика
        self.canvas = tkinter.Canvas(self.window, width=CANVAS_WIDTH,
                                     height=CANVAS_HEIGHT, bg='white')
        self.canvas.grid(row=1, column=1, padx=5, pady=5)

        # нижняя панель: выбор колонки для оси абсцисс (x)
        bottom_frame = tkinter.Frame(self.window)
        bottom_frame.grid(row=2, column=1, sticky='n', pady=5)
        tkinter.Label(bottom_frame, text='Ось X:').pack(side=tkinter.LEFT)
        for column in self.plot_columns:
            button = tkinter.Button(
                bottom_frame, text=column, wraplength=80,
                font=('TkDefaultFont', 7),
                command=lambda c=column: self.select_x(c))
            button.pack(side=tkinter.LEFT, fill=tkinter.Y, padx=1)
            self.x_buttons[column] = button

    def highlight_buttons(self):
        """Подсвечивает кнопки выбранных колонок «вдавленным» видом."""
        for column, button in self.y_buttons.items():
            button.config(
                relief=tkinter.SUNKEN if column == self.y_column
                else tkinter.RAISED)
        for column, button in self.x_buttons.items():
            button.config(
                relief=tkinter.SUNKEN if column == self.x_column
                else tkinter.RAISED)

    # ------------------------------------------------------------------
    # Обработчики событий
    # ------------------------------------------------------------------
    def select_x(self, column: str):
        """Выбирает колонку для оси абсцисс и обновляет график."""
        self.x_column = column
        self.redraw()

    def select_y(self, column: str):
        """Выбирает колонку для оси ординат и обновляет график."""
        self.y_column = column
        self.redraw()

    def save_graph(self):
        """Сохраняет текущий график в файл graph{HH}_{MM}_{SS}.png."""
        file_name = time.strftime('graph%H_%M_%S.png')
        self.fig.savefig(file_name)

    # ------------------------------------------------------------------
    # Построение графика
    # ------------------------------------------------------------------
    def make_figure(self) -> figure.Figure:
        """Создаёт фигуру matplotlib с точечной диаграммой."""
        fig = figure.Figure(figsize=(CANVAS_WIDTH / 100,
                                     CANVAS_HEIGHT / 100), dpi=100)
        ax = fig.add_subplot()
        self.draw_plot(fig, ax)
        return fig

    def draw_plot(self, fig: figure.Figure, ax):
        """Выводит на оси точечную диаграмму по выбранным колонкам."""
        ax.scatter(self.df[self.x_column], self.df[self.y_column],
                   marker=MARKER)
        ax.set_xlabel(self.x_column)
        ax.set_ylabel(self.y_column)

    def redraw(self):
        """Перестраивает график и помещает его на Canvas."""
        self.fig = self.make_figure()
        buf = io.BytesIO()
        self.fig.savefig(buf)
        # график хранится картинкой (PIL.Image): в задании 4 поверх
        # него выполняется ручное рисование
        self.plot_image = Image.open(buf).convert('RGB')
        self.show_image()
        self.highlight_buttons()

    def show_image(self):
        """Выводит текущую картинку графика на Canvas."""
        self.photo_image = ImageTk.PhotoImage(self.plot_image)
        self.canvas.delete('all')
        self.canvas.create_image(0, 0, anchor=tkinter.NW,
                                 image=self.photo_image)


if __name__ == '__main__':
    root = tkinter.Tk()
    app = ScatterApp(root)
    root.mainloop()
