# -*- coding: utf-8 -*-
"""
Задание № 1. Подготовка данных к работе.

Модуль загружает файл dataset.csv и сохраняет его содержимое
в глобальную переменную df (pandas.DataFrame).

При прямом запуске модуль выводит в консоль и дублирует в файл
report.txt (кодировка utf-8) следующую информацию о наборе данных:
  - количество строк и колонок;
  - типы данных в каждой колонке;
  - количество незаполненных ячеек в каждой колонке;
  - для счётных (числовых) колонок - среднее, медиану и
    стандартное отклонение;
  - для категориальных колонок - списки уникальных значений
    и частоту, с которой они встречаются.

При импорте модуля в другой модуль распечатки не выводятся.

Автор: Борисенко Антон Владимирович
"""

import os
import sys

import pandas as pd

# Путь к файлу с данными: файл dataset.csv лежит в одной папке с модулем
CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        'dataset.csv')

# Первая колонка csv-файла не имеет названия и содержит уникальный
# номер записи, поэтому она загружается как индекс (index_col=0)
df = pd.read_csv(CSV_PATH, index_col=0)

# Порог уникальных значений: числовая колонка, содержащая не более
# этого количества уникальных значений, считается категориальной
UNIQUE_LIMIT = 25


def get_categorical_columns(frame: pd.DataFrame) -> list:
    """Возвращает список категориальных колонок набора данных.

    Категориальной считается колонка, значения которой выбираются
    из заранее определённого набора и не имеют смысла при сложении:
      - все нечисловые (строковые) колонки;
      - числовые колонки с небольшим (не более UNIQUE_LIMIT)
        количеством уникальных значений (например, год наблюдения).
    """
    result = []
    for column in frame.columns:
        if not pd.api.types.is_numeric_dtype(frame[column]):
            result.append(column)
        elif frame[column].nunique() <= UNIQUE_LIMIT:
            result.append(column)
    return result


def get_numeric_columns(frame: pd.DataFrame) -> list:
    """Возвращает список счётных (числовых) колонок набора данных."""
    categorical = set(get_categorical_columns(frame))
    return [column for column in frame.columns
            if pd.api.types.is_numeric_dtype(frame[column])
            and column not in categorical]


def print_dataset_report(frame: pd.DataFrame, report_name: str = 'report.txt'):
    """Выводит сводную информацию о наборе данных.

    Распечатки выводятся в программную консоль и дублируются
    в текстовый файл report_name в кодировке utf-8.
    """
    report_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               report_name)
    with open(report_path, 'w', encoding='utf-8') as report:

        def echo(text: str = ''):
            """Печатает строку в консоль и дублирует её в файл отчёта."""
            try:
                print(text)
            except UnicodeEncodeError:
                # консоль Windows может не поддерживать отдельные
                # символы (например, «²»); заменяем их знаком «?»
                encoding = sys.stdout.encoding or 'utf-8'
                print(text.encode(encoding, errors='replace')
                          .decode(encoding))
            report.write(str(text) + '\n')

        # 1. Количество строк и колонок в наборе данных
        echo(str(frame.shape))

        # 2. Информация о типах данных в каждой колонке
        buffer = []

        class _InfoWriter:
            def write(self, chunk):
                buffer.append(chunk)

        frame.info(buf=_InfoWriter())
        echo(''.join(buffer).rstrip())

        # 3. Количество незаполненных ячеек в каждой колонке
        echo(frame.isna().sum().to_string())

        # 4. Базовая статистика по счётным колонкам:
        #    среднее, медиана, стандартное отклонение
        echo('Колонка>\tсреднее\tмедиана\tотклонение')
        for column in get_numeric_columns(frame):
            echo('{}>\t{:.2f};\t{:.2f};\t{:.2f}'.format(
                column,
                frame[column].mean(),
                frame[column].median(),
                frame[column].std()))

        # 5. Уникальные значения и их частоты по категориальным колонкам
        for column in get_categorical_columns(frame):
            echo(str(frame[column].value_counts()))


if __name__ == '__main__':
    print_dataset_report(df)
