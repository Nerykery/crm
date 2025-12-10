import sys
import json
from datetime import datetime
from typing import Dict, List, Optional, Any

import requests
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QTableWidget, QTableWidgetItem, 
                               QPushButton, QLabel, QLineEdit, QTextEdit, 
                               QComboBox, QDateEdit, QMessageBox, QTabWidget,
                               QFormLayout, QGroupBox, QDialog, QDialogButtonBox)
from PySide6.QtCore import Qt, QDate, QLocale
from PySide6.QtGui import QFont, QDoubleValidator


class CRMClient:
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def test_connection(self) -> bool:
        try:
            response = self.session.get(f"{self.base_url}/Catalog_Контрагенты")
            return response.status_code in [200, 401]
        except:
            return False
    
    def get_counterparties(self) -> List[Dict]:
        try:
            response = self.session.get(
                f"{self.base_url}/Catalog_Контрагенты",
                params={"$format": "json"}
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('value', [])
        except Exception as e:
            print(f"Ошибка при получении контрагентов: {e}")
        return []
    
    def get_counterparty_by_id(self, counterparty_id: str) -> Optional[Dict]:
        try:
            counterparties = self.get_counterparties()
            for counterparty in counterparties:
                if counterparty.get('Ref_Key') == counterparty_id:
                    return counterparty
        except Exception as e:
            print(f"Ошибка при поиске контрагента: {e}")
        return None
    
    def get_orders(self) -> List[Dict]:
        """Получение списка заказов"""
        try:
            response = self.session.get(
                f"{self.base_url}/Document_ЗаказПокупателя",
                params={
                    "$format": "json",
                    "$expand": "Контрагент"  # Запрашиваем расширенные данные контрагента
                }
            )
            if response.status_code == 200:
                data = response.json()
                orders = data.get('value', [])
                
                # Обрабатываем каждый заказ, чтобы получить название контрагента
                for order in orders:
                    # Получаем данные контрагента из расширенного поля
                    counterparty_data = order.get('Контрагент', {})
                    if counterparty_data:
                        order['Контрагент_Description'] = counterparty_data.get('Description', '')
                
                return orders
        except Exception as e:
            print(f"Ошибка при получении заказов: {e}")
        return []
    
    def create_counterparty(self, counterparty_data: Dict) -> Optional[str]:
        """Создание нового контрагента"""
        try:
            response = self.session.post(
                f"{self.base_url}/Catalog_Контрагенты",
                json=counterparty_data
            )
            
            if response.status_code in [200, 201]:
                return "Контрагент успешно создан"
            else:
                return f"Ошибка: {response.status_code} - {response.text}"
        except Exception as e:
            return f"Ошибка при создании контрагента: {e}"
    
    def create_order(self, order_data: Dict) -> Optional[str]:
        """Создание нового заказа"""
        try:
            # Форматируем дату для 1С
            if 'Date' in order_data:
                order_data['Date'] = order_data['Date'].strftime('%Y-%m-%dT%H:%M:%S')
            
            # Форматируем сумму с двумя десятичными знаками
            if 'СуммаДокумента' in order_data:
                order_data['СуммаДокумента'] = float(order_data['СуммаДокумента'])
            
            response = self.session.post(
                f"{self.base_url}/Document_ЗаказПокупателя",
                json=order_data
            )
            
            if response.status_code in [200, 201]:
                return "Заказ успешно создан"
            else:
                return f"Ошибка: {response.status_code} - {response.text}"
        except Exception as e:
            return f"Ошибка при создании заказа: {e}"
    
    def update_counterparty(self, counterparty_id: str, data: Dict) -> Optional[str]:
        """Обновление данных контрагента"""
        try:
            response = self.session.patch(
                f"{self.base_url}/Catalog_Контрагенты(guid'{counterparty_id}')",
                json=data
            )
            
            if response.status_code in [200, 204]:
                return "Данные успешно обновлены"
            else:
                return f"Ошибка: {response.status_code}"
        except Exception as e:
            return f"Ошибка при обновлении: {e}"
    
    def get_counterparty_details(self, counterparty_id: str) -> Optional[Dict]:
        """Получение детальной информации о контрагенте"""
        try:
            response = self.session.get(
                f"{self.base_url}/Catalog_Контрагенты(guid'{counterparty_id}')",
                params={"$format": "json"}
            )
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Ошибка при получении деталей контрагента: {e}")
        return None
    
    def get_order_details(self, order_id: str) -> Optional[Dict]:
        """Получение детальной информации о заказе"""
        try:
            # Убираем кавычки и лишние символы из GUID если они есть
            clean_order_id = order_id.strip().strip("'\"")
            
            # Запрашиваем заказ БЕЗ $expand (так как 1С не поддерживает его для одиночных сущностей)
            url = f"{self.base_url}/Document_ЗаказПокупателя(guid'{clean_order_id}')"
            print(f"Запрашиваем детали заказа по URL: {url}")
            
            response = self.session.get(
                url,
                params={"$format": "json"}
            )
            
            print(f"Статус ответа заказа: {response.status_code}")
            
            if response.status_code == 200:
                order_data = response.json()
                print(f"Получены данные заказа: {order_data}")
                
                # Получаем ключ контрагента из заказа
                counterparty_key = order_data.get('Контрагент_Key')
                if counterparty_key:
                    print(f"Ключ контрагента: {counterparty_key}")
                    
                    # Запрашиваем данные контрагента отдельно
                    counterparty_url = f"{self.base_url}/Catalog_Контрагенты(guid'{counterparty_key}')"
                    print(f"Запрашиваем контрагента по URL: {counterparty_url}")
                    
                    counterparty_response = self.session.get(
                        counterparty_url,
                        params={"$format": "json"}
                    )
                    
                    print(f"Статус ответа контрагента: {counterparty_response.status_code}")
                    
                    if counterparty_response.status_code == 200:
                        counterparty_data = counterparty_response.json()
                        print(f"Получены данные контрагента: {counterparty_data}")
                        # Добавляем название контрагента в данные заказа
                        order_data['Контрагент_Description'] = counterparty_data.get('Description', '')
                    else:
                        print(f"Ошибка при получении контрагента: {counterparty_response.status_code}")
                        order_data['Контрагент_Description'] = ''
                else:
                    print("Ключ контрагента не найден в данных заказа")
                    order_data['Контрагент_Description'] = ''
                
                return order_data
            else:
                print(f"Ошибка HTTP при получении заказа: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Исключение при получении деталей заказа: {e}")
        return None


class CounterpartyDialog(QDialog):
    """Диалог создания/редактирования контрагента"""
    
    def __init__(self, client: CRMClient, counterparty_id: str = None, parent=None):
        super().__init__(parent)
        self.client = client
        self.counterparty_id = counterparty_id
        
        if counterparty_id:
            self.setWindowTitle("Редактирование контрагента")
            self.load_data()
        else:
            self.setWindowTitle("Создание контрагента")
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.inn_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        
        form_layout.addRow("Наименование*:", self.name_input)
        form_layout.addRow("ИНН:", self.inn_input)
        form_layout.addRow("Телефон:", self.phone_input)
        form_layout.addRow("Email:", self.email_input)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        self.setFixedSize(400, 200)
    
    def load_data(self):
        """Загрузка данных контрагента для редактирования"""
        if not self.counterparty_id:
            return
        
        details = self.client.get_counterparty_details(self.counterparty_id)
        if details:
            self.name_input.setText(details.get('Description', ''))
            self.inn_input.setText(details.get('ИНН', ''))
            self.phone_input.setText(details.get('Телефон', ''))
            self.email_input.setText(details.get('Email', ''))
    
    def get_data(self):
        """Получение данных из формы"""
        return {
            'Description': self.name_input.text(),
            'ИНН': self.inn_input.text(),
            'Телефон': self.phone_input.text(),
            'Email': self.email_input.text()
        }


class OrderDialog(QDialog):
    """Диалог просмотра деталей заказа"""
    
    def __init__(self, client: CRMClient, order_id: str, parent=None):
        super().__init__(parent)
        self.client = client
        self.order_id = order_id
        self.setWindowTitle("Детали заказа")
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        self.number_label = QLabel()
        self.date_label = QLabel()
        self.counterparty_label = QLabel()
        self.amount_label = QLabel()
        self.status_label = QLabel()
        self.comment_text = QTextEdit()
        self.comment_text.setReadOnly(True)
        self.comment_text.setMaximumHeight(100)
        
        form_layout.addRow("Номер:", self.number_label)
        form_layout.addRow("Дата:", self.date_label)
        form_layout.addRow("Контрагент:", self.counterparty_label)
        form_layout.addRow("Сумма:", self.amount_label)
        form_layout.addRow("Статус:", self.status_label)
        form_layout.addRow("Комментарий:", self.comment_text)
        
        layout.addLayout(form_layout)
        
        # Кнопка закрытия
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        self.setFixedSize(500, 350)
    
    def load_data(self):
        """Загрузка данных заказа"""
        print(f"OrderDialog: Запрашиваем детали заказа ID: {self.order_id}")  # Отладочная печать
        
        details = self.client.get_order_details(self.order_id)
        print(f"OrderDialog: Получены детали: {details}")  # Отладочная печать
        
        if details:
            number = details.get('Number', '').strip()
            print(f"OrderDialog: Номер заказа: '{number}'")  # Отладочная печать
            self.number_label.setText(number if number else 'Не указан')
            
            date = details.get('Date', '')
            print(f"OrderDialog: Дата заказа: '{date}'")  # Отладочная печать
            if date:
                date = date[:10]  # Берем только дату
                self.date_label.setText(date)
            else:
                self.date_label.setText('Не указана')
            
            counterparty = details.get('Контрагент_Description', '')
            print(f"OrderDialog: Контрагент: '{counterparty}'")  # Отладочная печать
            self.counterparty_label.setText(counterparty if counterparty else 'Не указан')
            
            amount = details.get('СуммаДокумента', 0)
            print(f"OrderDialog: Сумма: '{amount}'")  # Отладочная печать
            self.amount_label.setText(f"{float(amount):.2f}" if amount else "0.00")
            
            # Форматируем статус для отображения
            status = details.get('Статус', '')
            print(f"OrderDialog: Статус: '{status}'")  # Отладочная печать
            if status == "ВОбработке":
                display_status = "В обработке"
            else:
                display_status = status
            self.status_label.setText(display_status if display_status else 'Не указан')
            
            comment = details.get('Комментарий', '')
            print(f"OrderDialog: Комментарий: '{comment}'")  # Отладочная печать
            self.comment_text.setText(comment if comment else 'Нет комментария')
        else:
            print("OrderDialog: Данные заказа не получены")  # Отладочная печать
            # Если данные не получены, показываем сообщение
            self.number_label.setText("Не удалось загрузить данные")
            self.date_label.setText("")
            self.counterparty_label.setText("")
            self.amount_label.setText("")
            self.status_label.setText("")
            self.comment_text.setText("Проверьте соединение с 1С")


class CounterpartyDetailsDialog(QDialog):
    """Диалог просмотра деталей контрагента"""
    
    def __init__(self, client: CRMClient, counterparty_id: str, parent=None):
        super().__init__(parent)
        self.client = client
        self.counterparty_id = counterparty_id
        self.setWindowTitle("Детали контрагента")
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        self.name_label = QLabel()
        self.inn_label = QLabel()
        self.phone_label = QLabel()
        self.email_label = QLabel()
        
        form_layout.addRow("Наименование:", self.name_label)
        form_layout.addRow("ИНН:", self.inn_label)
        form_layout.addRow("Телефон:", self.phone_label)
        form_layout.addRow("Email:", self.email_label)
        
        layout.addLayout(form_layout)
        
        # Кнопка закрытия
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        self.setFixedSize(400, 200)
    
    def load_data(self):
        """Загрузка данных контрагента"""
        details = self.client.get_counterparty_details(self.counterparty_id)
        if details:
            self.name_label.setText(details.get('Description', ''))
            self.inn_label.setText(details.get('ИНН', ''))
            self.phone_label.setText(details.get('Телефон', ''))
            self.email_label.setText(details.get('Email', ''))


class ConnectionDialog(QDialog):
    """Диалог подключения к 1С"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройка подключения к 1С")
        self.setFixedSize(400, 200)
        
        layout = QVBoxLayout()
        
        # URL
        url_layout = QVBoxLayout()
        url_layout.addWidget(QLabel("URL сервера 1С:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("http://localhost/odata/standard.odata")
        url_layout.addWidget(self.url_input)
        layout.addLayout(url_layout)
        
        layout.addSpacing(20)
        
        # Примеры
        examples_label = QLabel("Примеры:")
        examples_label.setStyleSheet("color: gray; font-size: 10pt;")
        layout.addWidget(examples_label)
        
        examples_text = QLabel(
            "• http://localhost/odata/standard.odata\n"
            "• http://192.168.1.100/odata/standard.odata\n"
            "• http://server-name/odata/standard.odata"
        )
        examples_text.setStyleSheet("color: gray; font-size: 9pt;")
        layout.addWidget(examples_text)
        
        # Кнопки
        button_layout = QHBoxLayout()
        self.test_button = QPushButton("Тест подключения")
        self.save_button = QPushButton("Подключиться")
        button_layout.addWidget(self.test_button)
        button_layout.addWidget(self.save_button)
        layout.addLayout(button_layout)
        
        # Статус
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: gray")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
        # Пример URL
        self.url_input.setText("http://localhost/baza/odata/standard.odata")
        
        # Подключение сигналов
        self.test_button.clicked.connect(self.test_connection)
        self.save_button.clicked.connect(self.accept)
    
    def test_connection(self):
        """Тестирование подключения"""
        url = self.url_input.text()
        
        if not url:
            self.status_label.setText("Введите URL сервера")
            self.status_label.setStyleSheet("color: red")
            return
        
        # Проверяем формат URL
        if not url.startswith('http'):
            self.status_label.setText("URL должен начинаться с http:// или https://")
            self.status_label.setStyleSheet("color: red")
            return
        
        client = CRMClient(url)
        if client.test_connection():
            self.status_label.setText("Подключение успешно!")
            self.status_label.setStyleSheet("color: green")
        else:
            self.status_label.setText("Ошибка подключения. Проверьте URL и доступность сервера.")
            self.status_label.setStyleSheet("color: red")
    
    def get_connection_data(self):
        """Получение данных подключения"""
        return {
            'url': self.url_input.text()
        }


class CounterpartiesTab(QWidget):
    """Вкладка контрагентов"""
    
    def __init__(self, client: CRMClient):
        super().__init__()
        self.client = client
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Панель управления
        control_layout = QHBoxLayout()
        
        # Кнопка создания нового контрагента
        self.create_button = QPushButton("+ Создать контрагента")
        self.create_button.clicked.connect(self.create_counterparty)
        control_layout.addWidget(self.create_button)
        
        control_layout.addStretch()
        
        self.refresh_button = QPushButton("Обновить")
        self.refresh_button.clicked.connect(self.load_data)
        control_layout.addWidget(self.refresh_button)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по названию...")
        self.search_input.textChanged.connect(self.filter_table)
        control_layout.addWidget(QLabel("Поиск:"))
        control_layout.addWidget(self.search_input)
        
        layout.addLayout(control_layout)
        
        # Таблица контрагентов
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels([
            "ID", "Наименование", "ИНН"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        
        # Делаем таблицу readonly
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        # Убираем нумерацию строк
        self.table.verticalHeader().setVisible(False)
        
        # Настраиваем двойной клик
        self.table.itemDoubleClicked.connect(self.show_counterparty_details)
        
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_data(self):
        """Загрузка данных контрагентов"""
        counterparties = self.client.get_counterparties()
        self.all_counterparties = counterparties  # Сохраняем для фильтрации
        
        self.table.setRowCount(len(counterparties))
        
        for row, counterparty in enumerate(counterparties):
            self.table.setItem(row, 0, QTableWidgetItem(counterparty.get('Ref_Key', '')))
            self.table.setItem(row, 1, QTableWidgetItem(counterparty.get('Description', '')))
            self.table.setItem(row, 2, QTableWidgetItem(counterparty.get('ИНН', '')))
    
    def filter_table(self):
        """Фильтрация таблицы по поисковому запросу"""
        search_text = self.search_input.text().lower()
        
        if not search_text:
            self.load_data()
            return
        
        filtered_counterparties = []
        for counterparty in self.all_counterparties:
            name = counterparty.get('Description', '').lower()
            inn = counterparty.get('ИНН', '').lower()
            
            if search_text in name or search_text in inn:
                filtered_counterparties.append(counterparty)
        
        self.table.setRowCount(len(filtered_counterparties))
        
        for row, counterparty in enumerate(filtered_counterparties):
            self.table.setItem(row, 0, QTableWidgetItem(counterparty.get('Ref_Key', '')))
            self.table.setItem(row, 1, QTableWidgetItem(counterparty.get('Description', '')))
            self.table.setItem(row, 2, QTableWidgetItem(counterparty.get('ИНН', '')))
    
    def create_counterparty(self):
        """Создание нового контрагента"""
        dialog = CounterpartyDialog(self.client, None, self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            
            if not data['Description']:
                QMessageBox.warning(self, "Ошибка", "Введите наименование контрагента")
                return
            
            result = self.client.create_counterparty(data)
            QMessageBox.information(self, "Результат", result)
            
            if "успешно" in result.lower():
                self.load_data()
    
    def show_counterparty_details(self, item):
        """Показать детальную информацию о контрагенте по двойному клику"""
        row = item.row()
        counterparty_id = self.table.item(row, 0).text()
        
        dialog = CounterpartyDetailsDialog(self.client, counterparty_id, self)
        dialog.exec()


class OrdersTab(QWidget):
    """Вкладка заказов"""
    
    def __init__(self, client: CRMClient):
        super().__init__()
        self.client = client
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Панель управления
        control_layout = QHBoxLayout()
        self.refresh_button = QPushButton("Обновить")
        self.refresh_button.clicked.connect(self.load_data)
        control_layout.addWidget(self.refresh_button)
        control_layout.addStretch()
        
        # Фильтр по дате
        date_filter_layout = QHBoxLayout()
        date_filter_layout.addWidget(QLabel("Дата с:"))
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addMonths(-1))
        self.date_from.setCalendarPopup(True)
        date_filter_layout.addWidget(self.date_from)
        
        date_filter_layout.addWidget(QLabel("по:"))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        date_filter_layout.addWidget(self.date_to)
        
        self.filter_button = QPushButton("Применить фильтр")
        self.filter_button.clicked.connect(self.apply_date_filter)
        date_filter_layout.addWidget(self.filter_button)
        
        control_layout.addLayout(date_filter_layout)
        layout.addLayout(control_layout)
        
        # Таблица заказов
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Номер", "Дата", "Контрагент", "Сумма", "Статус"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        
        # Делаем таблицу readonly
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        # Убираем нумерацию строк
        self.table.verticalHeader().setVisible(False)
        
        # Настраиваем двойной клик
        self.table.itemDoubleClicked.connect(self.show_order_details)
        
        layout.addWidget(self.table)
        
        # Создание нового заказа
        order_group = QGroupBox("Создать новый заказ")
        order_layout = QFormLayout()
        
        self.order_date = QDateEdit()
        self.order_date.setDate(QDate.currentDate())
        self.order_date.setCalendarPopup(True)
        
        self.counterparty_combo = QComboBox()
        self.load_counterparties()
        
        self.order_amount = QLineEdit()
        self.order_amount.setPlaceholderText("0.00")
        # Исправляем валидатор для работы с точкой
        locale = QLocale(QLocale.English, QLocale.UnitedStates)
        validator = QDoubleValidator(0.00, 999999999.99, 2)
        validator.setLocale(locale)
        validator.setNotation(QDoubleValidator.StandardNotation)
        self.order_amount.setValidator(validator)
        
        self.order_status = QComboBox()
        # Добавляем элементы с отображаемым текстом и данными
        self.order_status.addItem("Новый", "Новый")
        self.order_status.addItem("В обработке", "ВОбработке")
        self.order_status.addItem("Выполнен", "Выполнен")
        self.order_status.addItem("Отменен", "Отменен")
        
        self.order_comment = QTextEdit()
        self.order_comment.setMaximumHeight(80)
        
        order_layout.addRow("Дата*:", self.order_date)
        order_layout.addRow("Контрагент*:", self.counterparty_combo)
        order_layout.addRow("Сумма*:", self.order_amount)
        order_layout.addRow("Статус*:", self.order_status)
        order_layout.addRow("Комментарий:", self.order_comment)
        
        self.create_button = QPushButton("Создать заказ")
        self.create_button.clicked.connect(self.create_order)
        order_layout.addRow("", self.create_button)
        
        order_group.setLayout(order_layout)
        layout.addWidget(order_group)
        
        self.setLayout(layout)
    
    def load_counterparties(self):
        """Загрузка списка контрагентов в комбобокс"""
        counterparties = self.client.get_counterparties()
        self.counterparty_combo.clear()
        
        # Добавляем пустой элемент
        self.counterparty_combo.addItem("-- Выберите контрагента --", "")
        
        for counterparty in counterparties:
            name = counterparty.get('Description', 'Без названия')
            inn = counterparty.get('ИНН', '')
            if inn:
                display_text = f"{name} (ИНН: {inn})"
            else:
                display_text = name
            self.counterparty_combo.addItem(display_text, counterparty.get('Ref_Key'))
    
    def load_data(self):
        """Загрузка данных заказов"""
        orders = self.client.get_orders()
        self.all_orders = orders  # Сохраняем для фильтрации
        
        self.display_orders(orders)
        
        # Обновляем список контрагентов
        self.load_counterparties()
    
    def display_orders(self, orders):
        """Отображение заказов в таблице"""
        self.table.setRowCount(len(orders))
        
        for row, order in enumerate(orders):
            self.table.setItem(row, 0, QTableWidgetItem(order.get('Ref_Key', '')))
            self.table.setItem(row, 1, QTableWidgetItem(order.get('Number', '').strip()))
            
            date = order.get('Date', '')
            if date:
                date = date[:10]  # Берем только дату
            self.table.setItem(row, 2, QTableWidgetItem(date))
            
            # Получаем название контрагента
            counterparty_name = order.get('Контрагент_Description', '')
            if not counterparty_name:
                # Если не получили из расширенного поля, ищем вручную
                counterparty_id = order.get('Контрагент_Key')
                if counterparty_id:
                    counterparty = self.client.get_counterparty_by_id(counterparty_id)
                    if counterparty:
                        counterparty_name = counterparty.get('Description', '')
            
            self.table.setItem(row, 3, QTableWidgetItem(counterparty_name))
            
            # Форматируем сумму с двумя десятичными знаками
            amount = order.get('СуммаДокумента', 0)
            amount_str = f"{float(amount):.2f}" if amount else "0.00"
            self.table.setItem(row, 4, QTableWidgetItem(amount_str))
            
            # Форматируем статус для отображения
            status = order.get('Статус', '')
            display_status = self.format_status_for_display(status)
            self.table.setItem(row, 5, QTableWidgetItem(display_status))
    
    def apply_date_filter(self):
        """Применение фильтра по дате"""
        if not hasattr(self, 'all_orders'):
            return
        
        date_from = self.date_from.date().toPython()
        date_to = self.date_to.date().toPython()
        
        filtered_orders = []
        for order in self.all_orders:
            order_date_str = order.get('Date', '')
            if order_date_str:
                try:
                    order_date = datetime.strptime(order_date_str[:10], '%Y-%m-%d').date()
                    if date_from <= order_date <= date_to:
                        filtered_orders.append(order)
                except:
                    continue
        
        self.display_orders(filtered_orders)
    
    def format_status_for_display(self, status: str) -> str:
        """Форматирование статуса для отображения пользователю"""
        status_mapping = {
            "Новый": "Новый",
            "ВОбработке": "В обработке",
            "Выполнен": "Выполнен",
            "Отменен": "Отменен"
        }
        return status_mapping.get(status, status)
    
    def create_order(self):
        """Создание нового заказа"""
        counterparty_key = self.counterparty_combo.currentData()
        if not counterparty_key:
            QMessageBox.warning(self, "Ошибка", "Выберите контрагента")
            return
        
        try:
            # Используем QLocale для корректного парсинга чисел с точкой
            locale = QLocale(QLocale.English, QLocale.UnitedStates)
            amount_text = self.order_amount.text().replace(',', '.')
            amount = locale.toDouble(amount_text)[0]
            
            if amount <= 0:
                QMessageBox.warning(self, "Ошибка", "Сумма должна быть больше 0")
                return
        except (ValueError, AttributeError):
            QMessageBox.warning(self, "Ошибка", "Введите корректную сумму")
            return
        
        # Получаем значение статуса через currentData() для отправки в 1С
        order_status = self.order_status.currentData()
        if not order_status:
            order_status = self.order_status.currentText()  # fallback
        
        order_data = {
            'Date': self.order_date.date().toPython(),
            'Контрагент_Key': counterparty_key,
            'СуммаДокумента': amount,
            'Статус': order_status,  # Используем значение без пробелов
            'Комментарий': self.order_comment.toPlainText()
        }
        
        result = self.client.create_order(order_data)
        QMessageBox.information(self, "Результат", result)
        
        if "успешно" in result.lower():
            self.load_data()
            # Очистка формы
            self.order_amount.clear()
            self.order_comment.clear()
            # Установка значений по умолчанию
            self.order_date.setDate(QDate.currentDate())
            self.order_status.setCurrentIndex(0)
            self.counterparty_combo.setCurrentIndex(0)
    
    def show_order_details(self, item):
        """Показать детальную информацию о заказе по двойному клику"""
        row = item.row()
        order_id = self.table.item(row, 0).text()
        print(f"OrdersTab: Двойной клик на заказе с ID: {order_id}")  # Отладочная печать
        
        dialog = OrderDialog(self.client, order_id, self)
        dialog.exec()


class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        self.client = None
        self.init_ui()
        self.show_connection_dialog()
    
    def init_ui(self):
        self.setWindowTitle("CRM System - 1C Integration")
        self.setGeometry(100, 100, 1200, 800)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout()
        
        # Заголовок
        title_label = QLabel("CRM System - Интеграция с 1С")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # Подзаголовок
        subtitle_label = QLabel("Учебная практика - Управление контрагентами и заказами")
        subtitle_font = QFont()
        subtitle_font.setPointSize(10)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setStyleSheet("color: gray;")
        main_layout.addWidget(subtitle_label)
        
        # Виджет вкладок
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Статус подключения
        self.status_label = QLabel("Не подключено к 1С")
        self.status_label.setStyleSheet("color: red; padding: 5px; background-color: #f8d7da; border: 1px solid #f5c6cb; border-radius: 3px;")
        main_layout.addWidget(self.status_label)
        
        central_widget.setLayout(main_layout)
        
        # Меню
        menubar = self.menuBar()
        file_menu = menubar.addMenu("Файл")
        
        connection_action = file_menu.addAction("Настройки подключения")
        connection_action.triggered.connect(self.show_connection_dialog)
        
        file_menu.addSeparator()
        
        exit_action = file_menu.addAction("Выход")
        exit_action.triggered.connect(self.close)
        
        help_menu = menubar.addMenu("Справка")
        about_action = help_menu.addAction("О программе")
        about_action.triggered.connect(self.show_about)
    
    def show_connection_dialog(self):
        """Показать диалог подключения"""
        dialog = ConnectionDialog(self)
        
        # Сохраняем предыдущие настройки, если они есть
        if self.client:
            dialog.url_input.setText(self.client.base_url)
        
        if dialog.exec() == QDialog.Accepted:
            connection_data = dialog.get_connection_data()
            
            # Создание клиента
            self.client = CRMClient(connection_data['url'])
            
            # Тест подключения
            if self.client.test_connection():
                self.status_label.setText(f"Подключено к 1С: {connection_data['url']}")
                self.status_label.setStyleSheet("color: green; padding: 5px; background-color: #d4edda; border: 1px solid #c3e6cb; border-radius: 3px;")
                self.setup_tabs()
            else:
                self.status_label.setText(f"Ошибка подключения к: {connection_data['url']}")
                self.status_label.setStyleSheet("color: red; padding: 5px; background-color: #f8d7da; border: 1px solid #f5c6cb; border-radius: 3px;")
                QMessageBox.warning(self, "Ошибка подключения", 
                                  "Не удалось подключиться к 1С. Проверьте:\n"
                                  "1. Правильность URL\n"
                                  "2. Доступность сервера 1С\n"
                                  "3. Наличие публикации OData в 1С")
    
    def setup_tabs(self):
        """Настройка вкладок при успешном подключении"""
        # Очистка старых вкладок
        self.tabs.clear()
        
        # Добавление вкладок
        self.tabs.addTab(CounterpartiesTab(self.client), "Контрагенты")
        self.tabs.addTab(OrdersTab(self.client), "Заказы")
    
    def show_about(self):
        """Показать информацию о программе"""
        QMessageBox.about(self, "О программе",
                         "CRM System - Интеграция с 1С\n\n"
                         "Версия 1.0\n"
                         "Учебная практика\n\n"
                         "Функции:\n"
                         "• Создание и просмотр контрагентов\n"
                         "• Просмотр и создание заказов\n"
                         "• Детальная информация по двойному клику\n"
                         "• Работа с 1С через HTTP (OData)\n\n"
                         "Используемые технологии:\n"
                         "• Python 3\n"
                         "• PySide6 для GUI\n"
                         "• Requests для HTTP-запросов")


def main():
    """Основная функция"""
    app = QApplication(sys.argv)
    
    # Настройка стиля
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()