import sys
import os
from PyQt5 import uic
from PyQt5.QtWidgets import (QApplication, QMainWindow, QFileDialog,
                             QMessageBox, QLabel)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt


class ImageEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('image_editor.ui', self)

        # Инициализация переменных
        self.original_image = None
        self.current_image = None
        self.rotation_angle = 0

        # Подключаем обработчики
        self.loadButton.clicked.connect(self.load_image)

        # Подключаем радио-кнопки
        self.originalRadio.toggled.connect(self.update_image_channels)
        self.redRadio.toggled.connect(self.update_image_channels)
        self.greenRadio.toggled.connect(self.update_image_channels)
        self.blueRadio.toggled.connect(self.update_image_channels)

        # Подключаем кнопки поворота
        self.rotateLeftButton.clicked.connect(lambda: self.rotate_image(-90))
        self.rotateRightButton.clicked.connect(lambda: self.rotate_image(90))

    def load_image(self):
        """Загружает изображение"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите изображение", "",
            "Изображения (*.png *.jpg *.jpeg *.bmp *.gif);;Все файлы (*.*)"
        )

        if not file_path:
            return

        try:
            # Загружаем изображение
            self.original_image = QPixmap(file_path)

            if self.original_image.isNull():
                raise ValueError("Не удалось загрузить изображение")

            # Проверяем, что изображение квадратное
            if self.original_image.width() != self.original_image.height():
                reply = QMessageBox.question(
                    self, "Предупреждение",
                    "Изображение не квадратное. Продолжить?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply == QMessageBox.No:
                    return

            self.current_image = self.original_image.copy()
            self.rotation_angle = 0
            self.display_image()

            file_name = os.path.basename(file_path)
            self.statusbar.showMessage(f"Загружено: {file_name}", 5000)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось загрузить изображение:\n{str(e)}")

    def display_image(self):
        """Отображает изображение в QLabel"""
        if self.current_image is None:
            return

        # Масштабируем изображение для отображения
        label_size = self.imageLabel.size()
        scaled_pixmap = self.current_image.scaled(
            label_size, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )

        self.imageLabel.setPixmap(scaled_pixmap)

    def update_image_channels(self):
        """Обновляет цветовые каналы изображения"""
        if self.original_image is None:
            return

        # Создаем копию оригинального изображения
        image = self.original_image.toImage()
        width = image.width()
        height = image.height()

        # Создаем новое изображение для модификации
        result_image = QImage(width, height, QImage.Format_ARGB32)

        # Определяем, какой канал оставить
        channel = None
        if self.redRadio.isChecked():
            channel = 0  # Красный
        elif self.greenRadio.isChecked():
            channel = 1  # Зеленый
        elif self.blueRadio.isChecked():
            channel = 2  # Синий

        # Обрабатываем каждый пиксель
        for y in range(height):
            for x in range(width):
                color = image.pixelColor(x, y)

                if channel is not None:
                    # Оставляем только выбранный канал
                    if channel == 0:  # Красный
                        new_color = (color.red(), 0, 0, color.alpha())
                    elif channel == 1:  # Зеленый
                        new_color = (0, color.green(), 0, color.alpha())
                    elif channel == 2:  # Синий
                        new_color = (0, 0, color.blue(), color.alpha())

                    result_image.setPixelColor(x, y,
                                               type(color)(*new_color))
                else:
                    # Оригинальный цвет
                    result_image.setPixelColor(x, y, color)

        # Применяем поворот
        if self.rotation_angle != 0:
            transform = self.current_image.transformation()
            result_pixmap = QPixmap.fromImage(result_image).transformed(transform)
        else:
            result_pixmap = QPixmap.fromImage(result_image)

        self.current_image = result_pixmap
        self.display_image()

    def rotate_image(self, angle):
        """Поворачивает изображение"""
        if self.current_image is None:
            return

        self.rotation_angle = (self.rotation_angle + angle) % 360

        # Поворачиваем текущее изображение
        transform = self.current_image.transformation()
        transform.rotate(angle)
        self.current_image = self.current_image.transformed(transform)

        # Обновляем отображение
        self.display_image()
        self.statusbar.showMessage(f"Поворот: {self.rotation_angle}°", 3000)

    def resizeEvent(self, event):
        """Обработчик изменения размера окна"""
        super().resizeEvent(event)
        self.display_image()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ImageEditor()
    window.show()
    sys.exit(app.exec_())