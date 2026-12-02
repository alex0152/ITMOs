import pandas as pd
from openpyxl.styles import Border, Side

input_file = 'ЛР5 Серебряков.xlsm'
output_file = 'output_filtered.xlsx'

df = pd.read_excel(input_file, header=None)

# 2. Удаляем колонку F и выходящие за пределы таблицы при выводе
df = df.drop(df.columns[5], axis=1)

# 3. Удаляем строки ниже 16 и 3 строку
df = df.iloc[:15, :]

# 4. Записываем отфильтрованные данные в новый файл
writer = pd.ExcelWriter(output_file, engine='openpyxl')
df.to_excel(writer, index=False, header=False)

# Получаем доступ к активному листу для форматирования
workbook = writer.book
worksheet = workbook.active

# 5. Задаем стиль границ (тонкая сплошная линия)
up_border = Border(
    left=Side(style='thick', color='0000FF'),
    right=Side(style='thick', color='0000FF'),
    top=Side(style='thick', color='0000FF'),
    bottom=None
)

down_border = Border(
    left=Side(style='thick', color='0000FF'),
    right=Side(style='thick', color='0000FF'),
    top=None,
    bottom=Side(style='thick', color='0000FF')
)

default_border = Border(
    left=Side(style='thick', color='0000FF'),
    right=Side(style='thick', color='0000FF'),
    top=None,
    bottom=None
)

# 6. Применяем границы ко всем ячейкам, кроме B1:C2
max_row = worksheet.max_row
max_col = worksheet.max_column

for row in range(1, max_row + 1):
    for col in range(1, max_col + 1):
        # Пропускаем ячейки B1:C2 и ысе содержимое до начала таблицы
        if row < 4 or col > 21:
            continue

        cell = worksheet.cell(row=row, column=col)
        if row == 4:
            cell.border = up_border
        elif row == max_row:
            cell.border = down_border
        else:
            cell.border = default_border

# Сохраняем и закрываем файл
writer.close()
print(f"Готово! Файл '{output_file}' сохранен.")