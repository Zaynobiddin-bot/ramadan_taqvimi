from pathlib import Path
from datetime import datetime, timedelta

# ================= BOT CONFIG =================
TOKEN = "8787493994:AAFjZUximTvvCO2lOPrWM6phMXd3auiGadg"
USERS_FILE = Path("users.json")
RAMADAN_FILE = Path("ramadan_times.json")

# ================= DUOLAR / PRAYERS =================
SAHAR_DUA_KR = (
    "🌅 Саҳарлик дуоси:\n\n"
    "Навайту ан асума совма шаҳри рамазона "
    "минал фажри илал мағриби холисан лиллаҳи таоло. Аллоху акбар.\n\n"
    "📖 Маъноси:\n"
    "Рамазон ойининг рўзасини субҳдан то кун ботгунча "
    "тутмоқликни ният қилдим. Холис Аллох учун. Аллох буюкдир. (Кирилл)"
)

SAHAR_DUA_LT = (
    "🌅 Saharlik duosi:\n\n"
    "Navaytu an asuma sovma shahri ramazona "
    "minal fajri ilal mag‘ribi xolisan lillahi taolo.\n"
    "Allohu akbar.\n\n"
    "📖 Ma’nosi:\n"
    "Ramazon oyining ro'zasini subhdan to kun botguncha "
    "tutmoqlikni niyat qildim. Xolis Alloh uchun. Alloh buyukdir. (Lotin)"
)

IFTOR_DUA_KR = (
    "🌇 Ифторлик дуоси:\n\n"
    "Аллоҳумма лака сумту ва бика аманту "
    "ва алайка таваккалту ва ала ризқика афтарту.\n"
    "Фағфирли я Ғоффару ма қоддамту ва ма аххорту.\n\n"
    "📖 Маъноси:\n"
    "Эй Аллоҳ, ушбу рўзамни Сен учун тутдим ва Сенга иймон келтирдим, "
    "Сенга таваккал қилдим ва берган ризқинг билан ифтор қилдим.\n"
    "Эй гуноҳларни афв қилувчи Зот, менинг аввалги ва кейинги гуноҳларимни мағфират қилгин. (Кирилл)"
)

IFTOR_DUA_LT = (
    "🌇 Iftorlik duosi:\n\n"
    "Allohumma laka sumtu va bika amantu "
    "va alayka tavakkaltu va ala rizqika aftartu.\n"
    "Fag‘firli ya G‘offaru ma qaddamtu va ma axxortu.\n\n"
    "📖 Ma’nosi:\n"
    "Ey Alloh, ushbu ro‘zamni Sen uchun tutdim va Senga iymon keltirdim, "
    "Senga tavakkal qildim va bergan rizqing bilan iftor qildim.\n"
    "Ey gunohlarni afv qiluvchi Zot, mening avvalgi va keyingi gunohlarimni mag‘firat qilgin. (Lotin)"
)

DUOLAR = {
    "kr": {"sahar": SAHAR_DUA_KR, "iftor": IFTOR_DUA_KR},
    "lat": {"sahar": SAHAR_DUA_LT, "iftor": IFTOR_DUA_LT}
}

# ================= CITIES =================
CITIES = {
    "Tashkent": {"tz": "Asia/Tashkent", "kr": "Тошкент", "lat": "Toshkent"},
    "Andijan": {"tz": "Asia/Andijan", "kr": "Андижон", "lat": "Andijon"},
    "Bukhara": {"tz": "Asia/Bukhara", "kr": "Бухоро", "lat": "Buxoro"},
    "Fergana": {"tz": "Asia/Fergana", "kr": "Фарғона", "lat": "Farg‘ona"},
    "Jizzakh": {"tz": "Asia/Jizzakh", "kr": "Жиззах", "lat": "Jizzax"},
    "Namangan": {"tz": "Asia/Namangan", "kr": "Наманган", "lat": "Namangan"},
    "Navoiy": {"tz": "Asia/Navoiy", "kr": "Навоий", "lat": "Navoiy"},
    "Qashqadaryo": {"tz": "Asia/Qashqadaryo", "kr": "Қашқадарё", "lat": "Qashqadaryo"},
    "Samarqand": {"tz": "Asia/Samarkand", "kr": "Самарқанд", "lat": "Samarqand"},
    "Sirdaryo": {"tz": "Asia/Sirdaryo", "kr": "Сирдарё", "lat": "Sirdaryo"},
    "Surxondaryo": {"tz": "Asia/Surxondaryo", "kr": "Сурхондарё", "lat": "Surxondaryo"},
    "Xorazm": {"tz": "Asia/Khiva", "kr": "Хоразм", "lat": "Xorazm"},
    "Karakalpakstan": {"tz": "Asia/Nukus", "kr": "Қорақалпоғистон", "lat": "Qoraqalpog‘iston"}
}

# ================= BASE TIMES =================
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
    "Tashkent Region": (5, 53, 18, 3 ),
    "Xorazm": (5, 31, 18, 34 ),
    "Karakalpakstan": (6, 20, 18, 30)
}


# ================= RAMADAN TIMES =================
START_DATE = datetime(2026, 2, 19)
RAMADAN_TIMES_BY_CITY = {}

for city in CITIES:
    sah_h, sah_m, ift_h, ift_m = BASE_TIMES[city]
    RAMADAN_TIMES_BY_CITY[city] = []
    for day_offset in range(30):
        date = START_DATE + timedelta(days=day_offset)
        # Saharlik
        sah_m_cur = sah_m + day_offset
        sah_h_cur = sah_h + (sah_m_cur // 60)
        sah_m_cur %= 60
        # Iftorlik
        ift_m_cur = ift_m + day_offset
        ift_h_cur = ift_h + (ift_m_cur // 60)
        ift_m_cur %= 60
        RAMADAN_TIMES_BY_CITY[city].append({
            "date": date.strftime("%Y-%m-%d"),
            "saharlik": f"{sah_h_cur:02d}:{sah_m_cur:02d}",
            "iftorlik": f"{ift_h_cur:02d}:{ift_m_cur:02d}",
            "tz": CITIES[city]["tz"]
        })