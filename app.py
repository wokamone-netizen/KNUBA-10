
import json
import os
import threading
import uuid
from datetime import date, datetime

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

TRIPS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trips.json")
_lock = threading.Lock()

# ---------------------------------------------------------------------------
# ДАНІ (ціни в USD, орієнтовні)
# ---------------------------------------------------------------------------
CITIES = {
    "Київ": {
        "country": "Україна",
        "food_per_day": 20,
        "attractions": [
            {"name": "Києво-Печерська лавра", "cost": 6, "hours": 3, "type": "історія"},
            {"name": "Софійський собор", "cost": 5, "hours": 2, "type": "історія"},
            {"name": "Андріївський узвіз", "cost": 0, "hours": 2, "type": "прогулянка"},
            {"name": "Золоті ворота", "cost": 2, "hours": 1, "type": "історія"},
            {"name": "Музей «Чорнобиль»", "cost": 5, "hours": 2, "type": "музей"},
            {"name": "Володимирська гірка", "cost": 0, "hours": 1, "type": "прогулянка"},
            {"name": "Пейзажна алея", "cost": 0, "hours": 1, "type": "прогулянка"},
            {"name": "Музей Гончара", "cost": 3, "hours": 2, "type": "музей"},
        ],
        "hotels": [
            {"name": "Хостел Kiev Central", "price": 12, "stars": 2},
            {"name": "Готель Ukraine City", "price": 45, "stars": 3},
            {"name": "Hyatt Regency Kyiv", "price": 110, "stars": 5},
        ],
        "fun": [
            {"name": "Вечір в опері", "cost": 15},
            {"name": "Прогулянка Дніпром на катері", "cost": 10},
            {"name": "Гастротур по Подолу", "cost": 25},
        ],
    },
    "Львів": {
        "country": "Україна",
        "food_per_day": 20,
        "attractions": [
            {"name": "Площа Ринок", "cost": 0, "hours": 2, "type": "прогулянка"},
            {"name": "Високий Замок", "cost": 0, "hours": 2, "type": "прогулянка"},
            {"name": "Львівська опера", "cost": 5, "hours": 2, "type": "історія"},
            {"name": "Личаківський цвинтар", "cost": 3, "hours": 2, "type": "історія"},
            {"name": "Музей ідей", "cost": 4, "hours": 1, "type": "музей"},
            {"name": "Ратуша (вежа)", "cost": 3, "hours": 1, "type": "історія"},
            {"name": "Пивна лабораторія", "cost": 8, "hours": 2, "type": "музей"},
        ],
        "hotels": [
            {"name": "Хостел Lviv Backpackers", "price": 10, "stars": 2},
            {"name": "Готель Нобіліс", "price": 55, "stars": 4},
            {"name": "Леополіс", "price": 130, "stars": 5},
        ],
        "fun": [
            {"name": "Кавовий квест по місту", "cost": 12},
            {"name": "Шоколадна майстерня", "cost": 15},
            {"name": "Нічна екскурсія підземеллями", "cost": 18},
        ],
    },
    "Одеса": {
        "country": "Україна",
        "food_per_day": 22,
        "attractions": [
            {"name": "Потьомкінські сходи", "cost": 0, "hours": 1, "type": "прогулянка"},
            {"name": "Одеський оперний театр", "cost": 6, "hours": 2, "type": "історія"},
            {"name": "Дерибасівська вулиця", "cost": 0, "hours": 2, "type": "прогулянка"},
            {"name": "Одеські катакомби", "cost": 10, "hours": 2, "type": "музей"},
            {"name": "Приморський бульвар", "cost": 0, "hours": 1, "type": "прогулянка"},
            {"name": "Привоз (ринок)", "cost": 0, "hours": 2, "type": "прогулянка"},
        ],
        "hotels": [
            {"name": "Хостел Sea Breeze", "price": 11, "stars": 2},
            {"name": "Готель Duke", "price": 60, "stars": 4},
            {"name": "Бристоль", "price": 100, "stars": 5},
        ],
        "fun": [
            {"name": "Пляж Аркадія + шезлонг", "cost": 8},
            {"name": "Яхта на захід сонця", "cost": 30},
        ],
    },
    "Прага": {
        "country": "Чехія",
        "food_per_day": 35,
        "attractions": [
            {"name": "Карлів міст", "cost": 0, "hours": 1, "type": "прогулянка"},
            {"name": "Празький Град", "cost": 14, "hours": 4, "type": "історія"},
            {"name": "Староміська площа та Орлой", "cost": 7, "hours": 2, "type": "історія"},
            {"name": "Музей Кафки", "cost": 10, "hours": 2, "type": "музей"},
            {"name": "Петршинська вежа", "cost": 6, "hours": 2, "type": "прогулянка"},
            {"name": "Єврейський квартал", "cost": 18, "hours": 3, "type": "історія"},
            {"name": "Танцюючий будинок", "cost": 3, "hours": 1, "type": "прогулянка"},
        ],
        "hotels": [
            {"name": "Hostel One Prague", "price": 20, "stars": 2},
            {"name": "Hotel Century Old Town", "price": 95, "stars": 4},
            {"name": "Four Seasons Prague", "price": 320, "stars": 5},
        ],
        "fun": [
            {"name": "Круїз по Влтаві", "cost": 20},
            {"name": "Дегустація чеського пива", "cost": 25},
            {"name": "Чорний театр", "cost": 30},
        ],
    },
    "Париж": {
        "country": "Франція",
        "food_per_day": 55,
        "attractions": [
            {"name": "Ейфелева вежа", "cost": 30, "hours": 3, "type": "прогулянка"},
            {"name": "Лувр", "cost": 20, "hours": 4, "type": "музей"},
            {"name": "Монмартр і Сакре-Кер", "cost": 0, "hours": 3, "type": "прогулянка"},
            {"name": "Нотр-Дам (зовні)", "cost": 0, "hours": 1, "type": "історія"},
            {"name": "Музей Орсе", "cost": 16, "hours": 3, "type": "музей"},
            {"name": "Тріумфальна арка", "cost": 15, "hours": 1, "type": "історія"},
            {"name": "Люксембурзький сад", "cost": 0, "hours": 2, "type": "прогулянка"},
        ],
        "hotels": [
            {"name": "Generator Paris", "price": 40, "stars": 2},
            {"name": "Hotel Le Marais", "price": 150, "stars": 4},
            {"name": "Ritz Paris", "price": 1200, "stars": 5},
        ],
        "fun": [
            {"name": "Круїз по Сені", "cost": 18},
            {"name": "Кабаре Мулен Руж", "cost": 120},
            {"name": "Майстер-клас з круасанів", "cost": 60},
        ],
    },
}

