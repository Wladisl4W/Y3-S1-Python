import sqlite3

def execute_statistical_queries():
    conn = sqlite3.connect('medical.db')
    cursor = conn.cursor()

    print("=== Статистические запросы ===\n")

    # Запрос 1: Количество пациентов по полу
    print("1. Количество пациентов по полу:")
    cursor.execute('''
    SELECT gender, COUNT(*) as patient_count
    FROM patients
    GROUP BY gender;
    ''')
    results = cursor.fetchall()
    for row in results:
        print(f"   Пол: {row[0] if row[0] else 'Не указан'}, Количество: {row[1]}")
    print()

    # Запрос 2: Количество приемов по врачам и их специальности
    print("2. Количество приемов по врачам и их специальности:")
    cursor.execute('''
    SELECT d.name, d.specialty, COUNT(a.id) as appointment_count
    FROM doctors d
    LEFT JOIN appointments a ON d.id = a.doctor_id
    GROUP BY d.id, d.name, d.specialty;
    ''')
    results = cursor.fetchall()
    for row in results:
        print(f"   Врач: {row[0]}, Специальность: {row[1]}, Количество приемов: {row[2]}")
    print()

    # Запрос 3: Количество приемов по статусу
    print("3. Количество приемов по статусу:")
    cursor.execute('''
    SELECT status, COUNT(*) as status_count
    FROM appointments
    GROUP BY status;
    ''')
    results = cursor.fetchall()
    for row in results:
        print(f"   Статус: {row[0]}, Количество: {row[1]}")
    print()

    conn.close()

if __name__ == "__main__":
    execute_statistical_queries()