from matplotlib.figure import Figure
from PyQt5 import QtWidgets, QtCore
from PyQt5.QtWidgets import (QMainWindow, QVBoxLayout, QWidget, QHBoxLayout, QPushButton,
                              QCheckBox, QLabel, QGroupBox, QDialog, QDialogButtonBox,
                              QDateTimeEdit, QComboBox, QFileDialog, QFormLayout)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from datetime import datetime
import csv
import DB
import config
import logger


class RussianNavigationToolbar(NavigationToolbar):
    """Панель инструментов matplotlib с русскими подсказками"""
    toolitems = (
        ('Home', 'Вернуться к исходному виду', 'home', 'home'),
        ('Back', 'Назад к предыдущему виду', 'back', 'back'),
        ('Forward', 'Вперед к следующему виду', 'forward', 'forward'),
        (None, None, None, None),
        ('Pan', 'Панорама: левая кнопка мыши - перемещение, правая - масштаб по осям', 'move', 'pan'),
        ('Zoom', 'Увеличить область', 'zoom_to_rect', 'zoom'),
        ('Subplots', 'Настроить отступы и размещение подграфиков', 'subplots', 'configure_subplots'),
        ('Customize', 'Редактировать параметры осей, кривых и изображений', 'qt4_editor_options', 'edit_parameters'),
        (None, None, None, None),
        ('Save', 'Сохранить график', 'filesave', 'save_figure'),
    )


