import sys
import os
from PyQt5 import uic
from PyQt5.QtWidgets import (QApplication, QMainWindow, QFileDialog,
                             QMessageBox, QWidget)
from PyQt5.QtCore import Qt


class FileAnalyzer(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('file_analyzer.ui', self)

        # Текущие результаты
        self.results = {}
        self.current_file = ""

        # Подключаем кнопки
        self.loadButton.clicked.connect(self.load_file)
        self.saveButton.clicked.connect(self.save_results)

    def load_file(self):
        """Загружает файл и анализирует числа"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите текстовый файл", "",
            "Текстовые файлы (*.txt);;Все файлы (*.*)"
        )

        if not file_path:
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Извлекаем все числа из файла
            numbers = []
            for word in content.split():
                try:
                    # Пробуем преобразовать в целое число
                    num = int(word)
                    numbers.append(num)
                except ValueError:
                    # Пробуем преобразовать в вещественное число
                    try:
                        num = float(word)
                        numbers.append(num)
                    except ValueError:
                        continue  # Пропускаем нечисловые значения

            if not numbers:
                QMessageBox.warning(self, "Ошибка",
                                    "Файл не содержит чисел!")
                return

            # Вычисляем статистику
            self.results = {
                'min': min(numbers),
                'max': max(numbers),
                'avg': sum(numbers) / len(numbers),
                'count': len(numbers),
                'file': os.path.basename(file_path)
            }

            # Отображаем результаты
            self.minValue.setText(str(self.results['min']))
            self.maxValue.setText(str(self.results['max']))
            self.avgValue.setText(f"{self.results['avg']:.2f}")
            self.countValue.setText(str(self.results['count']))
            self.fileLabel.setText(f"Файл: {self.results['file']}")

            # Активируем кнопку сохранения
            self.saveButton.setEnabled(True)
            self.current_file = file_path

            self.statusbar.showMessage(
                f"Загружен файл: {self.results['file']} "
                f"({self.results['count']} чисел)", 5000
            )

        except Exception as e:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось прочитать файл:\n{str(e)}")

    def save_results(self):
        """Сохраняет результаты в файл"""
        if not self.results:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить результаты", "results.txt",
            "Текстовые файлы (*.txt);;Все файлы (*.*)"
        )

        if not file_path:
            return

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("=== РЕЗУЛЬТАТЫ АНАЛИЗА ===\n")
                f.write(f"Файл: {self.results['file']}\n")
                f.write(f"Количество чисел: {self.results['count']}\n")
                f.write(f"Минимальное значение: {self.results['min']}\n")
                f.write(f"Максимальное значение: {self.results['max']}\n")
                f.write(f"Среднее значение: {self.results['avg']:.2f}\n")
                f.write("=" * 30 + "\n")

            QMessageBox.information(self, "Успех",
                                    f"Результаты сохранены в:\n{file_path}")
            self.statusbar.showMessage("Результаты сохранены", 3000)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось сохранить файл:\n{str(e)}")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = FileAnalyzer()
    window.show()
    sys.exit(app.exec_())