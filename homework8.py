import sqlite3
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

class Database:
    def __init__(self):
        super().__init__()
        self.connection = sqlite3.connect("fanfics.db")
        self.create_table()

    def create_table(self):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS fanfics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                fandom TEXT NOT NULL,
                genre TEXT NOT NULL
            )
        """
        )
        self.connection.commit()

    def add(self, title, author, fandom, genre):
        cursor = self.connection.cursor()
        cursor.execute(
        "INSERT INTO fanfics (title, author, fandom, genre) VALUES (?, ?, ?, ?)",
        (title, author, fandom, genre),
    )
        self.connection.commit()

    def get_all(self):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            SELECT id, title, author, fandom, genre
            FROM  fanfics
            ORDER BY id
             """
        )
        return cursor.fetchall()
    
    def search(self, text):
        cursor = self.connection.cursor()
        pattern = f"%{text}%"
        cursor.execute(
            """
            SELECT id, title, author, fandom, genre FROM fanfics
            WHERE title LIKE ?
            OR author LIKE ?
            OR fandom LIKE ?
            OR genre LIKE ?
            ORDER BY id
            """
            , (pattern, pattern, pattern, pattern)
        )
        return cursor.fetchall()
    
    def update(self, id, title, author, fandom, genre):
        cursor = self.connection.cursor()
        cursor.execute(
        """
        UPDATE fanfics 
        SET title = ?, author = ?, fandom = ?, genre = ?
        WHERE id = ?
        """,
        (title, author, fandom, genre, id),
    )
        self.connection.commit()

    def delete(self, id):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            DELETE FROM fanfics
            WHERE id = ?""",
            (id,))
        self.connection.commit()

    def close(self):
        self.connection.close()


class FanficApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Паблик для фанфиков")
        self.resize(800, 500)

        self.db = Database()
        self.selected_id = None

        self.setup_ui()
        self.load_table()

    def setup_ui(self):
        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)

        title_label = QLabel("Паблик для фанфиков")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        search_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск")

        self.search_button = QPushButton("Найти")
        self.show_button = QPushButton("Показать все")

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)
        search_layout.addWidget(self.show_button)

        form_layout = QHBoxLayout()

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Название")

        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText("Автор")

        self.fandom_input = QLineEdit()
        self.fandom_input.setPlaceholderText("Фандом")

        self.genre_input = QLineEdit()
        self.genre_input.setPlaceholderText("Жанр")

        form_layout.addWidget(self.title_input)
        form_layout.addWidget(self.author_input)
        form_layout.addWidget(self.fandom_input)
        form_layout.addWidget(self.genre_input)

        buttons_layout = QHBoxLayout()

        self.save_button = QPushButton("Сохранить")
        self.delete_button = QPushButton("Удалить")
        self.cancel_button = QPushButton("Отменить")

        buttons_layout.addWidget(self.save_button)
        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addWidget(self.cancel_button)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Название", "Автор", "Фандом", "Жанр"]
        )
        self.table.setColumnHidden(0, True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        main_layout.addWidget(title_label)
        main_layout.addLayout(search_layout)
        main_layout.addLayout(form_layout)
        main_layout.addLayout(buttons_layout)
        main_layout.addWidget(self.table)

        self.setCentralWidget(central_widget)

        self.save_button.clicked.connect(self.save_fanfic)
        self.delete_button.clicked.connect(self.delete_fanfic)
        self.cancel_button.clicked.connect(self.clear_form)
        self.search_button.clicked.connect(self.search_fanfics)
        self.show_button.clicked.connect(self.load_table)
        self.table.cellClicked.connect(self.fill_form)

    def load_table(self):
        fanfics = self.db.get_all()
        self.show_fanfics(fanfics)

    def show_fanfics(self, fanfics):
        self.table.setRowCount(len(fanfics))

        for row_index, fanfic in enumerate(fanfics):
            for column_index, value in enumerate(fanfic):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_index, column_index, item)

    def search_fanfics(self):
        text = self.search_input.text().strip()

        if not text:
            self.load_table()
            return

        fanfics = self.db.search(text)
        self.show_fanfics(fanfics)

    def save_fanfic(self):
        title = self.title_input.text().strip()
        author = self.author_input.text().strip()
        fandom = self.fandom_input.text().strip()
        genre = self.genre_input.text().strip()

        if not title or not author or not fandom or not genre:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля.")
            return

        if self.selected_id is None:
            self.db.add(title, author, fandom, genre)
        else:
            self.db.update(self.selected_id, title, author, fandom, genre)

        self.clear_form()
        self.load_table()

    def delete_fanfic(self):
        if self.selected_id is None:
            QMessageBox.information(self, "Выбор", "Выберите запись для удаления.")
            return

        answer = QMessageBox.question(
            self,
            "Удаление",
            "Вы точно хотите удалить эту запись?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.db.delete(self.selected_id)
            self.clear_form()
            self.load_table()

    def fill_form(self, row):
        self.selected_id = int(self.table.item(row, 0).text())

        self.title_input.setText(self.table.item(row, 1).text())
        self.author_input.setText(self.table.item(row, 2).text())
        self.fandom_input.setText(self.table.item(row, 3).text())
        self.genre_input.setText(self.table.item(row, 4).text())

    def clear_form(self):
        self.selected_id = None

        self.title_input.clear()
        self.author_input.clear()
        self.fandom_input.clear()
        self.genre_input.clear()
        self.search_input.clear()

        self.table.clearSelection()

    def closeEvent(self, event):
        self.db.close()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    window = FanficApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()