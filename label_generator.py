import sys
import os
from datetime import datetime
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm

class PreviewWidget(QWidget):
    """Виджет предпросмотра меток"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ranges = []
        self.cell_height = 5.0
        self.font_size = 72
        self.show_border = True
        self.columns = 2
        self.margin = 1.5
        self.zoom = 0.3
        self.bg_color = QColor(45, 45, 48)
        self.setMinimumSize(400, 300)
        
    def update_preview(self, ranges, settings):
        """Обновить предпросмотр с новыми настройками"""
        self.ranges = ranges
        self.cell_height = settings.get('cell_height', 5.0)
        self.font_size = settings.get('font_size', 72)
        self.show_border = settings.get('show_border', True)
        self.columns = settings.get('columns', 2)
        self.margin = settings.get('margin', 1.5)
        self.update()
        
    def paintEvent(self, event):
        """Отрисовка предпросмотра"""
        if not self.ranges:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), self.bg_color)
        
        scale = self.zoom
        cell_height_px = self.cell_height * 37.8 * scale
        margin_px = self.margin * 37.8 * scale
        font_size = int(self.font_size * scale)
        
        font = QFont("Arial", font_size, QFont.Bold)
        painter.setFont(font)
        
        available_width = self.width() - 2 * margin_px
        column_width = available_width / self.columns if self.columns > 0 else available_width
        
        x = margin_px
        y = margin_px
        
        for i, range_text in enumerate(self.ranges[:8]):
            col = i % self.columns
            row = i // self.columns
            
            x_pos = x + col * column_width
            y_pos = y + row * cell_height_px
            
            # Рисуем рамку если включено
            if self.show_border:
                painter.setPen(QPen(QColor(200, 200, 200), 2))
                painter.setBrush(Qt.NoBrush)
                painter.drawRect(int(x_pos), int(y_pos), int(column_width), int(cell_height_px))
            
            # Текст с точным центрированием
            painter.setPen(QColor(255, 255, 255))
            
            # Используем QFontMetrics для точного измерения текста
            fm = QFontMetrics(font)
            text_width = fm.horizontalAdvance(range_text)
            text_height = fm.height()
            
            # Центрирование по горизонтали и вертикали
            text_x = x_pos + (column_width - text_width) / 2
            text_y = y_pos + (cell_height_px + text_height) / 2 - fm.descent()
            
            painter.drawText(int(text_x), int(text_y), range_text)

class LabelGeneratorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Генератор меток склада OZON | WB v0.0.1")
        self.setGeometry(100, 100, 1000, 650)
        
        # Устанавливаем иконку приложения
        self.set_app_icon()
        
        # Настройки по умолчанию
        self.settings = {
            'max_number': 500,
            'cell_height': 5.0,
            'font_size': 60,  # Уменьшил для 3-значных чисел
            'show_border': True,
            'columns': 2,
            'margin': 1.2,   # Уменьшил для лучшего размещения
        }
        
        self.init_ui()
        self.apply_dark_theme()
        self.generate_ranges()
        
    def set_app_icon(self):
        """Установка иконки приложения"""
        try:
            # Пробуем загрузить иконку из разных мест
            icon_paths = [
                'app_icon.ico',
                os.path.join(os.path.dirname(__file__), 'app_icon.ico'),
                os.path.join(sys._MEIPASS, 'app_icon.ico') if hasattr(sys, '_MEIPASS') else None,
            ]
            
            for path in icon_paths:
                if path and os.path.exists(path):
                    self.setWindowIcon(QIcon(path))
                    print(f"✓ Иконка загружена из: {path}")
                    return
            
            print("⚠ Иконка не найдена, используется стандартная")
            
        except Exception as e:
            print(f"Ошибка загрузки иконки: {e}")
    
    def init_ui(self):
        """Инициализация интерфейса"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Левая панель - настройки
        settings_widget = QWidget()
        settings_widget.setMaximumWidth(400)
        settings_layout = QVBoxLayout(settings_widget)
        settings_layout.setSpacing(10)
        
        # Заголовок
        title_label = QLabel("Генератор меток склада OZON | WB")
        title_label.setStyleSheet("font-size: 14pt; font-weight: bold; color: #FF9900; margin-bottom: 15px;")
        title_label.setAlignment(Qt.AlignCenter)
        settings_layout.addWidget(title_label)
        
        # Группа основных настроек
        params_group = QGroupBox("Основные параметры")
        params_layout = QGridLayout(params_group)
        params_layout.setVerticalSpacing(10)
        params_layout.setHorizontalSpacing(10)
        
        # Максимальный номер
        row = 0
        params_layout.addWidget(QLabel("До номера:"), row, 0, 1, 1)
        self.max_number_spin = QSpinBox()
        self.max_number_spin.setRange(1, 2000)
        self.max_number_spin.setValue(500)
        self.max_number_spin.valueChanged.connect(self.on_settings_changed)
        params_layout.addWidget(self.max_number_spin, row, 1, 1, 2)
        
        # Высота ячейки
        row += 1
        params_layout.addWidget(QLabel("Высота (см):"), row, 0)
        self.cell_height_spin = QDoubleSpinBox()
        self.cell_height_spin.setRange(1.0, 20.0)
        self.cell_height_spin.setValue(5.0)
        self.cell_height_spin.setSingleStep(0.5)
        self.cell_height_spin.valueChanged.connect(self.on_settings_changed)
        params_layout.addWidget(self.cell_height_spin, row, 1)
        
        params_layout.addWidget(QLabel("Шрифт:"), row, 2)
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(20, 150)
        self.font_size_spin.setValue(60)  # Изменил на 60
        self.font_size_spin.valueChanged.connect(self.on_settings_changed)
        params_layout.addWidget(self.font_size_spin, row, 3)
        
        # Колонки
        row += 1
        params_layout.addWidget(QLabel("Колонки:"), row, 0)
        self.columns_spin = QSpinBox()
        self.columns_spin.setRange(1, 4)
        self.columns_spin.setValue(2)
        self.columns_spin.valueChanged.connect(self.on_settings_changed)
        params_layout.addWidget(self.columns_spin, row, 1)
        
        params_layout.addWidget(QLabel("Отступ (см):"), row, 2)
        self.margin_spin = QDoubleSpinBox()
        self.margin_spin.setRange(0.5, 3.0)
        self.margin_spin.setValue(1.2)  # Изменил на 1.2
        self.margin_spin.setSingleStep(0.1)
        self.margin_spin.valueChanged.connect(self.on_settings_changed)
        params_layout.addWidget(self.margin_spin, row, 3)
        
        settings_layout.addWidget(params_group)
        
        # Группа дополнительных настроек
        options_group = QGroupBox("Дополнительно")
        options_layout = QVBoxLayout(options_group)
        
        self.border_check = QCheckBox("Показывать рамку")
        self.border_check.setChecked(True)
        self.border_check.stateChanged.connect(self.on_settings_changed)
        options_layout.addWidget(self.border_check)
        
        # Информация о диапазонах
        self.ranges_info = QLabel("Диапазоны будут созданы:\n1-9, 10-19, 20-29...")
        self.ranges_info.setStyleSheet("color: #AAAAAA; font-size: 10pt; padding: 5px; background-color: #2a2a2a; border-radius: 5px;")
        self.ranges_info.setWordWrap(True)
        self.ranges_info.setMinimumHeight(60)
        options_layout.addWidget(self.ranges_info)
        
        # Подсказка для 3-значных чисел
        hint_label = QLabel("💡 Для 3-значных чисел\nрекомендуется шрифт 55-65")
        hint_label.setStyleSheet("color: #FF9900; font-size: 9pt; padding: 5px; background-color: #3a2a2a; border-radius: 5px;")
        hint_label.setWordWrap(True)
        options_layout.addWidget(hint_label)
        
        settings_layout.addWidget(options_group)
        
        # Кнопка создания PDF
        self.generate_btn = QPushButton("📄 СОЗДАТЬ PDF ФАЙЛ")
        self.generate_btn.clicked.connect(self.generate_pdf)
        self.generate_btn.setMinimumHeight(45)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9900;
                color: #000000;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12pt;
            }
            QPushButton:hover {
                background-color: #FFAA33;
            }
            QPushButton:pressed {
                background-color: #DD8800;
            }
        """)
        settings_layout.addWidget(self.generate_btn)
        
        # Статус
        self.status_label = QLabel("Готов к работе")
        self.status_label.setStyleSheet("color: #4CAF50; padding: 5px; font-weight: bold;")
        self.status_label.setAlignment(Qt.AlignCenter)
        settings_layout.addWidget(self.status_label)
        
        # Подпись с кликабельной ссылкой
        footer_layout = QHBoxLayout()
        footer_layout.addStretch()
        
        link_label = QLabel('<a href="https://t.me/Seiguu" style="color: #FF9900; text-decoration: none;">@Seiguu</a>')
        link_label.setOpenExternalLinks(True)
        link_label.setStyleSheet("font-size: 10pt;")
        footer_layout.addWidget(link_label)
        
        date_label = QLabel("03.11.2025")
        date_label.setStyleSheet("color: #666666; font-size: 9pt;")
        footer_layout.addWidget(date_label)
        
        footer_layout.addStretch()
        settings_layout.addLayout(footer_layout)
        
        settings_layout.addStretch()
        
        # Правая панель - предпросмотр
        preview_widget = QWidget()
        preview_layout = QVBoxLayout(preview_widget)
        preview_layout.setContentsMargins(0, 0, 0, 0)
        
        preview_header = QLabel("Предпросмотр меток (первые 8):")
        preview_header.setStyleSheet("color: #FFFFFF; font-size: 12pt; font-weight: bold; margin-bottom: 10px;")
        preview_layout.addWidget(preview_header)
        
        self.preview_widget = PreviewWidget()
        preview_layout.addWidget(self.preview_widget)
        
        # Информация о страницах
        self.pages_info = QLabel("Примерное количество страниц: ~5")
        self.pages_info.setStyleSheet("color: #AAAAAA; padding: 5px;")
        self.pages_info.setAlignment(Qt.AlignCenter)
        preview_layout.addWidget(self.pages_info)
        
        # Добавляем панели в основной layout
        main_layout.addWidget(settings_widget, 1)
        main_layout.addWidget(preview_widget, 2)
        
    def apply_dark_theme(self):
        """Применение темной темы"""
        dark_palette = QPalette()
        
        dark_palette.setColor(QPalette.Window, QColor(30, 30, 30))
        dark_palette.setColor(QPalette.WindowText, QColor(220, 220, 220))
        dark_palette.setColor(QPalette.Base, QColor(45, 45, 48))
        dark_palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ToolTipBase, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ToolTipText, Qt.white)
        dark_palette.setColor(QPalette.Text, QColor(220, 220, 220))
        dark_palette.setColor(QPalette.Button, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ButtonText, QColor(220, 220, 220))
        dark_palette.setColor(QPalette.BrightText, Qt.red)
        dark_palette.setColor(QPalette.Link, QColor(42, 130, 218))
        dark_palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
        dark_palette.setColor(QPalette.HighlightedText, Qt.black)
        
        self.setPalette(dark_palette)
        
        # Стилизация
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QLabel {
                color: #d0d0d0;
            }
            QSpinBox, QDoubleSpinBox {
                background-color: #2d2d30;
                color: #ffffff;
                border: 1px solid #3e3e42;
                border-radius: 4px;
                padding: 5px;
                min-height: 28px;
                min-width: 70px;
            }
            QSpinBox:hover, QDoubleSpinBox:hover {
                border: 1px solid #007acc;
            }
            QGroupBox {
                color: #d0d0d0;
                border: 2px solid #3e3e42;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
                font-weight: bold;
                font-size: 11pt;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
            }
            QCheckBox {
                color: #d0d0d0;
                spacing: 10px;
                padding: 5px;
                font-size: 10pt;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #3e3e42;
                border-radius: 4px;
                background-color: #2d2d30;
            }
            QCheckBox::indicator:checked {
                background-color: #FF9900;
                border-color: #FF9900;
            }
            QCheckBox::indicator:hover {
                border-color: #FF9900;
            }
        """)
        
    def generate_ranges(self):
        """Генерация диапазонов чисел с исправлением последнего диапазона"""
        max_number = self.settings['max_number']
        ranges = []
        
        # Если число меньше 10, показываем только 1-X
        if max_number < 10:
            ranges.append(f"1-{max_number}")
        else:
            # Первая группа: 1-9
            ranges.append("1-9")
            
            # Группы по 10 чисел
            start = 10
            while start <= max_number:
                end = min(start + 9, max_number)
                
                # Если start равен end, показываем только одно число
                if start == end:
                    ranges.append(str(start))
                else:
                    ranges.append(f"{start}-{end}")
                
                start += 10
        
        self.ranges = ranges
        
        # Обновляем информацию о диапазонах
        if len(ranges) <= 5:
            ranges_text = ", ".join(ranges)
        else:
            ranges_text = ", ".join(ranges[:3]) + ", ..., " + ranges[-1]
        
        self.ranges_info.setText(f"Будут созданы диапазоны:\n{ranges_text}")
        
    def on_settings_changed(self):
        """Обработка изменения настроек"""
        self.settings.update({
            'max_number': self.max_number_spin.value(),
            'cell_height': self.cell_height_spin.value(),
            'font_size': self.font_size_spin.value(),
            'columns': self.columns_spin.value(),
            'margin': self.margin_spin.value(),
            'show_border': self.border_check.isChecked(),
        })
        
        self.generate_ranges()
        self.preview_widget.update_preview(self.ranges, self.settings)
        
        # Расчет количества страниц
        total_labels = len(self.ranges)
        labels_per_page = self.settings['columns'] * int((29.7 - 2 * self.settings['margin']) / self.settings['cell_height'])
        pages = max(1, (total_labels + labels_per_page - 1) // labels_per_page)
        
        self.status_label.setText(f"Диапазонов: {total_labels}")
        self.pages_info.setText(f"Примерное количество страниц: ~{pages}")
        
    def generate_pdf(self):
        """Создание PDF файла с автоматической подгонкой шрифта"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить PDF", f"метки_склад_{self.settings['max_number']}.pdf", "PDF Files (*.pdf)"
        )
        
        if not file_path:
            return
            
        try:
            c = canvas.Canvas(file_path, pagesize=A4)
            c.setTitle(f"Метки склада OZON/WB (до {self.settings['max_number']})")
            
            page_width, page_height = A4
            margin = self.settings['margin'] * cm
            columns = self.settings['columns']
            label_height = self.settings['cell_height'] * cm
            base_font_size = self.settings['font_size']
            show_border = self.settings['show_border']
            
            label_width = (page_width - 2 * margin) / columns
            rows_per_page = int((page_height - 2 * margin) / label_height)
            
            for i, range_text in enumerate(self.ranges):
                page_index = i % (columns * rows_per_page)
                col = page_index % columns
                row = rows_per_page - 1 - (page_index // columns)
                
                if i % (columns * rows_per_page) == 0 and i > 0:
                    c.showPage()
                
                x = margin + col * label_width
                y = margin + row * label_height
                
                # Рисуем рамку для всех ячеек, если включено
                if show_border:
                    c.rect(x, y, label_width, label_height, fill=0)
                
                # Автоматическая подгонка шрифта
                font_size = base_font_size
                c.setFont("Helvetica-Bold", font_size)
                text_width = c.stringWidth(range_text, "Helvetica-Bold", font_size)
                
                # Если текст не помещается, уменьшаем шрифт
                max_text_width = label_width * 0.9  # 10% отступы
                if text_width > max_text_width:
                    font_size = int(font_size * (max_text_width / text_width))
                    font_size = max(8, font_size)  # Минимальный размер 8
                    c.setFont("Helvetica-Bold", font_size)
                    text_width = c.stringWidth(range_text, "Helvetica-Bold", font_size)
                
                # Точное центрирование текста
                text_x = x + (label_width - text_width) / 2
                text_y = y + (label_height - font_size) / 2 + font_size * 0.35
                
                c.drawString(text_x, text_y, range_text)
            
            # Футер с информацией
            c.setFont("Helvetica", 8)
            footer_text = f"Сгенерировано в Генераторе меток OZON/WB | https://t.me/Seiguu | {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            c.drawString(50, 20, footer_text)
            
            c.save()
            
            QMessageBox.information(
                self, 
                "✓ PDF создан", 
                f"Файл успешно сохранен:\n{file_path}\n\n"
                f"Всего диапазонов: {len(self.ranges)}\n"
                f"Размер шрифта автоматически адаптирован\n"
                f"Рекомендации по печати:\n"
                f"• Откройте файл в Adobe Reader или браузере\n"
                f"• В настройках печати выберите 'Реальный размер'\n"
                f"• Отключите опцию 'По размеру страницы'\n\n"
                f"Подходит для складов OZON и WB"
            )
            
            self.status_label.setText("✓ PDF успешно создан")
            self.status_label.setStyleSheet("color: #4CAF50; padding: 5px; font-weight: bold;")
            
        except Exception as e:
            QMessageBox.critical(self, "✗ Ошибка", f"Не удалось создать PDF файл:\n{str(e)}")
            self.status_label.setText("✗ Ошибка создания PDF")
            self.status_label.setStyleSheet("color: #F44336; padding: 5px; font-weight: bold;")

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Устанавливаем иконку для приложения
    try:
        # Ищем иконку в разных местах
        icon_paths = [
            'app_icon.ico',
            os.path.join(os.path.dirname(__file__), 'app_icon.ico'),
        ]
        
        # Для PyInstaller
        if hasattr(sys, '_MEIPASS'):
            icon_paths.insert(0, os.path.join(sys._MEIPASS, 'app_icon.ico'))
        
        for path in icon_paths:
            if os.path.exists(path):
                app.setWindowIcon(QIcon(path))
                print(f"✓ Иконка приложения загружена из: {path}")
                break
        
    except Exception as e:
        print(f"Ошибка загрузки иконки приложения: {e}")
    
    window = LabelGeneratorApp()
    window.show()
    window.on_settings_changed()  # Первоначальное обновление
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()