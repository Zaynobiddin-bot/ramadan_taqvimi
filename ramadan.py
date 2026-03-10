import requests
from datetime import datetime, timedelta
import pytz

# ======================= Шаҳарлар ва таймзонлар =======================
CITIES = {
    "Tashkent": {"tz": "Asia/Tashkent"},
    "Andijan": {"tz": "Asia/Tashkent"},
    "Bukhara": {"tz": "Asia/Tashkent"},
    "Fergana": {"tz": "Asia/Tashkent"},
    "Jizzakh": {"tz": "Asia/Tashkent"},
    "Namangan": {"tz": "Asia/Tashkent"},
    "Navoiy": {"tz": "Asia/Tashkent"},
    "Qashqadaryo": {"tz": "Asia/Tashkent"},
    "Samarqand": {"tz": "Asia/Tashkent"},
    "Sirdaryo": {"tz": "Asia/Tashkent"},
    "Surxondaryo": {"tz": "Asia/Tashkent"},
    "Tashkent Region": {"tz": "Asia/Tashkent"},
    "Xorazm": {"tz": "Asia/Tashkent"},
    "Karakalpakstan": {"tz": "Asia/Tashkent"}
}

# ======================= BASE TIMES (local fallback) =======================
BASE_TIMES = {
    "Tashkent": (5, 57, 18, 6),
    "Andijan": (5, 44, 17, 55),
    "Bukhara": (6, 13, 18, 27),
    "Fergana": (5, 46, 17, 57),
    "Jizzakh": (6, 2, 18, 24),
    "Namangan": (5, 47, 17, 57),
    "Navoiy": (6, 12, 18, 24),
    "Qashqadaryo": (6, 10, 18, 23),
    "Samarqand": (6, 5, 18, 18),
    "Sirdaryo": (5, 58, 18, 9),
    "Surxondaryo": (6, 3, 18, 19),
    "Tashkent Region": (5, 53, 18, 3),
    "Xorazm": (5, 31, 18, 34),
    "Karakalpakstan": (6, 20, 18, 30)
}

START_DATE = datetime(2026, 2, 19)  # Рамазон бошланиши
RAMADAN_TIMES_BY_CITY = {}

# ======================= Local jadval (30 kun) =======================
for city in CITIES:
    sah_h, sah_m, ift_h, ift_m = BASE_TIMES[city]
    RAMADAN_TIMES_BY_CITY[city] = []
    for day_offset in range(30):
        date = START_DATE + timedelta(days=day_offset)

        # ✅ Har kun 1 minut increment qilish (optional)
        sah_h_cur = sah_h + ((sah_m + day_offset) // 60)
        sah_m_cur = (sah_m + day_offset) % 60

        ift_h_cur = ift_h + ((ift_m + day_offset) // 60)
        ift_m_cur = (ift_m + day_offset) % 60

        RAMADAN_TIMES_BY_CITY[city].append({
            "date": date.strftime("%Y-%m-%d"),
            "saharlik": f"{sah_h_cur:02d}:{sah_m_cur:02d}",
            "iftorlik": f"{ift_h_cur:02d}:{ift_m_cur:02d}",
            "tz": CITIES[city]["tz"]
        })

# ================== TODAY TIMES ==================
def get_today_times(chat_id, lang="kr", day_offset=0, lat=None, lon=None):
    """
    Agar latitude/longitude berilsa real-time oladi,
    aks holda default city (agar kerak bo'lsa) yoki None bilan ishlaydi
    """
    if lat is not None and lon is not None:
        # real-time API / hisoblash funksiyasi
        return get_prayer_times_by_location(lat, lon, day_offset)
    else:
        # static jadval yo'q → hech narsa chiqmaydi yoki default city
        return None

# ================== API ORQALI VAKTLAR ==================
def get_prayer_times_by_location(lat, lon, day_offset=0):
    """
    Latitude va Longitude asosida saharlik va iftorlik vaqtlarini oladi
    day_offset = 0 → bugun
    day_offset = 1 → ertaga
    """
    date = datetime.now() + timedelta(days=day_offset)
    date_str = date.strftime("%d-%m-%Y")

    url = f"http://api.aladhan.com/v1/timings/{date_str}?latitude={lat}&longitude={lon}&method=2"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        if data.get("code") == 200:
            timings = data["data"]["timings"]
            saharlik = timings.get("Fajr", "—")
            iftorlik = timings.get("Maghrib", "—")
            return {"saharlik": saharlik, "iftorlik": iftorlik,
                    "text": f"🌅 Саҳарлик: {saharlik}\n🌇 Ифторлик: {iftorlik}"}
        else:
            return {"saharlik": "—", "iftorlik": "—", "text": "—"}
    except Exception:
        return {"saharlik": "—", "iftorlik": "—", "text": "—"}

# ================== LOCAL VAKTLAR ==================
def get_today_times_local(chat_id, RAMADAN_TIMES_BY_CITY, lang="kr", day_offset=0):
    """Local RAMADAN_TIMES_BY_CITY jadvalidan vaqt olish"""
    from users import get_user_city
    city = get_user_city(chat_id) or "Tashkent"
    tz_name = RAMADAN_TIMES_BY_CITY.get(city, RAMADAN_TIMES_BY_CITY["Tashkent"])[0]["tz"]
    tz = pytz.timezone(tz_name)
    today = datetime.now(tz).date() + timedelta(days=day_offset)
    today_str = today.strftime("%Y-%m-%d")

    times_list = RAMADAN_TIMES_BY_CITY.get(city, RAMADAN_TIMES_BY_CITY["Tashkent"])
    today_index = next((idx for idx, day in enumerate(times_list) if day["date"] == today_str), 0)
    times = times_list[today_index]

    if lang == "kr":
        text = f"📅 Сана: {times['date']}\n🌅 Саҳарлик: {times['saharlik']}\n🌇 Ифторлик: {times['iftorlik']}"
    else:
        text = f"📅 Sana: {times['date']}\n🌅 Saharlik: {times['saharlik']}\n🌇 Iftorlik: {times['iftorlik']}"

    times["text"] = text
    return times

# ================== OYLIK JADVAL ==================
def get_month_schedule(chat_id, lang="kr"):
    schedule = ""
    for i in range(30):
        times = get_today_times(chat_id, lang=lang, day_offset=i)
        if lang == "kr":
            schedule += f"{i+1}-кун: Саҳарлик {times['saharlik']}, Ифторлик {times['iftorlik']}\n"
        else:
            schedule += f"{i+1}-kun: Saharlik {times['saharlik']}, Iftorlik {times['iftorlik']}\n"
    return schedule