import sys
import os
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt


class TransparencyEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('transparency_editor.ui', self)

        # Инициализация переменных
        self.original_pixmap = None
        self.transparent_pixmap = None

        # Подключаем обработчики
        self.loadButton.clicked.connect(self.load_image)
        self.transparencySlider.valueChanged.connect(self.update_transparency)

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
            self.original_pixmap = QPixmap(file_path)

            if self.original_pixmap.isNull():
                raise ValueError("Не удалось загрузить изображение")

            # Создаем копию для редактирования
            self.transparent_pixmap = self.original_pixmap.copy()

            # Сбрасываем слайдер
            self.transparencySlider.setValue(100)

            # Отображаем изображение
            self.display_image()

            file_name = os.path.basename(file_path)
            self.statusbar.showMessage(f"Загружено: {file_name}", 5000)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось загрузить изображение:\n{str(e)}")

    def update_transparency(self, value):
        """Обновляет прозрачность изображения"""
        if self.original_pixmap is None:
            return

        # Обновляем значение в процентах
        self.valueLabel.setText(f"{value}%")

        # Создаем новое изображение с альфа-каналом
        if self.original_pixmap.hasAlphaChannel():
            # Если изображение уже имеет альфа-канал
            self.transparent_pixmap = self.original_pixmap.copy()

            # Создаем painter для изменения альфа-канала
            painter = QPainter(self.transparent_pixmap)
            painter.setCompositionMode(QPainter.CompositionMode_DestinationIn)

            # Устанавливаем прозрачность
            alpha = int(255 * value / 100)
            painter.fillRect(self.transparent_pixmap.rect(),
                             Qt.transparent)
            painter.setOpacity(alpha / 255.0)
            painter.drawPixmap(0, 0, self.original_pixmap)
            painter.end()
        else:
            # Если изображение без альфа-канала
            self.transparent_pixmap = self.original_pixmap.copy()

            # Создаем painter для рисования с прозрачностью
            painter = QPainter(self.transparent_pixmap)
            painter.setOpacity(value / 100.0)
            painter.drawPixmap(0, 0, self.original_pixmap)
            painter.end()

        # Отображаем результат
        self.display_image()

    def display_image(self):
        """Отображает изображение в QLabel"""
        if self.transparent_pixmap is None:
            return

        # Масштабируем изображение для отображения
        label_size = self.imageLabel.size()
        scaled_pixmap = self.transparent_pixmap.scaled(
            label_size, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )

        self.imageLabel.setPixmap(scaled_pixmap)

    def resizeEvent(self, event):
        """Обработчик изменения размера окна"""
        super().resizeEvent(event)
        self.display_image()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = TransparencyEditor()
    window.show()
    sys.exit(app.exec_())