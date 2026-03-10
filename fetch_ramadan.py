import requests, json
from bs4 import BeautifulSoup

# Шаҳарлар ва URL slug
CITIES = {
    "Tashkent": {"kr": "Тошкент", "lat": "Toshkent", "slug": "tashkent"},
    "Andijan": {"kr": "Андижон", "lat": "Andijon", "slug": "andijon"},
    "Bukhara": {"kr": "Бухоро", "lat": "Buxoro", "slug": "buxoro"},
    "Fergana": {"kr": "Фарғона", "lat": "Farg‘ona", "slug": "fergana"},
    "Jizzakh": {"kr": "Жиззах", "lat": "Jizzax", "slug": "jizzax"},
    "Namangan": {"kr": "Наманган", "lat": "Namangan", "slug": "namangan"},
    "Navoiy": {"kr": "Навоий", "lat": "Navoiy", "slug": "navoiy"},
    "Qashqadaryo": {"kr": "Қашқадарё", "lat": "Qashqadaryo", "slug": "qashqadaryo"},
    "Samarqand": {"kr": "Самарқанд", "lat": "Samarqand", "slug": "samarqand"},
    "Sirdaryo": {"kr": "Сирдарё", "lat": "Sirdaryo", "slug": "sirdaryo"},
    "Surxondaryo": {"kr": "Сурхондарё", "lat": "Surxondaryo", "slug": "surxondaryo"},
    "Xorazm": {"kr": "Хоразм", "lat": "Xorazm", "slug": "xorazm"},
    "Republic of Karakalpakstan": {"kr": "Қорақалпоғистон", "lat": "Qoraqalpog‘iston", "slug": "karakalpakstan"}
}

BASE_URL = "https://takvim.uz/ramazon"
OUTPUT_FILE = "ramadan_times.json"

result = {}

for city_name, city_info in CITIES.items():
    print(f"Олинаётган шаҳар: {city_name}")
    city_slug = city_info["slug"]
    url = f"{BASE_URL}/{city_slug}"

    try:
        html = requests.get(url, timeout=15).text
    except requests.RequestException as e:
        print(f"❌ Ошибка олишда {city_name}: {e}")
        continue

    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")

    if not table:
        print("❌ Жадвал топилмади:", city_name)
        continue

    rows = table.find_all("tr")[1:]  # 1-қатор тақрибан бош қатор
    kr_days = []
    lat_days = []

    for r in rows:
        cols = [c.text.strip() for c in r.find_all("td")]
        if len(cols) >= 3:
            kun = cols[0]
            sahar = cols[1]
            iftor = cols[2]

            kr_days.append({"kun": kun, "sahar": sahar, "iftor": iftor})
            # Лотин ҳарфларини киритиш (ўзи сайтдан киритилган ҳолда)
            lat_days.append({"kun": kun, "sahar": sahar, "iftor": iftor})

    result[city_name] = {"kr": kr_days, "lat": lat_days}

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("✅ ramadan_times.json тайёр!")