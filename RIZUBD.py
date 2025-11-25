import sys
import pymysql
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QComboBox, QLineEdit, 
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QGroupBox, QTextEdit,
                             QTabWidget, QSplitter, QCheckBox, QListWidget,
                             QMenuBar, QMenu, QAction, QStatusBar, QDialog,
                             QDialogButtonBox, QFormLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPalette, QColor

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("О программе")
        self.setFixedSize(400, 200)
        
        layout = QVBoxLayout()
        
        title = QLabel("MySQL Browser with Query Builder")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        
        version = QLabel("Версия 2.0")
        version.setFont(QFont("Arial", 10))
        
        description = QLabel("Профессиональный инструмент для работы с MySQL базами данных")
        description.setWordWrap(True)
        
        layout.addWidget(title)
        layout.addWidget(version)
        layout.addWidget(description)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)
        
        self.setLayout(layout)

class AuthorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Об авторе")
        self.setFixedSize(400, 150)
        
        layout = QVBoxLayout()
        
        title = QLabel("Разработчик: Новиков А.С. Курсант 431")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        
        email = QLabel("Email: alexanyalol228@gmail.com")
        github = QLabel("GitHub: https://github.com/AlexUnder26")
        
        layout.addWidget(title)
        layout.addWidget(email)
        layout.addWidget(github)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)
        
        self.setLayout(layout)

class InsertDialog(QDialog):
    def __init__(self, parent=None, table_name=None, cursor=None):
        super().__init__(parent)
        self.table_name = table_name
        self.cursor = cursor
        self.setWindowTitle(f"Добавить запись в {table_name}")
        self.setFixedSize(400, 300)
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        form_layout = QFormLayout()
        
        self.inputs = {}
        
        try:
            self.cursor.execute(f"DESCRIBE `{self.table_name}`")
            columns = self.cursor.fetchall()
            
            for column in columns:
                field = column['Field']
                field_type = column['Type']
                
                label = QLabel(field)
                if 'int' in field_type or 'float' in field_type or 'decimal' in field_type:
                    input_field = QLineEdit()
                    input_field.setPlaceholderText(f"Число ({field_type})")
                else:
                    input_field = QLineEdit()
                    input_field.setPlaceholderText(f"Текст ({field_type})")
                
                self.inputs[field] = input_field
                form_layout.addRow(label, input_field)
            
            layout.addLayout(form_layout)
            
            buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            buttons.accepted.connect(self.accept)
            buttons.rejected.connect(self.reject)
            layout.addWidget(buttons)
            
            self.setLayout(layout)
            
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось получить структуру таблицы:\n{str(e)}")

class StructureDialog(QDialog):
    def __init__(self, parent=None, table_name=None, cursor=None):
        super().__init__(parent)
        self.table_name = table_name
        self.cursor = cursor
        self.setWindowTitle(f"Структура таблицы: {table_name}")
        self.setFixedSize(600, 400)
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        
        try:
            self.cursor.execute(f"DESCRIBE `{self.table_name}`")
            structure = self.cursor.fetchall()
            
            table = QTableWidget()
            table.setRowCount(len(structure))
            table.setColumnCount(6)
            table.setHorizontalHeaderLabels(['Field', 'Type', 'Null', 'Key', 'Default', 'Extra'])
            
            for row_idx, row in enumerate(structure):
                for col_idx, key in enumerate(['Field', 'Type', 'Null', 'Key', 'Default', 'Extra']):
                    value = row[key] if row[key] is not None else "NULL"
                    item = QTableWidgetItem(str(value))
                    table.setItem(row_idx, col_idx, item)
            
            table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            layout.addWidget(table)
            
            buttons = QDialogButtonBox(QDialogButtonBox.Ok)
            buttons.accepted.connect(self.accept)
            layout.addWidget(buttons)
            
            self.setLayout(layout)
            
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось получить структуру таблицы:\n{str(e)}")

class MySQLBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.connection = None
        self.current_database = None
        self.current_table = None
        self.initUI()
        self.apply_styles()
        
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QPushButton {
                background-color: #4CAF50;
                border: none;
                color: white;
                padding: 8px 16px;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
            QLineEdit, QComboBox, QTextEdit {
                padding: 6px;
                border: 2px solid #ddd;
                border-radius: 6px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
                border-color: #4CAF50;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 8px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QTabWidget::pane {
                border: 1px solid #cccccc;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                padding: 8px 16px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background-color: #4CAF50;
                color: white;
            }
            QTableWidget {
                border: 1px solid #cccccc;
                border-radius: 6px;
                background-color: white;
                gridline-color: #ddd;
            }
            QHeaderView::section {
                background-color: #4CAF50;
                color: white;
                padding: 6px;
                border: none;
            }
            QMenuBar {
                background-color: #333;
                color: white;
                padding: 4px;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 4px 8px;
            }
            QMenuBar::item:selected {
                background-color: #4CAF50;
                border-radius: 4px;
            }
            QMenu {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 6px;
            }
            QMenu::item {
                padding: 6px 24px 6px 12px;
            }
            QMenu::item:selected {
                background-color: #4CAF50;
                color: white;
            }
        """)
        
    def initUI(self):
        self.setWindowTitle('MySQL Browser with Query Builder')
        self.setGeometry(100, 100, 1400, 900)
        
        self.create_menu_bar()
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Connection settings
        self.host_label = QLabel("Хост:", central_widget)
        self.host_label.setGeometry(20, 20, 100, 25)
        self.host_input = QLineEdit("localhost", central_widget)
        self.host_input.setGeometry(130, 20, 150, 25)
        
        self.port_label = QLabel("Порт:", central_widget)
        self.port_label.setGeometry(300, 20, 100, 25)
        self.port_input = QLineEdit("3306", central_widget)
        self.port_input.setGeometry(350, 20, 80, 25)
        
        self.username_label = QLabel("Пользователь:", central_widget)
        self.username_label.setGeometry(450, 20, 100, 25)
        self.username_input = QLineEdit("root", central_widget)
        self.username_input.setGeometry(560, 20, 120, 25)
        
        self.password_label = QLabel("Пароль:", central_widget)
        self.password_label.setGeometry(700, 20, 100, 25)
        self.password_input = QLineEdit(central_widget)
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setGeometry(770, 20, 150, 25)
        
        self.connect_btn = QPushButton("Подключиться", central_widget)
        self.connect_btn.setGeometry(940, 20, 120, 25)
        self.connect_btn.clicked.connect(self.connect_to_mysql)
        
        # Database and table selection
        self.db_label = QLabel("База данных:", central_widget)
        self.db_label.setGeometry(20, 60, 100, 25)
        self.db_combo = QComboBox(central_widget)
        self.db_combo.setGeometry(130, 60, 200, 25)
        self.db_combo.currentTextChanged.connect(self.on_database_changed)
        
        self.table_label = QLabel("Таблица:", central_widget)
        self.table_label.setGeometry(350, 60, 100, 25)
        self.table_combo = QComboBox(central_widget)
        self.table_combo.setGeometry(420, 60, 200, 25)
        self.table_combo.currentTextChanged.connect(self.on_table_changed)
        
        # Create tabs for different functionalities
        self.tabs = QTabWidget(central_widget)
        self.tabs.setGeometry(20, 100, 1360, 780)
        
        # Tab 1: Data Browser (existing functionality)
        self.browser_tab = QWidget()
        self.tabs.addTab(self.browser_tab, "Просмотр данных")
        self.setup_browser_tab()
        
        # Tab 2: Query Builder
        self.builder_tab = QWidget()
        self.tabs.addTab(self.builder_tab, "Конструктор запросов")
        self.setup_query_builder_tab()
        
        # Status bar
        self.statusBar().showMessage('Готов к работе')
        
    def create_menu_bar(self):
        menubar = self.menuBar()
        
        # Меню "Меню"
        main_menu = menubar.addMenu('Меню')
        
        about_action = QAction('О программе', self)
        about_action.triggered.connect(self.show_about)
        main_menu.addAction(about_action)
        
        author_action = QAction('Об авторе', self)
        author_action.triggered.connect(self.show_author)
        main_menu.addAction(author_action)
        
        main_menu.addSeparator()
        
        exit_action = QAction('Выход', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        main_menu.addAction(exit_action)
        
        # Меню "База данных"
        db_menu = menubar.addMenu('База данных')
        
        execute_query_action = QAction('Выполнить запрос', self)
        execute_query_action.setShortcut('Ctrl+E')
        execute_query_action.triggered.connect(self.show_query_builder)
        db_menu.addAction(execute_query_action)
        
        add_record_action = QAction('Добавить запись', self)
        add_record_action.setShortcut('Ctrl+I')
        add_record_action.triggered.connect(self.show_insert_dialog)
        db_menu.addAction(add_record_action)
        
        update_data_action = QAction('Обновить данные', self)
        update_data_action.setShortcut('Ctrl+U')
        update_data_action.triggered.connect(self.show_update_dialog)
        db_menu.addAction(update_data_action)
        
        db_menu.addSeparator()
        
        refresh_action = QAction('Обновить', self)
        refresh_action.setShortcut('F5')
        refresh_action.triggered.connect(self.refresh_all)
        db_menu.addAction(refresh_action)
        
        structure_action = QAction('Структура таблицы', self)
        structure_action.triggered.connect(self.show_table_structure)
        db_menu.addAction(structure_action)
    
    def show_about(self):
        dialog = AboutDialog(self)
        dialog.exec_()
    
    def show_author(self):
        dialog = AuthorDialog(self)
        dialog.exec_()
    
    def show_query_builder(self):
        self.tabs.setCurrentIndex(1)
        self.statusBar().showMessage('Конструктор запросов активирован')
    
    def show_insert_dialog(self):
        if not self.current_table:
            QMessageBox.warning(self, "Ошибка", "Выберите таблицу для добавления записи")
            return
        
        dialog = InsertDialog(self, self.current_table, self.cursor)
        if dialog.exec_() == QDialog.Accepted:
            self.execute_insert_from_dialog(dialog)
    
    def execute_insert_from_dialog(self, dialog):
        try:
            columns = []
            values = []
            
            for field, input_field in dialog.inputs.items():
                value = input_field.text().strip()
                if value:
                    columns.append(f"`{field}`")
                    if value.isdigit() or (value.replace('.', '').isdigit() and value.count('.') == 1):
                        values.append(value)
                    else:
                        values.append(f"'{value}'")
            
            if not columns:
                QMessageBox.warning(self, "Ошибка", "Заполните хотя бы одно поле")
                return
            
            columns_str = ", ".join(columns)
            values_str = ", ".join(values)
            
            query = f"INSERT INTO `{self.current_table}` ({columns_str}) VALUES ({values_str})"
            self.cursor.execute(query)
            self.connection.commit()
            
            QMessageBox.information(self, "Успех", "Запись успешно добавлена")
            self.refresh_data()
            
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить запись:\n{str(e)}")
    
    def show_update_dialog(self):
        if not self.current_table:
            QMessageBox.warning(self, "Ошибка", "Выберите таблицу для обновления")
            return
        
        self.tabs.setCurrentIndex(1)
        self.query_type_combo.setCurrentText("UPDATE")
        self.statusBar().showMessage('Режим обновления данных активирован')
    
    def show_table_structure(self):
        if not self.current_table:
            QMessageBox.warning(self, "Ошибка", "Выберите таблицу")
            return
        
        dialog = StructureDialog(self, self.current_table, self.cursor)
        dialog.exec_()
    
    def refresh_all(self):
        if self.current_table:
            self.refresh_data()
            self.statusBar().showMessage('Данные обновлены')
        else:
            self.statusBar().showMessage('Нет активной таблицы для обновления')
    
    def setup_browser_tab(self):
        layout = QVBoxLayout(self.browser_tab)
        
        # Search and filter controls
        search_filter_layout = QHBoxLayout()
        
        self.search_label = QLabel("Поиск по всем полям:")
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self.apply_filters)
        
        self.filter_column_label = QLabel("Колонка для фильтра:")
        self.filter_column_combo = QComboBox()
        self.filter_column_combo.currentTextChanged.connect(self.apply_filters)
        
        self.filter_value_label = QLabel("Значение фильтра:")
        self.filter_value_input = QLineEdit()
        self.filter_value_input.textChanged.connect(self.apply_filters)
        
        search_filter_layout.addWidget(self.search_label)
        search_filter_layout.addWidget(self.search_input)
        search_filter_layout.addWidget(self.filter_column_label)
        search_filter_layout.addWidget(self.filter_column_combo)
        search_filter_layout.addWidget(self.filter_value_label)
        search_filter_layout.addWidget(self.filter_value_input)
        
        # Sort controls
        sort_layout = QHBoxLayout()
        
        self.sort_column_label = QLabel("Сортировать по:")
        self.sort_column_combo = QComboBox()
        
        self.sort_asc_btn = QPushButton("По возрастанию")
        self.sort_asc_btn.clicked.connect(lambda: self.apply_sort('ASC'))
        
        self.sort_desc_btn = QPushButton("По убыванию")
        self.sort_desc_btn.clicked.connect(lambda: self.apply_sort('DESC'))
        
        self.refresh_btn = QPushButton("Обновить данные")
        self.refresh_btn.clicked.connect(self.refresh_data)
        
        sort_layout.addWidget(self.sort_column_label)
        sort_layout.addWidget(self.sort_column_combo)
        sort_layout.addWidget(self.sort_asc_btn)
        sort_layout.addWidget(self.sort_desc_btn)
        sort_layout.addWidget(self.refresh_btn)
        sort_layout.addStretch()
        
        # Table
        self.table_widget = QTableWidget()
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addLayout(search_filter_layout)
        layout.addLayout(sort_layout)
        layout.addWidget(self.table_widget)
        
    def setup_query_builder_tab(self):
        layout = QVBoxLayout(self.builder_tab)
        
        # Query type selection
        query_type_layout = QHBoxLayout()
        query_type_layout.addWidget(QLabel("Тип запроса:"))
        
        self.query_type_combo = QComboBox()
        self.query_type_combo.addItems(["SELECT", "INSERT", "UPDATE", "DELETE"])
        self.query_type_combo.currentTextChanged.connect(self.on_query_type_changed)
        query_type_layout.addWidget(self.query_type_combo)
        
        query_type_layout.addStretch()
        layout.addLayout(query_type_layout)
        
        # Tables and columns selection
        tables_columns_layout = QHBoxLayout()
        
        # Left side - tables and columns
        left_widget = QGroupBox("Таблицы и колонки")
        left_layout = QVBoxLayout(left_widget)
        
        self.tables_list = QComboBox()
        self.tables_list.currentTextChanged.connect(self.on_builder_table_changed)
        left_layout.addWidget(QLabel("Таблицы:"))
        left_layout.addWidget(self.tables_list)
        
        self.columns_list = QListWidget()
        self.columns_list.setSelectionMode(QListWidget.MultiSelection)
        left_layout.addWidget(QLabel("Колонки:"))
        left_layout.addWidget(self.columns_list)
        
        # Right side - query conditions and options
        right_widget = QGroupBox("Условия и параметры")
        right_layout = QVBoxLayout(right_widget)
        
        # WHERE conditions
        self.where_conditions = QTextEdit()
        self.where_conditions.setPlaceholderText("Условия WHERE (например: age > 18 AND name LIKE '%John%')")
        right_layout.addWidget(QLabel("Условия WHERE:"))
        right_layout.addWidget(self.where_conditions)
        
        # ORDER BY
        order_layout = QHBoxLayout()
        order_layout.addWidget(QLabel("Сортировка:"))
        self.order_by_combo = QComboBox()
        order_layout.addWidget(self.order_by_combo)
        self.order_direction_combo = QComboBox()
        self.order_direction_combo.addItems(["ASC", "DESC"])
        order_layout.addWidget(self.order_direction_combo)
        order_layout.addStretch()
        right_layout.addLayout(order_layout)
        
        # LIMIT
        limit_layout = QHBoxLayout()
        limit_layout.addWidget(QLabel("Лимит:"))
        self.limit_input = QLineEdit()
        self.limit_input.setPlaceholderText("Количество строк")
        limit_layout.addWidget(self.limit_input)
        limit_layout.addStretch()
        right_layout.addLayout(limit_layout)
        
        # For INSERT/UPDATE
        self.values_layout = QVBoxLayout()
        right_layout.addLayout(self.values_layout)
        
        tables_columns_layout.addWidget(left_widget)
        tables_columns_layout.addWidget(right_widget)
        layout.addLayout(tables_columns_layout)
        
        # Generated query and controls
        query_controls_layout = QHBoxLayout()
        
        self.generate_btn = QPushButton("Сгенерировать запрос")
        self.generate_btn.clicked.connect(self.generate_query)
        query_controls_layout.addWidget(self.generate_btn)
        
        self.execute_btn = QPushButton("Выполнить запрос")
        self.execute_btn.clicked.connect(self.execute_custom_query)
        query_controls_layout.addWidget(self.execute_btn)
        
        self.clear_btn = QPushButton("Очистить")
        self.clear_btn.clicked.connect(self.clear_query_builder)
        query_controls_layout.addWidget(self.clear_btn)
        
        layout.addLayout(query_controls_layout)
        
        # Generated query display
        self.generated_query = QTextEdit()
        self.generated_query.setPlaceholderText("Здесь будет сгенерированный SQL-запрос")
        layout.addWidget(QLabel("Сгенерированный запрос:"))
        layout.addWidget(self.generated_query)
        
        # Results display
        self.results_table = QTableWidget()
        layout.addWidget(QLabel("Результаты:"))
        layout.addWidget(self.results_table)
        
        # Initially hide INSERT/UPDATE specific controls
        self.on_query_type_changed("SELECT")
    
    def on_builder_table_changed(self, table_name):
        if table_name and self.connection:
            try:
                self.columns_list.clear()
                self.order_by_combo.clear()
                
                self.cursor.execute(f"DESCRIBE `{table_name}`")
                columns = [row['Field'] for row in self.cursor.fetchall()]
                
                self.columns_list.addItems(columns)
                self.order_by_combo.addItems(columns)
                
            except pymysql.Error as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить колонки таблицы:\n{str(e)}")
    
    def on_query_type_changed(self, query_type):
        # Clear previous value inputs
        for i in reversed(range(self.values_layout.count())): 
            widget = self.values_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        
        if query_type in ["INSERT", "UPDATE"]:
            self.values_label = QLabel("Значения для вставки/обновления (формат: колонка=значение):")
            self.values_input = QTextEdit()
            self.values_input.setPlaceholderText("Например:\nname='John'\nage=25\nemail='john@example.com'")
            
            self.values_layout.addWidget(self.values_label)
            self.values_layout.addWidget(self.values_input)
    
    def generate_query(self):
        query_type = self.query_type_combo.currentText()
        table = self.tables_list.currentText()
        
        if not table:
            QMessageBox.warning(self, "Предупреждение", "Выберите таблицу")
            return
        
        if query_type == "SELECT":
            self.generate_select_query()
        elif query_type == "INSERT":
            self.generate_insert_query()
        elif query_type == "UPDATE":
            self.generate_update_query()
        elif query_type == "DELETE":
            self.generate_delete_query()
    
    def generate_select_query(self):
        table = self.tables_list.currentText()
        selected_columns = [item.text() for item in self.columns_list.selectedItems()]
        columns = ", ".join([f"`{col}`" for col in selected_columns]) if selected_columns else "*"
        
        query = f"SELECT {columns} FROM `{table}`"
        
        # WHERE conditions
        where_conditions = self.where_conditions.toPlainText().strip()
        if where_conditions:
            query += f" WHERE {where_conditions}"
        
        # ORDER BY
        order_by = self.order_by_combo.currentText()
        if order_by:
            order_direction = self.order_direction_combo.currentText()
            query += f" ORDER BY `{order_by}` {order_direction}"
        
        # LIMIT
        limit = self.limit_input.text().strip()
        if limit and limit.isdigit():
            query += f" LIMIT {limit}"
        
        self.generated_query.setPlainText(query)
    
    def generate_insert_query(self):
        table = self.tables_list.currentText()
        values_text = self.values_input.toPlainText().strip()
        
        if not values_text:
            QMessageBox.warning(self, "Предупреждение", "Введите значения для вставки")
            return
        
        # Parse values
        columns = []
        values = []
        
        for line in values_text.split('\n'):
            line = line.strip()
            if '=' in line:
                col, val = line.split('=', 1)
                columns.append(col.strip())
                values.append(val.strip())
        
        if not columns:
            QMessageBox.warning(self, "Предупреждение", "Некорректный формат значений")
            return
        
        columns_str = ", ".join([f"`{col}`" for col in columns])
        values_str = ", ".join(values)
        
        query = f"INSERT INTO `{table}` ({columns_str}) VALUES ({values_str})"
        self.generated_query.setPlainText(query)
    
    def generate_update_query(self):
        table = self.tables_list.currentText()
        values_text = self.values_input.toPlainText().strip()
        where_conditions = self.where_conditions.toPlainText().strip()
        
        if not values_text:
            QMessageBox.warning(self, "Предупреждение", "Введите значения для обновления")
            return
        
        if not where_conditions:
            reply = QMessageBox.question(self, "Подтверждение", 
                                       "Вы собираетесь обновить все строки в таблице. Продолжить?",
                                       QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.No:
                return
        
        # Parse set values
        set_parts = []
        for line in values_text.split('\n'):
            line = line.strip()
            if '=' in line:
                set_parts.append(line)
        
        if not set_parts:
            QMessageBox.warning(self, "Предупреждение", "Некорректный формат значений")
            return
        
        set_clause = ", ".join(set_parts)
        query = f"UPDATE `{table}` SET {set_clause}"
        
        if where_conditions:
            query += f" WHERE {where_conditions}"
        
        self.generated_query.setPlainText(query)
    
    def generate_delete_query(self):
        table = self.tables_list.currentText()
        where_conditions = self.where_conditions.toPlainText().strip()
        
        if not where_conditions:
            reply = QMessageBox.question(self, "Подтверждение", 
                                       "Вы собираетесь удалить все строки в таблице. Продолжить?",
                                       QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.No:
                return
        
        query = f"DELETE FROM `{table}`"
        
        if where_conditions:
            query += f" WHERE {where_conditions}"
        
        self.generated_query.setPlainText(query)
    
    def execute_custom_query(self):
        query = self.generated_query.toPlainText().strip()
        
        if not query:
            QMessageBox.warning(self, "Предупреждение", "Нет запроса для выполнения")
            return
        
        try:
            self.cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT'):
                # For SELECT queries, display results
                rows = self.cursor.fetchall()
                
                if not rows:
                    self.results_table.setRowCount(0)
                    self.results_table.setColumnCount(0)
                    QMessageBox.information(self, "Результат", "Запрос выполнен успешно. Нет данных для отображения.")
                    return
                
                columns = list(rows[0].keys())
                
                self.results_table.setRowCount(len(rows))
                self.results_table.setColumnCount(len(columns))
                self.results_table.setHorizontalHeaderLabels(columns)
                
                for row_idx, row in enumerate(rows):
                    for col_idx, column in enumerate(columns):
                        value = row[column]
                        item = QTableWidgetItem(str(value) if value is not None else "NULL")
                        self.results_table.setItem(row_idx, col_idx, item)
                
                QMessageBox.information(self, "Успех", f"Запрос выполнен. Найдено {len(rows)} записей.")
            else:
                # For non-SELECT queries, show affected rows
                affected_rows = self.cursor.rowcount
                self.connection.commit()
                QMessageBox.information(self, "Успех", f"Запрос выполнен. Затронуто строк: {affected_rows}")
                
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка выполнения запроса:\n{str(e)}")
    
    def clear_query_builder(self):
        self.generated_query.clear()
        self.results_table.setRowCount(0)
        self.results_table.setColumnCount(0)
        self.where_conditions.clear()
        self.limit_input.clear()
        if hasattr(self, 'values_input'):
            self.values_input.clear()
        self.columns_list.clearSelection()
    
    def connect_to_mysql(self):
        try:
            host = self.host_input.text() or "localhost"
            port = int(self.port_input.text() or "3306")
            username = self.username_input.text() or "root"
            password = self.password_input.text()
            
            if not password:
                QMessageBox.warning(self, "Ошибка", "Введите пароль для подключения к MySQL")
                return
            
            self.connection = pymysql.connect(
                host=host,
                port=port,
                user=username,
                password=password,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            
            self.cursor = self.connection.cursor()
            self.load_databases()
            self.statusBar().showMessage('Успешное подключение к MySQL')
            
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка подключения", f"Не удалось подключиться к MySQL Server:\n{str(e)}")
            self.statusBar().showMessage('Ошибка подключения')
        except ValueError:
            QMessageBox.critical(self, "Ошибка", "Порт должен быть числом")
    
    def load_databases(self):
        try:
            self.db_combo.clear()
            self.cursor.execute("SHOW DATABASES")
            databases = [row['Database'] for row in self.cursor.fetchall()]
            
            system_dbs = ['information_schema', 'mysql', 'performance_schema', 'sys']
            user_databases = [db for db in databases if db not in system_dbs]
            
            self.db_combo.addItems(user_databases)
            
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить список баз данных:\n{str(e)}")
    
    def on_database_changed(self, database_name):
        if database_name and self.connection:
            try:
                self.connection.select_db(database_name)
                self.current_database = database_name
                self.load_tables()
                self.load_builder_tables()
                self.statusBar().showMessage(f'База данных: {database_name}')
            except pymysql.Error as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось переключиться на базу данных:\n{str(e)}")
    
    def load_tables(self):
        try:
            self.table_combo.clear()
            self.cursor.execute("SHOW TABLES")
            tables = [list(row.values())[0] for row in self.cursor.fetchall()]
            self.table_combo.addItems(tables)
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить список таблиц:\n{str(e)}")
    
    def load_builder_tables(self):
        try:
            self.tables_list.clear()
            self.cursor.execute("SHOW TABLES")
            tables = [list(row.values())[0] for row in self.cursor.fetchall()]
            self.tables_list.addItems(tables)
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить список таблиц для конструктора:\n{str(e)}")
    
    def on_table_changed(self, table_name):
        if table_name and self.connection:
            self.current_table = table_name
            self.load_table_columns()
            self.load_table_data()
    
    def load_table_columns(self):
        try:
            self.filter_column_combo.clear()
            self.sort_column_combo.clear()
            
            self.cursor.execute(f"DESCRIBE `{self.current_table}`")
            columns = [row['Field'] for row in self.cursor.fetchall()]
            
            self.filter_column_combo.addItems(['Все колонки'] + columns)
            self.sort_column_combo.addItems(columns)
            
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить список колонок:\n{str(e)}")
    
    def load_table_data(self, where_clause="", order_by_clause=""):
        try:
            query = f"SELECT * FROM `{self.current_table}`"
            
            if where_clause:
                query += f" WHERE {where_clause}"
            
            if order_by_clause:
                query += f" ORDER BY {order_by_clause}"
            
            self.cursor.execute(query)
            rows = self.cursor.fetchall()
            
            if not rows:
                self.table_widget.setRowCount(0)
                self.table_widget.setColumnCount(0)
                self.statusBar().showMessage(f'Таблица: {self.current_table} | Записей: 0')
                return
            
            columns = list(rows[0].keys())
            
            self.table_widget.setRowCount(len(rows))
            self.table_widget.setColumnCount(len(columns))
            self.table_widget.setHorizontalHeaderLabels(columns)
            
            for row_idx, row in enumerate(rows):
                for col_idx, column in enumerate(columns):
                    value = row[column]
                    item = QTableWidgetItem(str(value) if value is not None else "NULL")
                    self.table_widget.setItem(row_idx, col_idx, item)
            
            self.statusBar().showMessage(f'Таблица: {self.current_table} | Записей: {len(rows)}')
            
        except pymysql.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные:\n{str(e)}")
    
    def apply_filters(self):
        if not self.current_table:
            return
        
        search_text = self.search_input.text().strip()
        filter_column = self.filter_column_combo.currentText()
        filter_value = self.filter_value_input.text().strip()
        
        where_conditions = []
        
        if search_text:
            try:
                self.cursor.execute(f"DESCRIBE `{self.current_table}`")
                columns_info = self.cursor.fetchall()
                
                text_columns = []
                for col_info in columns_info:
                    field_type = col_info['Type'].lower()
                    if any(text_type in field_type for text_type in ['char', 'varchar', 'text', 'blob']):
                        text_columns.append(col_info['Field'])
                
                if text_columns:
                    search_conditions = []
                    for column in text_columns:
                        search_conditions.append(f"`{column}` LIKE '%{search_text}%'")
                    where_conditions.append("(" + " OR ".join(search_conditions) + ")")
                    
            except pymysql.Error as e:
                print(f"Ошибка при определении типов колонок: {e}")
        
        if filter_value and filter_column != 'Все колонки':
            try:
                self.cursor.execute(f"DESCRIBE `{self.current_table}`")
                columns_info = self.cursor.fetchall()
                
                column_type = None
                for col_info in columns_info:
                    if col_info['Field'] == filter_column:
                        column_type = col_info['Type'].lower()
                        break
                
                if column_type and any(num_type in column_type for num_type in ['int', 'decimal', 'float', 'double']):
                    try:
                        numeric_value = float(filter_value) if '.' in filter_value else int(filter_value)
                        where_conditions.append(f"`{filter_column}` = {numeric_value}")
                    except ValueError:
                        where_conditions.append(f"`{filter_column}` = '{filter_value}'")
                else:
                    where_conditions.append(f"`{filter_column}` = '{filter_value}'")
                    
            except pymysql.Error as e:
                print(f"Ошибка при определении типа колонки: {e}")
                where_conditions.append(f"`{filter_column}` = '{filter_value}'")
        
        where_clause = " AND ".join(where_conditions) if where_conditions else ""
        self.load_table_data(where_clause)
    
    def apply_sort(self, sort_direction):
        if not self.current_table or not self.sort_column_combo.currentText():
            return
        
        sort_column = self.sort_column_combo.currentText()
        order_by_clause = f"`{sort_column}` {sort_direction}"
        self.load_table_data(order_by_clause=order_by_clause)
    
    def refresh_data(self):
        if self.current_table:
            self.load_table_data()
    
    def closeEvent(self, event):
        if self.connection:
            self.connection.close()
        event.accept()

def main():
    app = QApplication(sys.argv)
    
    window = MySQLBrowser()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
