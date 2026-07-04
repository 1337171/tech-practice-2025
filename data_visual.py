# -*- coding: utf-8 -*-
"""
Задание № 3. Разработка системы улучшенной визуализации данных.

Приложение создано на основе data_scatter.py (задание № 2) и расширяет
его следующими возможностями:
  - кнопки выбора выводятся для всех колонок набора данных,
    включая категориальные;
  - тип графика выбирается автоматически по сочетанию колонок:
      * одна и та же счётная колонка на обеих осях - гистограмма;
      * одна и та же категориальная колонка - круговая диаграмма;
      * по оси x категориальная, по оси y любая другая - столбчатая
        диаграмма (количество записей в каждой категории);
      * по оси x счётная, по оси y категориальная - коробочная
        диаграмма (распределение значений по квартилям в категориях);
      * две разные счётные колонки - точечная диаграмма (задание № 2);
  - выпадающий список выбора одной из 29 цветовых схем matplotlib.

Автор: Борисенко Антон Владимирович
"""

import tkinter
from tkinter import ttk

import numpy as np
from matplotlib import colormaps

import dataset
from data_scatter import ScatterApp, MARKER

# 29 цветовых схем matplotlib, доступных для выбора (по методичке)
COLOR_MAPS = [
    'viridis', 'plasma', 'inferno', 'magma', 'cividis', 'Greys',
    'Purples', 'Blues', 'Greens', 'Oranges', 'Reds', 'YlOrBr',
    'YlOrRd', 'OrRd', 'PuRd', 'RdPu', 'BuPu', 'GnBu', 'PuBu',
    'YlGnBu', 'PuBuGn', 'BuGn', 'YlGn', 'binary', 'gist_yarg',
    'spring', 'summer', 'autumn', 'winter']

# Индивидуальное требование: первой букве фамилии («Б» - Борисенко)
# соответствует цветовая схема по умолчанию 'plasma'
DEFAULT_CMAP = 'plasma'


class VisualApp(ScatterApp):
    """Окно приложения улучшенной визуализации данных."""

    def __init__(self, window: tkinter.Tk):
        # выбранная цветовая схема (устанавливается до построения окна,
        # так как базовый конструктор сразу перерисовывает график)
        self.cmap_name = DEFAULT_CMAP
        super().__init__(window)
        self.window.title('Улучшенная визуализация данных')

    # ------------------------------------------------------------------
    # Построение интерфейса
    # ------------------------------------------------------------------
    def get_plot_columns(self) -> list:
        """В задании 3 на осях доступны все колонки набора данных."""
        return list(self.df.columns)

    def build_interface(self):
        """Дополняет интерфейс выпадающим списком цветовых схем."""
        super().build_interface()
        tkinter.Label(self.top_frame, text='Цветовая схема:').pack(
            side=tkinter.LEFT, padx=(15, 3))
        self.cmap_box = ttk.Combobox(self.top_frame, values=COLOR_MAPS,
                                     state='readonly', width=12)
        self.cmap_box.set(self.cmap_name)
        self.cmap_box.bind('<<ComboboxSelected>>', self.select_cmap)
        self.cmap_box.pack(side=tkinter.LEFT)

    # ------------------------------------------------------------------
    # Обработчики событий
    # ------------------------------------------------------------------
    def select_cmap(self, event=None):
        """Меняет цветовую схему и перестраивает график."""
        self.cmap_name = self.cmap_box.get()
        self.redraw()

    # ------------------------------------------------------------------
    # Построение графиков
    # ------------------------------------------------------------------
    def is_categorical(self, column: str) -> bool:
        """Проверяет, является ли колонка категориальной."""
        return column in dataset.get_categorical_columns(self.df)

    def get_colors(self, count: int) -> list:
        """Возвращает count цветов из выбранной цветовой схемы."""
        cmap = colormaps[self.cmap_name]
        return [cmap(position)
                for position in np.linspace(0.1, 0.9, count)]

    def draw_plot(self, fig, ax):
        """Выбирает и строит график по типам выбранных колонок."""
        x_categorical = self.is_categorical(self.x_column)
        y_categorical = self.is_categorical(self.y_column)

        if self.x_column == self.y_column:
            if x_categorical:
                self.draw_pie(ax)
            else:
                self.draw_hist(ax)
        elif x_categorical:
            self.draw_bar(ax)
        elif y_categorical:
            self.draw_box(ax)
        else:
            self.draw_scatter(ax)

    def draw_scatter(self, ax):
        """Точечная диаграмма для пары разных счётных колонок."""
        ax.scatter(self.df[self.x_column], self.df[self.y_column],
                   c=self.df[self.x_column], cmap=self.cmap_name,
                   marker=MARKER)
        ax.set_xlabel(self.x_column)
        ax.set_ylabel(self.y_column)

    def draw_hist(self, ax):
        """Гистограмма распределения значений счётной колонки.

        Диапазон значений разбивается на 10 равных отрезков.
        """
        values = self.df[self.x_column].dropna()
        _, _, patches = ax.hist(values, bins=10, edgecolor='black')
        for patch, color in zip(patches, self.get_colors(len(patches))):
            patch.set_facecolor(color)
        ax.set_xlabel(self.x_column)
        ax.set_ylabel('Количество записей')

    def draw_pie(self, ax):
        """Круговая диаграмма количества значений по категориям."""
        counts = self.df[self.x_column].value_counts()
        ax.pie(counts.values, labels=counts.index.astype(str),
               colors=self.get_colors(len(counts)),
               autopct='%1.1f%%', textprops={'fontsize': 8})
        ax.set_xlabel(self.x_column)

    def draw_bar(self, ax):
        """Столбчатая диаграмма количества записей в категориях."""
        counts = self.df[self.x_column].value_counts()
        bars = ax.bar(counts.index.astype(str), counts.values,
                      color=self.get_colors(len(counts)),
                      edgecolor='black')
        ax.set_xlabel(self.x_column)
        ax.set_ylabel('Количество записей')
        ax.tick_params(axis='x', labelsize=7)

    def draw_box(self, ax):
        """Коробочная диаграмма: распределение счётных значений
        по квартилям в каждой категории."""
        groups = self.df.dropna(subset=[self.y_column]).groupby(
            self.y_column, observed=True)[self.x_column]
        labels = [str(name) for name, _ in groups]
        data = [values.dropna() for _, values in groups]
        boxes = ax.boxplot(data, tick_labels=labels, vert=False,
                           patch_artist=True)
        for patch, color in zip(boxes['boxes'],
                                self.get_colors(len(data))):
            patch.set_facecolor(color)
        ax.set_xlabel(self.x_column)
        ax.set_ylabel(self.y_column)
        ax.tick_params(axis='y', labelsize=7)


if __name__ == '__main__':
    root = tkinter.Tk()
    app = VisualApp(root)
    root.mainloop()
