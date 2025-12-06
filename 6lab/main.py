from fastapi import FastAPI, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import sqlite3
from typing import List, Optional
import os
from xml.dom import minidom
from xml.dom.minidom import Document

app = FastAPI(title="Медицинская система", description="API для управления пациентами, врачами и приемами")

# Создаем директорию для шаблонов, если её нет
os.makedirs("templates", exist_ok=True)

# Подключение к базе данных
def get_db_connection():
    conn = sqlite3.connect('medical.db')
    conn.row_factory = sqlite3.Row  # Для доступа к колонкам по имени
    return conn

# Инициализация шаблонов
templates = Jinja2Templates(directory="templates")

# Маршрут для главной страницы
@app.get("/", response_class=HTMLResponse)
async def read_root():
    return "<h1>Медицинская система</h1><p>API работает корректно</p>"

# Маршрут для отображения формы
@app.get("/add_form", response_class=HTMLResponse)
async def get_form(request: Request):
    return templates.TemplateResponse("form.html", {"request": request})

# Функция для экспорта пациентов в XML
@app.get("/export_patients_xml")
async def export_patients_xml():
    conn = get_db_connection()
    patients = conn.execute('SELECT * FROM patients').fetchall()
    conn.close()
    
    # Создаем XML документ
    doc = Document()
    root = doc.createElement("patients")
    doc.appendChild(root)
    
    for patient in patients:
        patient_elem = doc.createElement("patient")
        
        id_elem = doc.createElement("id")
        id_text = doc.createTextNode(str(patient["id"]))
        id_elem.appendChild(id_text)
        patient_elem.appendChild(id_elem)
        
        name_elem = doc.createElement("name")
        name_text = doc.createTextNode(patient["name"])
        name_elem.appendChild(name_text)
        patient_elem.appendChild(name_elem)
        
        birth_date_elem = doc.createElement("birth_date")
        birth_date_text = doc.createTextNode(patient["birth_date"] or "")
        birth_date_elem.appendChild(birth_date_text)
        patient_elem.appendChild(birth_date_elem)
        
        gender_elem = doc.createElement("gender")
        gender_text = doc.createTextNode(patient["gender"] or "")
        gender_elem.appendChild(gender_text)
        patient_elem.appendChild(gender_elem)
        
        phone_elem = doc.createElement("phone")
        phone_text = doc.createTextNode(patient["phone"] or "")
        phone_elem.appendChild(phone_text)
        patient_elem.appendChild(phone_elem)
        
        root.appendChild(patient_elem)
    
    xml_str = doc.toprettyxml(indent="  ")
    
    # Сохраняем в файл
    with open("patients_export.xml", "w", encoding="utf-8") as f:
        f.write(xml_str)
    
    return {"message": "Данные пациентов экспортированы в XML", "file": "patients_export.xml"}

# Функция для импорта пациентов из XML
@app.post("/import_patients_xml")
async def import_patients_xml():
    try:
        if not os.path.exists("patients_export.xml"):
            raise HTTPException(status_code=404, detail="Файл экспорта не найден")

        # Читаем XML файл
        doc = minidom.parse("patients_export.xml")
        patient_elements = doc.getElementsByTagName("patient")

        conn = get_db_connection()
        cursor = conn.cursor()

        imported_count = 0

        for patient_elem in patient_elements:
            id_elem = patient_elem.getElementsByTagName("id")[0]
            name_elem = patient_elem.getElementsByTagName("name")[0]
            birth_date_elem = patient_elem.getElementsByTagName("birth_date")[0]
            gender_elem = patient_elem.getElementsByTagName("gender")[0]
            phone_elem = patient_elem.getElementsByTagName("phone")[0]

            patient_id = int(id_elem.firstChild.nodeValue)
            name = name_elem.firstChild.nodeValue
            birth_date = birth_date_elem.firstChild.nodeValue if birth_date_elem.firstChild else None
            gender = gender_elem.firstChild.nodeValue if gender_elem.firstChild else None
            phone = phone_elem.firstChild.nodeValue if phone_elem.firstChild else None

            # Проверяем, существует ли пациент с таким ID
            existing_patient = conn.execute('SELECT id FROM patients WHERE id = ?', (patient_id,)).fetchone()
            if existing_patient:
                # Обновляем существующего пациента
                cursor.execute('''
                    UPDATE patients
                    SET name=?, birth_date=?, gender=?, phone=?
                    WHERE id=?
                ''', (name, birth_date, gender, phone, patient_id))
            else:
                # Добавляем нового пациента
                cursor.execute('''
                    INSERT INTO patients (id, name, birth_date, gender, phone)
                    VALUES (?, ?, ?, ?, ?)
                ''', (patient_id, name, birth_date, gender, phone))

            imported_count += 1

        conn.commit()
        conn.close()

        return {"message": f"Импортировано {imported_count} пациентов из XML"}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Файл экспорта не найден")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при импорте: {str(e)}")

