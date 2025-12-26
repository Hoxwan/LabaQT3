import sys
import os
from PyQt5 import uic
from PyQt5.QtWidgets import (QApplication, QMainWindow, QFileDialog,
                             QMessageBox)
from PyQt5.QtCore import Qt


class TextEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('text_editor.ui', self)

        # Инициализация переменных
        self.current_file = None
        self.is_modified = False

        # Подключаем кнопки
        self.newButton.clicked.connect(self.new_file)
        self.openButton.clicked.connect(self.open_file)
        self.saveButton.clicked.connect(self.save_file)
        self.saveAsButton.clicked.connect(self.save_file_as)

        # Отслеживаем изменения текста
        self.textBrowser.textChanged.connect(self.text_changed)

        # Обновляем заголовок окна
        self.update_title()

    def new_file(self):
        """Создает новый файл"""
        if self.is_modified:
            reply = QMessageBox.question(
                self, "Подтверждение",
                "Текст был изменен. Сохранить изменения?",
                QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
            )

            if reply == QMessageBox.Save:
                if not self.save_file():
                    return
            elif reply == QMessageBox.Cancel:
                return

        self.textBrowser.clear()
        self.current_file = None
        self.is_modified = False
        self.update_title()
        self.statusLabel.setText("Создан новый файл")

    def open_file(self):
        """Открывает существующий файл"""
        if self.is_modified:
            reply = QMessageBox.question(
                self, "Подтверждение",
                "Текст был изменен. Сохранить изменения?",
                QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
            )

            if reply == QMessageBox.Save:
                if not self.save_file():
                    return
            elif reply == QMessageBox.Cancel:
                return

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Открыть файл", "",
            "Текстовые файлы (*.txt);;Все файлы (*.*)"
        )

        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                self.textBrowser.setText(content)
                self.current_file = file_path
                self.is_modified = False
                self.update_title()

                file_name = os.path.basename(file_path)
                self.statusLabel.setText(f"Открыт файл: {file_name}")

            except Exception as e:
                QMessageBox.critical(self, "Ошибка",
                                     f"Не удалось открыть файл:\n{str(e)}")

    def save_file(self):
        """Сохраняет текущий файл"""
        if self.current_file is None:
            return self.save_file_as()

        try:
            with open(self.current_file, 'w', encoding='utf-8') as f:
                f.write(self.textBrowser.toPlainText())

            self.is_modified = False
            self.update_title()

            file_name = os.path.basename(self.current_file)
            self.statusLabel.setText(f"Файл сохранен: {file_name}")
            return True

        except Exception as e:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось сохранить файл:\n{str(e)}")
            return False

    def save_file_as(self):
        """Сохраняет файл с новым именем"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить как", "",
            "Текстовые файлы (*.txt);;Все файлы (*.*)"
        )

        if not file_path:
            return False

        # Добавляем расширение .txt, если его нет
        if not file_path.lower().endswith('.txt'):
            file_path += '.txt'

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(self.textBrowser.toPlainText())

            self.current_file = file_path
            self.is_modified = False
            self.update_title()

            file_name = os.path.basename(file_path)
            self.statusLabel.setText(f"Файл сохранен как: {file_name}")
            return True

        except Exception as e:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось сохранить файл:\n{str(e)}")
            return False

    def text_changed(self):
        """Обработчик изменения текста"""
        self.is_modified = True
        self.update_title()

    def update_title(self):
        """Обновляет заголовок окна"""
        if self.current_file:
            file_name = os.path.basename(self.current_file)
            title = f"{file_name} - Текстовый редактор"
        else:
            title = "Безымянный - Текстовый редактор"

        if self.is_modified:
            title = "* " + title

        self.setWindowTitle(title)

    def closeEvent(self, event):
        """Обработчик закрытия окна"""
        if self.is_modified:
            reply = QMessageBox.question(
                self, "Подтверждение",
                "Текст был изменен. Сохранить изменения?",
                QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
            )

            if reply == QMessageBox.Save:
                if not self.save_file():
                    event.ignore()
                    return
            elif reply == QMessageBox.Cancel:
                event.ignore()
                return

        event.accept()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = TextEditor()
    window.show()
    sys.exit(app.exec_())