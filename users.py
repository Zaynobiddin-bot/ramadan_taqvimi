import json
from pathlib import Path

USERS_FILE = Path("users.json")
USERS = {}

def load_users():
    global USERS
    if not USERS_FILE.exists():
        USERS = {}
        return USERS
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            if isinstance(data, dict):
                USERS = data
            else:
                USERS = {}
        except:
            USERS = {}
    return USERS

def save_users():
    with open("users.json", "w", encoding="utf-8") as f:
        json.dump(USERS, f, ensure_ascii=False, indent=4)

def user_exists(chat_id):
    global USERS
    load_users()
    return str(chat_id) in USERS

def register_user(chat_id):
    global USERS
    chat_id_str = str(chat_id)
    if chat_id_str not in USERS:
        USERS[chat_id_str] = {
            "lang": "kr",
            "city": "Tashkent",
            "latitude": None,
            "longitude": None,
            "name": "",
            "surname": "",
            "gender": "",
            "age": None,
            "phone": ""
        }
        save_users()
    return USERS[chat_id_str]

def get_user_lang(chat_id):
    """Фойдаланувчи тилини олиш"""
    user = USERS.get(str(chat_id))
    if user and "lang" in user:
        return user["lang"]  # 'kr' ёки 'lat'
    return "kr"

def set_user_lang(chat_id, lang):
    if str(chat_id) not in USERS:
        USERS[str(chat_id)] = {}

    USERS[str(chat_id)]["lang"] = lang
    save_users()

def update_user_city(chat_id, city_name=None, latitude=None, longitude=None):
    global USERS
    if str(chat_id) not in USERS:
        register_user(chat_id)
    if city_name:
        USERS[str(chat_id)]["city"] = city_name
    if latitude is not None:
        USERS[str(chat_id)]["latitude"] = latitude
    if longitude is not None:
        USERS[str(chat_id)]["longitude"] = longitude
    save_users()

def get_user_city(chat_id):
    global USERS
    return USERS.get(str(chat_id), {}).get("city", "Tashkent")

def get_user_location(chat_id):
    global USERS
    u = USERS.get(str(chat_id), {})
    return u.get("latitude"), u.get("longitude")

def get_all_users():
    global USERS
    return list(USERS.keys())