# частка бюджету: житло / їжа / розваги / резерв
SPLIT = {"lodging": 0.40, "food": 0.25, "activities": 0.20, "reserve": 0.15}


# ---------------------------------------------------------------------------
# БІЗНЕС-ЛОГІКА
# ---------------------------------------------------------------------------
def parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def choose_hotel(hotels, nights, lodging_budget):
    """Найкращий (за зірками) готель, що вкладається в бюджет на житло."""
    nights = max(nights, 1)
    affordable = [h for h in hotels if h["price"] * nights <= lodging_budget]
    if affordable:
        best = max(affordable, key=lambda h: (h["stars"], -h["price"]))
        return best, True
    return min(hotels, key=lambda h: h["price"]), False


def build_route(attractions, days, activity_budget, interests):
    """Жадібно розкладає пам'ятки по днях (до 8 годин на день)."""
    # пріоритет: обрані інтереси, потім безкоштовні, потім дешевші
    ordered = sorted(
        attractions,
        key=lambda a: (a["type"] not in interests if interests else False, a["cost"]),
    )
    plan = [{"day": d + 1, "items": [], "hours": 0, "cost": 0} for d in range(days)]
    left = activity_budget
    for a in ordered:
        if a["cost"] > left:
            continue
        # шукаємо найменш завантажений день, куди пам'ятка влізе
        for day in sorted(plan, key=lambda x: x["hours"]):
            if day["hours"] + a["hours"] <= 8:
                day["items"].append(a)
                day["hours"] += a["hours"]
                day["cost"] += a["cost"]
                left -= a["cost"]
                break
    return plan, left