# Endpoints для получения пациентов
@app.get("/patients")
async def get_patients():
    conn = get_db_connection()
    patients = conn.execute('SELECT * FROM patients').fetchall()
    conn.close()
    return [dict(patient) for patient in patients]

@app.get("/patients/{patient_id}")
async def get_patient(patient_id: int):
    conn = get_db_connection()
    patient = conn.execute('SELECT * FROM patients WHERE id = ?', (patient_id,)).fetchone()
    conn.close()
    
    if patient is None:
        raise HTTPException(status_code=404, detail="Пациент не найден")
    
    return dict(patient)

# Endpoints для добавления пациентов
@app.post("/patients")
async def create_patient(request: Request):
    try:
        form_data = await request.form()
        name = form_data.get("name", "").strip()
        birth_date = form_data.get("birth_date", "")
        gender = form_data.get("gender", "")
        phone = form_data.get("phone", "")

        if not name:
            raise HTTPException(status_code=400, detail="Имя обязательно")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO patients (name, birth_date, gender, phone)
            VALUES (?, ?, ?, ?)
        ''', (name, birth_date if birth_date else None, gender if gender else None, phone if phone else None))
        patient_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return {"id": patient_id, "name": name, "birth_date": birth_date, "gender": gender, "phone": phone}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")

# Endpoints для получения врачей
@app.get("/doctors")
async def get_doctors():
    conn = get_db_connection()
    doctors = conn.execute('SELECT * FROM doctors').fetchall()
    conn.close()
    return [dict(doctor) for doctor in doctors]

@app.get("/doctors/{doctor_id}")
async def get_doctor(doctor_id: int):
    conn = get_db_connection()
    doctor = conn.execute('SELECT * FROM doctors WHERE id = ?', (doctor_id,)).fetchone()
    conn.close()
    
    if doctor is None:
        raise HTTPException(status_code=404, detail="Врач не найден")
    
    return dict(doctor)

# Endpoints для добавления врачей
@app.post("/doctors")
async def create_doctor(request: Request):
    try:
        form_data = await request.form()
        name = form_data.get("name", "").strip()
        specialty = form_data.get("specialty", "").strip()
        phone = form_data.get("phone", "")
        email = form_data.get("email", "")

        if not name or not specialty:
            raise HTTPException(status_code=400, detail="Имя и специальность обязательны")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO doctors (name, specialty, phone, email)
            VALUES (?, ?, ?, ?)
        ''', (name, specialty, phone if phone else None, email if email else None))
        doctor_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return {"id": doctor_id, "name": name, "specialty": specialty, "phone": phone, "email": email}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")

# Endpoints для получения приемов
@app.get("/appointments")
async def get_appointments():
    conn = get_db_connection()
    appointments = conn.execute('SELECT * FROM appointments').fetchall()
    conn.close()
    return [dict(appointment) for appointment in appointments]

@app.get("/appointments/{appointment_id}")
async def get_appointment(appointment_id: int):
    conn = get_db_connection()
    appointment = conn.execute('SELECT * FROM appointments WHERE id = ?', (appointment_id,)).fetchone()
    conn.close()
    
    if appointment is None:
        raise HTTPException(status_code=404, detail="Прием не найден")
    
    return dict(appointment)

# Endpoints для добавления приемов
@app.post("/appointments")
async def create_appointment(request: Request):
    try:
        form_data = await request.form()
        patient_id = form_data.get("patient_id", "").strip()
        doctor_id = form_data.get("doctor_id", "").strip()
        appointment_date = form_data.get("appointment_date", "")
        reason = form_data.get("reason", "")
        status = form_data.get("status", "запланирован")

        if not patient_id or not doctor_id or not appointment_date:
            raise HTTPException(status_code=400, detail="Пациент, врач и дата приема обязательны")

        try:
            patient_id = int(patient_id)
            doctor_id = int(doctor_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="ID пациента и врача должны быть числами")

        conn = get_db_connection()
        cursor = conn.cursor()

        # Проверяем существование пациента и врача
        patient = conn.execute('SELECT id FROM patients WHERE id = ?', (patient_id,)).fetchone()
        doctor = conn.execute('SELECT id FROM doctors WHERE id = ?', (doctor_id,)).fetchone()

        if not patient:
            raise HTTPException(status_code=404, detail="Пациент не найден")
        if not doctor:
            raise HTTPException(status_code=404, detail="Врач не найден")

        cursor.execute('''
            INSERT INTO appointments (patient_id, doctor_id, appointment_date, reason, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (patient_id, doctor_id, appointment_date, reason if reason else None, status))
        appointment_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return {
            "id": appointment_id,
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_date": appointment_date,
            "reason": reason,
            "status": status
        }
    except HTTPException:
        # Перебрасываем HTTP исключения как есть
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)