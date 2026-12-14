import json
import os
from pathlib import Path

DAYS = {1: "Понедельник", 2: "Вторник", 3: "Среда",
        4: "Четверг", 5: "Пятница", 6: "Суббота"}
LESSONS = list(range(1, 8))

def _resolve_data_path() -> Path:
    app_dir = Path(__file__).resolve().parent
    candidate = app_dir / "data.json"
    try:
        test = app_dir / ".write_test"
        test.touch()
        test.unlink()
        return candidate
    except OSError:
        home_dir = Path.home() / ".school_schedule"
        home_dir.mkdir(parents=True, exist_ok=True)
        return home_dir / "data.json"


DATA_PATH = _resolve_data_path()

DATA = {
    "teachers": [],   
    "subjects": [], 
    "classes":  [],
    "rooms":    [],
    "schedule": [], 
                      
}


REF_FIELDS = {
    "teachers": "full_name",
    "subjects": "name",
    "classes":  "name",
    "rooms":    "number",
}


def _next_id(items):
    return max((x["id"] for x in items), default=0) + 1


def load():
    global DATA
    if DATA_PATH.exists():
        try:
            with open(DATA_PATH, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            for key in DATA:
                DATA[key] = loaded.get(key, [])
        except (json.JSONDecodeError, OSError):
            pass
    else:
        _seed_demo_data()
        save()


def save():
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(DATA, f, ensure_ascii=False, indent=2)


def _seed_demo_data():
    """Демо-данные при первом запуске."""
    DATA["teachers"] = [
        {"id": i + 1, "full_name": name} for i, name in enumerate([
            "Иванова А.П.", "Петров С.Н.", "Сидорова Е.В.",
            "Кузнецов Д.М.", "Смирнова О.А.",
        ])
    ]
    DATA["subjects"] = [
        {"id": i + 1, "name": name} for i, name in enumerate([
            "Математика", "Русский язык", "История",
            "Физика", "Информатика", "Английский язык",
        ])
    ]
    DATA["classes"] = [
        {"id": i + 1, "name": name} for i, name in enumerate([
            "5А", "5Б", "9А", "11А",
        ])
    ]
    DATA["rooms"] = [
        {"id": i + 1, "number": name} for i, name in enumerate([
            "101", "102", "203", "205", "301", "Спортзал",
        ])
    ]


def fetch_all(table):
    return list(DATA[table])


def add_ref(table, value):
    field = REF_FIELDS[table]
    for item in DATA[table]:
        if item[field].strip().lower() == value.strip().lower():
            raise ValueError(f"«{value}» уже есть в списке")
    DATA[table].append({"id": _next_id(DATA[table]), field: value})
    save()


def delete_ref(table, row_id):
    DATA[table] = [x for x in DATA[table] if x["id"] != row_id]
    if table == "teachers":
        DATA["schedule"] = [s for s in DATA["schedule"] if s["teacher_id"] != row_id]
    elif table == "subjects":
        DATA["schedule"] = [s for s in DATA["schedule"] if s["subject_id"] != row_id]
    elif table == "classes":
        DATA["schedule"] = [s for s in DATA["schedule"] if s["class_id"] != row_id]
    elif table == "rooms":
        DATA["schedule"] = [s for s in DATA["schedule"] if s["room_id"] != row_id]
    save()


def by_id(table, row_id):
    for item in DATA[table]:
        if item["id"] == row_id:
            return item
    return None



def get_schedule_for_class(class_id):
    """dict[(day, lesson)] = {'id':.., 'teacher':.., 'subject':.., 'room':.., ...}"""
    result = {}
    for s in DATA["schedule"]:
        if s["class_id"] != class_id:
            continue
        teacher = by_id("teachers", s["teacher_id"])
        subject = by_id("subjects", s["subject_id"])
        room = by_id("rooms", s["room_id"])
        if not (teacher and subject and room):
            continue
        result[(s["day_of_week"], s["lesson_number"])] = {
            "id": s["id"],
            "teacher": teacher["full_name"],
            "subject": subject["name"],
            "room": room["number"],
            "teacher_id": s["teacher_id"],
            "subject_id": s["subject_id"],
            "room_id": s["room_id"],
        }
    return result


def check_conflicts(class_id, teacher_id, room_id, day, lesson, exclude_id=None):
    conflicts = []
    for s in DATA["schedule"]:
        if exclude_id and s["id"] == exclude_id:
            continue
        if s["day_of_week"] != day or s["lesson_number"] != lesson:
            continue
        if s["teacher_id"] == teacher_id:
            cls = by_id("classes", s["class_id"])
            conflicts.append(f"Учитель уже ведёт урок в это время (класс {cls['name'] if cls else '?'})")
        if s["room_id"] == room_id:
            cls = by_id("classes", s["class_id"])
            conflicts.append(f"Кабинет уже занят в это время (класс {cls['name'] if cls else '?'})")
        if s["class_id"] == class_id:
            conflicts.append("У класса уже есть урок в это время")
    return conflicts


def save_lesson(class_id, teacher_id, subject_id, room_id, day, lesson, schedule_id=None):
    if schedule_id:
        for s in DATA["schedule"]:
            if s["id"] == schedule_id:
                s["teacher_id"] = teacher_id
                s["subject_id"] = subject_id
                s["room_id"] = room_id
                break
    else:
        DATA["schedule"].append({
            "id": _next_id(DATA["schedule"]),
            "class_id": class_id,
            "teacher_id": teacher_id,
            "subject_id": subject_id,
            "room_id": room_id,
            "day_of_week": day,
            "lesson_number": lesson,
        })
    save()


def delete_lesson(schedule_id):
    DATA["schedule"] = [s for s in DATA["schedule"] if s["id"] != schedule_id]
    save()