def make_plan(data):
    """Повертає (plan, error)."""
    city_name = data.get("city")
    city = CITIES.get(city_name)
    if not city:
        return None, "Невідоме місто."
    try:
        start, end = parse_date(data["start"]), parse_date(data["end"])
        budget = float(data["budget"])
    except (KeyError, ValueError, TypeError):
        return None, "Перевірте дати та бюджет."
    if end < start:
        return None, "Дата повернення раніше за дату початку."
    if budget <= 0:
        return None, "Бюджет має бути більшим за 0."

    days = (end - start).days + 1
    nights = days - 1
    interests = data.get("interests") or []
    travelers = max(int(data.get("travelers") or 1), 1)

    lodging_budget = budget * SPLIT["lodging"]
    food_budget = budget * SPLIT["food"]
    act_budget = budget * SPLIT["activities"]

    hotel, hotel_ok = choose_hotel(city["hotels"], nights, lodging_budget / travelers)
    route, left = build_route(city["attractions"], days, act_budget / travelers, interests)

    # розваги на залишок бюджету активностей
    fun = [f for f in sorted(city["fun"], key=lambda x: x["cost"]) if f["cost"] <= left]
    fun_cost = 0
    chosen_fun = []
    for f in fun:
        if fun_cost + f["cost"] <= left:
            chosen_fun.append(f)
            fun_cost += f["cost"]

    lodging_total = hotel["price"] * nights * travelers
    food_total = city["food_per_day"] * days * travelers
    act_total = (sum(d["cost"] for d in route) + fun_cost) * travelers
    total = lodging_total + food_total + act_total

    warnings = []
    if not hotel_ok:
        warnings.append("Бюджету замало навіть на найдешевше житло за обраними пропорціями.")
    if total > budget:
        warnings.append(f"Орієнтовна вартість ({total:.0f}$) перевищує бюджет ({budget:.0f}$).")
    if nights == 0:
        warnings.append("Подорож на 1 день: житло не потрібне.")

    return {
        "city": city_name,
        "country": city["country"],
        "start": start.isoformat(),
        "end": end.isoformat(),
        "days": days,
        "nights": nights,
        "travelers": travelers,
        "budget": budget,
        "hotel": hotel,
        "route": route,
        "fun": chosen_fun,
        "costs": {
            "lodging": round(lodging_total, 2),
            "food": round(food_total, 2),
            "activities": round(act_total, 2),
            "total": round(total, 2),
            "left": round(budget - total, 2),
        },
        "warnings": warnings,
    }, None