class ExportDialog(QDialog):
    """Диалог выбора параметров экспорта данных"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Экспорт данных")
        self.setModal(True)

        layout = QFormLayout()

        # Выбор периода
        self.start_datetime = QDateTimeEdit()
        self.start_datetime.setDateTime(QtCore.QDateTime.currentDateTime().addDays(-7))
        self.start_datetime.setCalendarPopup(True)
        self.start_datetime.setDisplayFormat("dd.MM.yyyy HH:mm:ss")

        self.end_datetime = QDateTimeEdit()
        self.end_datetime.setDateTime(QtCore.QDateTime.currentDateTime())
        self.end_datetime.setCalendarPopup(True)
        self.end_datetime.setDisplayFormat("dd.MM.yyyy HH:mm:ss")

        # Выбор формата
        self.format_combo = QComboBox()
        self.format_combo.addItems(["TXT", "CSV", "XLSX"])

        layout.addRow("Начало периода:", self.start_datetime)
        layout.addRow("Конец периода:", self.end_datetime)
        layout.addRow("Формат файла:", self.format_combo)

        # Кнопки
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        main_layout = QVBoxLayout()
        main_layout.addLayout(layout)
        main_layout.addWidget(buttons)
        self.setLayout(main_layout)

    def get_parameters(self):
        """Получить параметры экспорта"""
        return {
            'start_time': self.start_datetime.dateTime().toPyDateTime(),
            'end_time': self.end_datetime.dateTime().toPyDateTime(),
            'format': self.format_combo.currentText()
        }


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("График термопары")
        self.setGeometry(100, 100, 800, 600)
        # Создаем главный виджет и layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        # Создаем панель управления
        control_panel = QWidget()
        control_layout = QHBoxLayout(control_panel)
        # Кнопки управления
        self.start_button = QPushButton("Старт автообновления")
        self.stop_button = QPushButton("Стоп автообновления")
        self.update_button = QPushButton("Обновить вручную")
        self.export_button = QPushButton("Экспорт данных")
        self.logging_button = QPushButton("Отключить логирование")

        self.start_button.clicked.connect(self.start_auto_update)
        self.stop_button.clicked.connect(self.stop_auto_update)
        self.update_button.clicked.connect(self.manual_update)
        self.export_button.clicked.connect(self.export_data)
        self.logging_button.clicked.connect(self.toggle_logging)

        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.update_button)
        control_layout.addWidget(self.export_button)
        control_layout.addWidget(self.logging_button)

        # Индикатор состояния логирования
        self.logging_status_label = QLabel("🟢 Логирование активно")
        self.logging_status_label.setStyleSheet("color: green; font-weight: bold;")
        control_layout.addWidget(self.logging_status_label)

        # Состояние логирования
        self.logging_enabled = config.LOGGING_ENABLED

        # Устанавливаем начальное состояние кнопки и индикатора
        if not self.logging_enabled:
            self.logging_button.setText("Включить логирование")
            self.logging_status_label.setText("🔴 Логирование отключено")
            self.logging_status_label.setStyleSheet("color: red; font-weight: bold;")

        # Добавляем панель управления в основной layout
        main_layout.addWidget(control_panel)

        # Создаем панель выбора устройств
        device_group = QGroupBox("Выбор устройств для отображения")
        device_layout = QHBoxLayout()

        # Получаем список устройств из БД
        self.device_checkboxes = {}
        devices = DB.get_all_devices()

        if not devices:
            # Если нет устройств, добавляем дефолтное
            devices = [config.OPC_NODE_NAME]

        for device in devices:
            checkbox = QCheckBox(device)
            checkbox.setChecked(True)  # По умолчанию все выбраны
            checkbox.stateChanged.connect(self.on_device_selection_changed)
            self.device_checkboxes[device] = checkbox
            device_layout.addWidget(checkbox)

        device_group.setLayout(device_layout)
        main_layout.addWidget(device_group)

        # Создаем виджет для отображения графика
        self.plot_widget = PlotWidget(self)
        main_layout.addWidget(self.plot_widget)

        # Настройка таймера для автообновления
        self.update_timer = QtCore.QTimer()
        self.update_timer.timeout.connect(lambda: self.plot_widget.update_plot(self.get_selected_devices()))

        # Интервал обновления в миллисекундах
        self.update_interval = 1000

        # Загружаем данные при старте
        self.plot_widget.update_plot(self.get_selected_devices())

    def start_auto_update(self):
        """Запуск автоматического обновления"""
        self.update_timer.start(self.update_interval)
        self.statusBar().showMessage(f"Автообновление запущено (интервал: {self.update_interval / 1000} сек)")

    def stop_auto_update(self):
        """Остановка автоматического обновления"""
        self.update_timer.stop()
        self.statusBar().showMessage("Автообновление остановлено")

    def manual_update(self):
        """Ручное обновление данных"""
        selected_devices = self.get_selected_devices()
        self.plot_widget.update_plot(selected_devices)
        self.statusBar().showMessage("Данные обновлены вручную")

    def get_selected_devices(self):
        """Получить список выбранных устройств"""
        selected = []
        for device, checkbox in self.device_checkboxes.items():
            if checkbox.isChecked():
                selected.append(device)
        return selected

    def on_device_selection_changed(self):
        """Обработчик изменения выбора устройств"""
        if not self.update_timer.isActive():
            # Если автообновление выключено, обновляем вручную
            self.manual_update()

    def export_data(self):
        """Открыть диалог экспорта данных"""
        dialog = ExportDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            params = dialog.get_parameters()
            self._perform_export(params)

    def _perform_export(self, params):
        """Выполнить экспорт данных"""
        try:
            # Получаем выбранные устройства
            selected_devices = self.get_selected_devices()
            if not selected_devices:
                selected_devices = None  # Экспортируем все устройства

            # Загружаем данные за период
            data = DB.load_data_by_time_range(
                start_time=params['start_time'],
                end_time=params['end_time'],
                tag_names=selected_devices
            )

            if not data:
                QtWidgets.QMessageBox.warning(self, "Предупреждение",
                                             "Нет данных за выбранный период")
                return

            # Выбираем путь сохранения
            format_ext = params['format'].lower()
            file_filter = {
                'txt': "Text Files (*.txt)",
                'csv': "CSV Files (*.csv)",
                'xlsx': "Excel Files (*.xlsx)"
            }

            file_path, _ = QFileDialog.getSaveFileName(
                self, "Сохранить файл",
                f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format_ext}",
                file_filter[format_ext]
            )

            if not file_path:
                return  # Пользователь отменил

            # Экспортируем в выбранный формат
            if params['format'] == 'TXT':
                self._export_to_txt(data, file_path)
            elif params['format'] == 'CSV':
                self._export_to_csv(data, file_path)
            elif params['format'] == 'XLSX':
                self._export_to_xlsx(data, file_path)

            QtWidgets.QMessageBox.information(self, "Успешно",
                                             f"Данные экспортированы в {file_path}")
            self.statusBar().showMessage(f"Экспорт завершен: {file_path}")

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Ошибка",
                                          f"Ошибка при экспорте: {e}")

    def _export_to_txt(self, data, file_path):
        """Экспорт в текстовый файл"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("Временная метка\tЗначение\tУстройство\tИсточник\n")
            f.write("=" * 80 + "\n")
            for row in data:
                f.write(f"{row[0]}\t{row[1]}\t{row[2]}\t{row[3]}\n")

    def _export_to_csv(self, data, file_path):
        """Экспорт в CSV файл"""
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(['Временная метка', 'Значение', 'Устройство', 'Источник'])
            writer.writerows(data)

    def _export_to_xlsx(self, data, file_path):
        """Экспорт в Excel файл"""
        try:
            import openpyxl
            from openpyxl import Workbook

            wb = Workbook()
            ws = wb.active
            ws.title = "Данные"

            # Заголовки
            ws.append(['Временная метка', 'Значение', 'Устройство', 'Источник'])

            # Данные
            for row in data:
                ws.append(list(row))

            # Автоширина колонок
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width

            wb.save(file_path)

        except ImportError:
            QtWidgets.QMessageBox.critical(
                self, "Ошибка",
                "Библиотека openpyxl не установлена.\n"
                "Установите её командой: pip install openpyxl"
            )

    def toggle_logging(self):
        """Переключение логирования"""
        self.logging_enabled = not self.logging_enabled
        logger.set_logging_enabled(self.logging_enabled)

        if self.logging_enabled:
            self.logging_button.setText("Отключить логирование")
            self.logging_status_label.setText("🟢 Логирование активно")
            self.logging_status_label.setStyleSheet("color: green; font-weight: bold;")
            self.statusBar().showMessage("Логирование включено")
        else:
            self.logging_button.setText("Включить логирование")
            self.logging_status_label.setText("🔴 Логирование отключено")
            self.logging_status_label.setStyleSheet("color: red; font-weight: bold;")
            self.statusBar().showMessage("Логирование отключено")


class PlotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)

        # Добавляем панель инструментов для масштабирования с русскими подсказками
        self.toolbar = RussianNavigationToolbar(self.canvas, self)

        layout = QVBoxLayout()
        layout.addWidget(self.toolbar)  # Панель инструментов сверху
        layout.addWidget(self.canvas)
        self.setLayout(layout)

        # Цвета для разных устройств
        self.colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray']


    def update_plot(self, selected_devices=None):
        try:
            # Если устройства не выбраны, загружаем все данные
            if not selected_devices:
                data = DB.load_data()
                if not data:
                    print("Нет данных в таблице test")
                    return
                # Очищаем предыдущий график
                self.figure.clear()
                ax = self.figure.add_subplot(111)

                # Разделяем данные на временные метки и значения
                timestamps = [row[0] for row in data]
                values = [row[1] for row in data]
                ax.plot(timestamps, values, self.colors[0], label='Все данные')

                ax.set_title(f'Тренд значений (обновлено: {timestamps[-1] if timestamps else "нет данных"})')
            else:
                # Загружаем данные для каждого выбранного устройства
                device_data = DB.load_data_multiple_devices(selected_devices)

                if not device_data or all(len(data) == 0 for data in device_data.values()):
                    print("Нет данных для выбранных устройств")
                    return

                # Очищаем предыдущий график
                self.figure.clear()
                ax = self.figure.add_subplot(111)

                # Рисуем линию для каждого устройства
                latest_timestamp = None
                for idx, (device_name, data) in enumerate(device_data.items()):
                    if data:
                        timestamps = [row[0] for row in data]
                        values = [row[1] for row in data]
                        color = self.colors[idx % len(self.colors)]
                        ax.plot(timestamps, values, color=color, label=device_name, linewidth=2)

                        # Запоминаем последнюю временную метку
                        if timestamps:
                            latest_timestamp = timestamps[-1]

                ax.set_title(f'Тренд значений (обновлено: {latest_timestamp if latest_timestamp else "нет данных"})')

            # Настраиваем график
            ax.set_xlabel('Время')
            ax.set_ylabel('Значение')
            ax.grid(True, alpha=0.3)
            ax.legend(loc='best')

            # Форматируем оси даты/времени
            self.figure.autofmt_xdate()

            # Обновляем холст
            self.canvas.draw()

        except Exception as e:
            print(f"Ошибка при загрузке данных: {e}")
            import traceback
            traceback.print_exc()
            QtWidgets.QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные: {e}")
