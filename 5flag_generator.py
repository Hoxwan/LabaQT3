import sys
import random
from PyQt5 import uic
from PyQt5.QtWidgets import (QApplication, QMainWindow, QInputDialog,
                             QFileDialog, QMessageBox)
from PyQt5.QtGui import QPixmap, QPainter, QColor, QImage
from PyQt5.QtCore import Qt


class FlagGenerator(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('flag_generator.ui', self)

        # Инициализация переменных
        self.flag_pixmap = None
        self.colors_count = 3
        self.colors = []

        # Подключаем обработчики
        self.generateButton.clicked.connect(self.generate_flag_dialog)
        self.saveButton.clicked.connect(self.save_flag)
        self.saveButton.setEnabled(False)

    def generate_flag_dialog(self):
        """Запрашивает количество цветов и генерирует флаг"""
        # Запрашиваем количество цветов
        count, ok = QInputDialog.getInt(
            self, "Количество цветов",
            "Введите количество цветов на флаге (2-10):",
            value=3, min=2, max=10, step=1
        )

        if ok:
            self.colors_count = count
            self.generate_flag()

    def generate_flag(self):
        """Генерирует полосатый флаг"""
        # Генерируем случайные цвета
        self.colors = []
        for _ in range(self.colors_count):
            color = QColor(
                random.randint(0, 255),
                random.randint(0, 255),
                random.randint(0, 255)
            )
            self.colors.append(color)

        # Создаем изображение флага
        flag_width = 300
        flag_height = 200
        stripe_height = flag_height // self.colors_count

        # Создаем QImage для рисования
        image = QImage(flag_width, flag_height, QImage.Format_ARGB32)
        image.fill(Qt.transparent)

        # Создаем painter для рисования
        painter = QPainter(image)

        # Рисуем полосы
        for i, color in enumerate(self.colors):
            y = i * stripe_height
            painter.fillRect(0, y, flag_width, stripe_height, color)

        painter.end()

        # Сохраняем как QPixmap
        self.flag_pixmap = QPixmap.fromImage(image)

        # Отображаем флаг
        self.display_flag()

        # Активируем кнопку сохранения
        self.saveButton.setEnabled(True)

        # Показываем информацию о цветах
        color_names = [color.name() for color in self.colors]
        self.statusbar.showMessage(
            f"Сгенерирован флаг с {self.colors_count} цветами: "
            f"{', '.join(color_names)}", 5000
        )

    def display_flag(self):
        """Отображает флаг в QLabel"""
        if self.flag_pixmap is None:
            return

        self.flagLabel.setPixmap(self.flag_pixmap)
        self.flagLabel.setText("")

    def save_flag(self):
        """Сохраняет флаг в файл"""
        if self.flag_pixmap is None:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить флаг", "flag.png",
            "PNG изображения (*.png);;JPEG изображения (*.jpg *.jpeg);;Все файлы (*.*)"
        )

        if not file_path:
            return

        # Добавляем расширение .png, если его нет
        if not any(file_path.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg']):
            file_path += '.png'

        try:
            # Сохраняем изображение
            if self.flag_pixmap.save(file_path):
                file_name = os.path.basename(file_path)
                QMessageBox.information(self, "Успех",
                                        f"Флаг сохранен в файл:\n{file_name}")
                self.statusbar.showMessage(f"Флаг сохранен: {file_name}", 3000)
            else:
                raise Exception("Не удалось сохранить файл")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось сохранить флаг:\n{str(e)}")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = FlagGenerator()
    window.show()
    sys.exit(app.exec_())