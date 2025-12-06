# Лабораторная работа №6: SQLite3, FastAPI, XML, JSON
## Вариант 7: Медицина

### Структура проекта:
- create_db.py - создание базы данных и таблиц
- populate_db.py - заполнение базы данных тестовыми данными
- stat_queries.py - статистические SQL-запросы
- main.py - FastAPI приложение
- templates/form.html - HTML шаблон формы
- requirements.txt - зависимости

### Установка зависимостей:
# Создание и активация виртуального окружения (рекомендуется)
python3 -m venv venv
source venv/bin/activate  # для Linux/Mac
# или
# venv\Scripts\activate  # для Windows
pip install -r requirements.txt

# Альтернативно (может повлиять на системную установку Python):
# pip install -r requirements.txt --break-system-packages

# Для деактивации виртуального окружения:
# deactivate

### Запуск:
1. Создание базы данных:
   python create_db.py

2. Заполнение базы данных:
   python populate_db.py

3. Выполнение статистических запросов:
   python stat_queries.py

4. Запуск FastAPI приложения:
   uvicorn main:app --reload

5. Открытие веб-интерфейса:
   http://127.0.0.1:8000/
   http://127.0.0.1:8000/add_form - форма добавления

### API эндпоинты:
GET /patients - получить всех пациентов
GET /patients/{id} - получить пациента по ID
POST /patients - добавить пациента
GET /doctors - получить всех врачей
GET /doctors/{id} - получить врача по ID
POST /doctors - добавить врача
GET /appointments - получить все приемы
GET /appointments/{id} - получить прием по ID
POST /appointments - добавить прием
GET /export_patients_xml - экспорт пациентов в XML
POST /import_patients_xml - импорт пациентов из XML