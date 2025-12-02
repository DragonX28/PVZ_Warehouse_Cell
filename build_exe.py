import PyInstaller.__main__
import os
import shutil
import sys

def build_exe():
    """Сборка EXE файла"""
    print("="*60)
    print("Сборка Генератора меток OZON/WB v0.0.1")
    print("="*60)
    
    # Проверяем наличие иконки
    if not os.path.exists("app_icon.ico"):
        print("\n❌ ОШИБКА: Файл иконки 'app_icon.ico' не найден!")
        print("Поместите файл app_icon.ico в папку со скриптом.")
        input("Нажмите Enter для выхода...")
        return
    
    print(f"\n✓ Иконка найдена: {os.path.abspath('app_icon.ico')}")
    
    # Проверяем наличие основного файла
    if not os.path.exists("label_generator.py"):
        print("\n❌ ОШИБКА: Основной файл 'label_generator.py' не найден!")
        input("Нажмите Enter для выхода...")
        return
    
    # Создаем папку для сборки если её нет
    if not os.path.exists("build"):
        os.makedirs("build")
    
    if not os.path.exists("dist"):
        os.makedirs("dist")
    
    print("\n🚀 Начинаем сборку...")
    print("-" * 40)
    
    # Команда для PyInstaller
    pyinstaller_cmd = [
        'label_generator.py',
        '--onefile',              # Один EXE файл
        '--windowed',             # Без консоли
        '--icon=app_icon.ico',    # Иконка приложения
        '--name=LabelGenerator_OZON_WB',  # Имя файла
        '--add-data=app_icon.ico;.',  # Добавляем иконку в сборку
        '--clean',                # Очистка предыдущих сборок
        '--noconfirm',            # Без подтверждения
        '--distpath=dist',        # Папка для результата
        '--workpath=build',       # Рабочая папка
        '--specpath=build',       # Папка для spec файла
    ]
    
    try:
        # Запускаем PyInstaller
        PyInstaller.__main__.run(pyinstaller_cmd)
        
        print("\n" + "="*60)
        print("✅ СБОРКА ЗАВЕРШЕНА УСПЕШНО!")
        print("="*60)
        
        # Проверяем результат
        exe_path = os.path.join("dist", "LabelGenerator_OZON_WB.exe")
        if os.path.exists(exe_path):
            exe_size = os.path.getsize(exe_path) / (1024 * 1024)  # В МБ
            print(f"\n📁 Файл создан: {exe_path}")
            print(f"📏 Размер: {exe_size:.1f} МБ")
            
            # Создаем папку релиза
            release_dir = "Генератор меток OZON_WB"
            if not os.path.exists(release_dir):
                os.makedirs(release_dir)
            
            # Копируем EXE файл
            shutil.copy2(exe_path, os.path.join(release_dir, "Генератор меток OZON_WB.exe"))
            
            # Создаем README
            readme_content = """ГЕНЕРАТОР МЕТОК ДЛЯ СКЛАДА OZON/WB v0.0.1

ИНСТРУКЦИЯ:
1. Запустите файл "Генератор меток OZON_WB.exe"
2. Настройте параметры в левой части окна
3. Посмотрите предпросмотр справа
4. Нажмите "СОЗДАТЬ PDF ФАЙЛ"
5. Выберите место сохранения
6. Распечатайте PDF на принтере

РЕКОМЕНДАЦИИ:
- Для 3-значных чисел используйте шрифт 55-65
- Отключите масштабирование при печати
- Используйте Adobe Reader для просмотра PDF

АВТОР: https://t.me/Seiguu
ДАТА: 03.11.2025

Приложение не требует установки - просто запустите EXE файл!
"""
            
            with open(os.path.join(release_dir, "README.txt"), "w", encoding="utf-8") as f:
                f.write(readme_content)
            
            print(f"\n📂 Папка с релизом: {release_dir}/")
            print("📄 В папке содержатся:")
            print("   • Генератор меток OZON_WB.exe")
            print("   • README.txt (инструкция)")
            
        else:
            print("\n⚠ Внимание: EXE файл не был создан!")
            
    except Exception as e:
        print(f"\n❌ ОШИБКА ПРИ СБОРКЕ: {e}")
    
    print("\n" + "="*60)
    input("Нажмите Enter для завершения...")

if __name__ == "__main__":
    build_exe()