# ---------------------------------------------------------------------------
# ЗБЕРЕЖЕННЯ (JSON-файл + блокування від одночасного доступу)
# ---------------------------------------------------------------------------
def load_trips():
    try:
        with open(TRIPS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_trips(trips):
    tmp = TRIPS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(trips, f, ensure_ascii=False, indent=2)
    os.replace(tmp, TRIPS_FILE)  # атомарна заміна


# ---------------------------------------------------------------------------
# МАРШРУТИ
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template_string(INDEX_HTML, cities=list(CITIES.keys()),
                                  types=["історія", "музей", "прогулянка"])


@app.route("/plan", methods=["POST"])
def plan():
    plan_data, error = make_plan(request.get_json(silent=True) or {})
    if error:
        return jsonify({"error": error}), 400
    return jsonify(plan_data)


@app.route("/save", methods=["POST"])
def save():
    data = request.get_json(silent=True) or {}
    plan_data, error = make_plan(data)
    if error:
        return jsonify({"error": error}), 400
    plan_data["id"] = uuid.uuid4().hex[:8]
    with _lock:
        trips = load_trips()
        trips.append(plan_data)
        save_trips(trips)
    return jsonify({"id": plan_data["id"]})


@app.route("/trips")
def trips_page():
    return render_template_string(TRIPS_HTML, trips=load_trips())


@app.route("/delete/<trip_id>", methods=["POST"])
def delete(trip_id):
    with _lock:
        trips = [t for t in load_trips() if t.get("id") != trip_id]
        save_trips(trips)
    return jsonify({"ok": True})


# ---------------------------------------------------------------------------
# ШАБЛОНИ (вбудовані, щоб усе було в одному .py файлі)
# ---------------------------------------------------------------------------
BASE_CSS = """
*{box-sizing:border-box}
body{font-family:Arial,sans-serif;background:#eef3f8;margin:0;color:#1f2d3d}
header{background:#1e6fd9;color:#fff;padding:16px;text-align:center}
header a{color:#fff;margin:0 10px;text-decoration:none;font-weight:bold}
main{max-width:860px;margin:20px auto;padding:0 12px}
.card{background:#fff;border-radius:10px;padding:16px;margin-bottom:16px;box-shadow:0 2px 6px #0001}
label{display:block;margin:10px 0 4px;font-weight:bold}
input,select{width:100%;padding:9px;border:1px solid #bcc7d4;border-radius:6px;font-size:15px}
.row{display:flex;gap:12px;flex-wrap:wrap}.row>div{flex:1;min-width:140px}
.chips label{display:inline-block;font-weight:normal;margin-right:12px}
.chips input{width:auto}
button{background:#2e9d4f;color:#fff;border:none;padding:10px 18px;border-radius:6px;
cursor:pointer;font-size:15px;margin-top:14px;margin-right:8px}
button.sec{background:#6b7b8c}button.del{background:#d64545;margin:0}
.day{border-left:4px solid #1e6fd9;padding-left:10px;margin:10px 0}
.warn{background:#fff3cd;padding:8px 12px;border-radius:6px;margin:6px 0}
.tag{background:#e3edf9;border-radius:10px;padding:2px 8px;font-size:12px;margin-left:6px}
table{width:100%;border-collapse:collapse}td{padding:5px 0;border-bottom:1px solid #eee}
td:last-child{text-align:right}.err{color:#c62828;font-weight:bold}
"""

INDEX_HTML = """<!DOCTYPE html>
<html lang="uk"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Планувальник подорожей</title><style>""" + BASE_CSS + """</style></head>
<body>
<header><h1>✈️ Планувальник подорожей</h1>
<a href="/">Новий план</a><a href="/trips">Мої подорожі</a></header>
<main>
<div class="card">
  <label>Пункт призначення</label>
  <select id="city">{% for c in cities %}<option>{{ c }}</option>{% endfor %}</select>
  <div class="row">
    <div><label>Від</label><input type="date" id="start"></div>
    <div><label>До</label><input type="date" id="end"></div>
  </div>
  <div class="row">
    <div><label>Бюджет, $</label><input type="number" id="budget" min="1" value="500"></div>
    <div><label>Мандрівників</label><input type="number" id="travelers" min="1" value="1"></div>
  </div>
  <label>Інтереси</label>
  <div class="chips">{% for t in types %}
    <label><input type="checkbox" class="interest" value="{{ t }}"> {{ t }}</label>{% endfor %}
  </div>
  <button id="planBtn">Скласти маршрут</button>
  <button id="saveBtn" class="sec">Зберегти план</button>
  <div id="msg"></div>
</div>
<div id="result"></div>
</main>
<script>
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g,
  c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const today = new Date(), plus = new Date(Date.now() + 3*864e5);
$('start').value = today.toISOString().slice(0,10);
$('end').value = plus.toISOString().slice(0,10);

function payload() {
  return {
    city: $('city').value, start: $('start').value, end: $('end').value,
    budget: $('budget').value, travelers: $('travelers').value,
    interests: [...document.querySelectorAll('.interest:checked')].map(i => i.value)
  };
}

function render(p) {
  let h = `<div class="card"><h2>${esc(p.city)}, ${esc(p.country)}</h2>
    <p>${esc(p.start)} — ${esc(p.end)} · ${p.days} дн. / ${p.nights} ноч. · ${p.travelers} осіб</p>`;
  p.warnings.forEach(w => h += `<div class="warn">⚠️ ${esc(w)}</div>`);
  h += `<h3>🏨 Проживання</h3><p>${esc(p.hotel.name)} — ${'★'.repeat(p.hotel.stars)}
    (${p.hotel.price}$/ніч)</p><h3>🗺️ Маршрут</h3>`;
  p.route.forEach(d => {
    h += `<div class="day"><b>День ${d.day}</b> (${d.hours} год, ${d.cost}$)<ul>`;
    if (!d.items.length) h += '<li>Вільний день / відпочинок</li>';
    d.items.forEach(a => h += `<li>${esc(a.name)}<span class="tag">${esc(a.type)}</span>
      — ${a.cost ? a.cost + '$' : 'безкоштовно'}</li>`);
    h += '</ul></div>';
  });
  h += '<h3>🎭 Розваги</h3><ul>';
  if (!p.fun.length) h += '<li>Бюджету на додаткові розваги не залишилось</li>';
  p.fun.forEach(f => h += `<li>${esc(f.name)} — ${f.cost}$</li>`);
  const c = p.costs;
  h += `</ul><h3>💰 Кошторис</h3><table>
    <tr><td>Житло</td><td>${c.lodging}$</td></tr>
    <tr><td>Їжа</td><td>${c.food}$</td></tr>
    <tr><td>Пам'ятки і розваги</td><td>${c.activities}$</td></tr>
    <tr><td><b>Разом</b></td><td><b>${c.total}$</b></td></tr>
    <tr><td>Залишок бюджету</td><td>${c.left}$</td></tr></table></div>`;
  $('result').innerHTML = h;
}

async function send(url) {
  $('msg').innerHTML = '';
  const r = await fetch(url, {method:'POST',
    headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload())});
  const data = await r.json();
  if (!r.ok) { $('msg').innerHTML = `<p class="err">${esc(data.error)}</p>`; return null; }
  return data;
}
$('planBtn').onclick = async () => { const d = await send('/plan'); if (d) render(d); };
$('saveBtn').onclick = async () => {
  const d = await send('/save');
  if (d) $('msg').innerHTML = '<p>✅ План збережено у «Мої подорожі»</p>';
};
</script></body></html>"""

TRIPS_HTML = """<!DOCTYPE html>
<html lang="uk"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Мої подорожі</title><style>""" + BASE_CSS + """</style></head>
<body>
<header><h1>🧳 Мої подорожі</h1>
<a href="/">Новий план</a><a href="/trips">Мої подорожі</a></header>
<main>
{% if not trips %}<div class="card">Збережених планів поки немає.</div>{% endif %}
{% for t in trips %}
<div class="card" id="trip-{{ t.id }}">
  <h3>{{ t.city }}, {{ t.country }} · {{ t.start }} — {{ t.end }}</h3>
  <p>Готель: {{ t.hotel.name }} · Разом: <b>{{ t.costs.total }}$</b>
     з бюджету {{ t.budget|int }}$ · {{ t.travelers }} осіб</p>
  {% for d in t.route %}
    <div class="day"><b>День {{ d.day }}:</b>
    {% if d["items"] %}{{ d["items"]|map(attribute="name")|join(", ") }}
    {% else %}відпочинок{% endif %}</div>
  {% endfor %}
  <button class="del" onclick="del('{{ t.id }}')">Видалити</button>
</div>
{% endfor %}
</main>
<script>
async function del(id) {
  if (!confirm('Видалити цей план?')) return;
  await fetch('/delete/' + id, {method: 'POST'});
  document.getElementById('trip-' + id).remove();
}
</script></body></html>"""


if __name__ == "__main__":
    app.run(debug=True)
