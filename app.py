import os
import json
import sqlite3
import datetime
import requests
from flask import Flask, request, jsonify, Response
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'fitness.db')
CONFIG_PATH = os.path.join(BASE_DIR, 'config.json')

DEFAULT_SETTINGS = {
    'nickname': '指挥官',
    'height': '171',
    'initial_weight': '88.5',
    'target_weight': '72.5',
    'target_date': '2026-08-01',
    'api_key': ''
}

DEFAULT_FOODS = [
    {"name": "米饭", "calories": 116, "unit": "100g"},
    {"name": "馒头", "calories": 223, "unit": "100g"},
    {"name": "面条(煮)", "calories": 110, "unit": "100g"},
    {"name": "小米粥", "calories": 46, "unit": "100g"},
    {"name": "燕麦片", "calories": 377, "unit": "100g"},
    {"name": "全麦面包", "calories": 246, "unit": "100g"},
    {"name": "鸡蛋(煮)", "calories": 144, "unit": "100g"},
    {"name": "牛奶", "calories": 54, "unit": "100ml"},
    {"name": "豆浆", "calories": 31, "unit": "100ml"},
    {"name": "豆腐脑", "calories": 15, "unit": "100g"},
    {"name": "鸡胸肉(煮)", "calories": 165, "unit": "100g"},
    {"name": "猪瘦肉", "calories": 143, "unit": "100g"},
    {"name": "牛肉(瘦)", "calories": 106, "unit": "100g"},
    {"name": "鱼肉(蒸)", "calories": 120, "unit": "100g"},
    {"name": "虾(煮)", "calories": 93, "unit": "100g"},
    {"name": "鸡腿肉", "calories": 181, "unit": "100g"},
    {"name": "鸡翅(烤)", "calories": 230, "unit": "100g"},
    {"name": "火腿肠", "calories": 212, "unit": "100g"},
    {"name": "豆腐", "calories": 76, "unit": "100g"},
    {"name": "番茄炒蛋", "calories": 120, "unit": "100g"},
    {"name": "青椒肉丝", "calories": 150, "unit": "100g"},
    {"name": "红烧肉", "calories": 470, "unit": "100g"},
    {"name": "糖醋排骨", "calories": 300, "unit": "100g"},
    {"name": "清蒸鱼", "calories": 110, "unit": "100g"},
    {"name": "炒青菜", "calories": 45, "unit": "100g"},
    {"name": "凉拌黄瓜", "calories": 30, "unit": "100g"},
    {"name": "土豆丝", "calories": 80, "unit": "100g"},
    {"name": "茄子煲", "calories": 120, "unit": "100g"},
    {"name": "麻婆豆腐", "calories": 130, "unit": "100g"},
    {"name": "饺子(猪肉)", "calories": 220, "unit": "100g"},
    {"name": "包子(猪肉)", "calories": 230, "unit": "100g"},
    {"name": "油条", "calories": 386, "unit": "100g"},
    {"name": "煎饼", "calories": 350, "unit": "100g"},
    {"name": "汉堡", "calories": 250, "unit": "个"},
    {"name": "披萨", "calories": 266, "unit": "100g"},
    {"name": "薯条", "calories": 312, "unit": "100g"},
    {"name": "可乐", "calories": 43, "unit": "100ml"},
    {"name": "奶茶", "calories": 65, "unit": "100ml"},
    {"name": "咖啡(美式)", "calories": 2, "unit": "100ml"},
    {"name": "苹果", "calories": 52, "unit": "100g"},
    {"name": "香蕉", "calories": 89, "unit": "100g"},
    {"name": "橙子", "calories": 47, "unit": "100g"},
    {"name": "西瓜", "calories": 30, "unit": "100g"},
    {"name": "葡萄", "calories": 69, "unit": "100g"},
    {"name": "酸奶", "calories": 70, "unit": "100g"}
]

DEFAULT_EXERCISES = [
    {"name": "跑步(8km/h)", "calories_per_hour": 500},
    {"name": "跑步(10km/h)", "calories_per_hour": 650},
    {"name": "快走", "calories_per_hour": 300},
    {"name": "游泳(慢)", "calories_per_hour": 400},
    {"name": "游泳(快)", "calories_per_hour": 700},
    {"name": "骑行(休闲)", "calories_per_hour": 280},
    {"name": "骑行(快速)", "calories_per_hour": 500},
    {"name": "跳绳", "calories_per_hour": 700},
    {"name": "瑜伽", "calories_per_hour": 200},
    {"name": "普拉提", "calories_per_hour": 220},
    {"name": "力量训练", "calories_per_hour": 350},
    {"name": "HIIT", "calories_per_hour": 600},
    {"name": "篮球", "calories_per_hour": 450},
    {"name": "足球", "calories_per_hour": 500},
    {"name": "羽毛球", "calories_per_hour": 350},
    {"name": "乒乓球", "calories_per_hour": 250},
    {"name": "网球", "calories_per_hour": 400},
    {"name": "爬山", "calories_per_hour": 450},
    {"name": "爬楼梯", "calories_per_hour": 500},
    {"name": "椭圆机", "calories_per_hour": 400},
    {"name": "划船机", "calories_per_hour": 450},
    {"name": "深蹲", "calories_per_hour": 400},
    {"name": "俯卧撑", "calories_per_hour": 350},
    {"name": "仰卧起坐", "calories_per_hour": 300},
    {"name": "平板支撑", "calories_per_hour": 250},
    {"name": "波比跳", "calories_per_hour": 600},
    {"name": "开合跳", "calories_per_hour": 500},
    {"name": "拉伸放松", "calories_per_hour": 120},
    {"name": "家务劳动", "calories_per_hour": 150},
    {"name": "散步", "calories_per_hour": 200}
]

def init_config():
    if not os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(DEFAULT_SETTINGS, f, ensure_ascii=False, indent=2)

def get_config():
    init_config()
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_config(cfg):
    with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS weights (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, weight REAL, body_fat REAL, note TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS diet (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, meal_type TEXT, food_name TEXT,
        calories REAL, amount REAL, unit TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS exercises (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, type TEXT, duration INTEGER,
        calories REAL, note TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS sleep (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, hours REAL, quality TEXT, note TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS photos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, image_data TEXT, thumbnail TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS pain (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, body_part TEXT, level INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS checkins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT UNIQUE)''')
    c.execute('''CREATE TABLE IF NOT EXISTS custom_foods (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, calories REAL, unit TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS custom_exercises (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, calories_per_hour REAL)''')
    conn.commit()
    conn.close()

def init_defaults():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM custom_foods")
    if c.fetchone()[0] == 0:
        for f in DEFAULT_FOODS:
            c.execute("INSERT INTO custom_foods (name, calories, unit) VALUES (?,?,?)",
                     (f['name'], f['calories'], f['unit']))
    c.execute("SELECT COUNT(*) FROM custom_exercises")
    if c.fetchone()[0] == 0:
        for e in DEFAULT_EXERCISES:
            c.execute("INSERT INTO custom_exercises (name, calories_per_hour) VALUES (?,?)",
                     (e['name'], e['calories_per_hour']))
    conn.commit()
    conn.close()

init_db()
init_defaults()

@app.route('/')
def index():
    html_path = os.path.join(BASE_DIR, 'index.html')
    if os.path.exists(html_path):
        with open(html_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "index.html not found", 404

@app.route('/api/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'GET':
        return jsonify(get_config())
    else:
        data = request.json
        cfg = get_config()
        cfg.update(data)
        save_config(cfg)
        return jsonify({"ok": True})

@app.route('/api/weights', methods=['GET', 'POST'])
def weights():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        c.execute("SELECT * FROM weights ORDER BY date DESC LIMIT 30")
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        c.execute("INSERT INTO weights (date, weight, body_fat, note) VALUES (?,?,?,?)",
                 (d['date'], d['weight'], d.get('body_fat') or None, d.get('note', '')))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

@app.route('/api/weights/<int:rid>', methods=['DELETE'])
def del_weight(rid):
    conn = get_db()
    conn.execute("DELETE FROM weights WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route('/api/diet', methods=['GET', 'POST'])
def diet():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        date = request.args.get('date', datetime.date.today().isoformat())
        c.execute("SELECT * FROM diet WHERE date=? ORDER BY id DESC", (date,))
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        c.execute("INSERT INTO diet (date, meal_type, food_name, calories, amount, unit) VALUES (?,?,?,?,?,?)",
                 (d['date'], d['meal_type'], d['food_name'], d['calories'], d['amount'], d['unit']))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

@app.route('/api/diet/<int:rid>', methods=['DELETE'])
def del_diet(rid):
    conn = get_db()
    conn.execute("DELETE FROM diet WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route('/api/exercises', methods=['GET', 'POST'])
def exercises():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        date = request.args.get('date', datetime.date.today().isoformat())
        c.execute("SELECT * FROM exercises WHERE date=? ORDER BY id DESC", (date,))
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        c.execute("INSERT INTO exercises (date, type, duration, calories, note) VALUES (?,?,?,?,?)",
                 (d['date'], d['type'], d['duration'], d['calories'], d.get('note', '')))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

@app.route('/api/exercises/<int:rid>', methods=['DELETE'])
def del_exercise(rid):
    conn = get_db()
    conn.execute("DELETE FROM exercises WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route('/api/sleep', methods=['GET', 'POST'])
def sleep():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        c.execute("SELECT * FROM sleep ORDER BY date DESC LIMIT 14")
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        c.execute("INSERT INTO sleep (date, hours, quality, note) VALUES (?,?,?,?)",
                 (d['date'], d['hours'], d['quality'], d.get('note', '')))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

@app.route('/api/sleep/<int:rid>', methods=['DELETE'])
def del_sleep(rid):
    conn = get_db()
    conn.execute("DELETE FROM sleep WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route('/api/photos', methods=['GET', 'POST'])
def photos():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        c.execute("SELECT id, date, thumbnail FROM photos ORDER BY date DESC")
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        c.execute("INSERT INTO photos (date, image_data, thumbnail) VALUES (?,?,?)",
                 (d['date'], d['image_data'], d['thumbnail']))
        conn.commit()
        last = c.lastrowid
        conn.close()
        return jsonify({"ok": True, "id": last})

@app.route('/api/photos/<int:rid>', methods=['DELETE', 'GET'])
def photo_detail(rid):
    conn = get_db()
    c = conn.cursor()
    if request.method == 'DELETE':
        conn.execute("DELETE FROM photos WHERE id=?", (rid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})
    else:
        c.execute("SELECT image_data FROM photos WHERE id=?", (rid,))
        row = c.fetchone()
        conn.close()
        if row:
            return jsonify({"image_data": row['image_data']})
        return jsonify({"error": "not found"}), 404

@app.route('/api/pain', methods=['GET', 'POST'])
def pain():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        date = request.args.get('date', datetime.date.today().isoformat())
        c.execute("SELECT * FROM pain WHERE date=?", (date,))
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        c.execute("DELETE FROM pain WHERE date=? AND body_part=?", (d['date'], d['body_part']))
        if d['level'] > 0:
            c.execute("INSERT INTO pain (date, body_part, level) VALUES (?,?,?)",
                     (d['date'], d['body_part'], d['level']))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

@app.route('/api/pain/<int:rid>', methods=['DELETE'])
def del_pain(rid):
    conn = get_db()
    conn.execute("DELETE FROM pain WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route('/api/checkins', methods=['GET', 'POST'])
def checkins():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        c.execute("SELECT date FROM checkins ORDER BY date DESC")
        rows = [r['date'] for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        date = d.get('date', datetime.date.today().isoformat())
        try:
            c.execute("INSERT INTO checkins (date) VALUES (?)", (date,))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        conn.close()
        return jsonify({"ok": True})

@app.route('/api/foods', methods=['GET', 'POST'])
def foods():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        c.execute("SELECT * FROM custom_foods")
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        c.execute("INSERT INTO custom_foods (name, calories, unit) VALUES (?,?,?)",
                 (d['name'], d['calories'], d['unit']))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

@app.route('/api/foods/<int:rid>', methods=['DELETE'])
def del_food(rid):
    conn = get_db()
    conn.execute("DELETE FROM custom_foods WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route('/api/exercise_types', methods=['GET', 'POST'])
def exercise_types():
    conn = get_db()
    c = conn.cursor()
    if request.method == 'GET':
        c.execute("SELECT * FROM custom_exercises")
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)
    else:
        d = request.json
        c.execute("INSERT INTO custom_exercises (name, calories_per_hour) VALUES (?,?)",
                 (d['name'], d['calories_per_hour']))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

@app.route('/api/exercise_types/<int:rid>', methods=['DELETE'])
def del_ex_type(rid):
    conn = get_db()
    conn.execute("DELETE FROM custom_exercises WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route('/api/analyze', methods=['POST'])
def analyze():
    cfg = get_config()
    key = cfg.get('api_key', '').strip()
    if not key:
        return jsonify({"error": "请先设置 Kimi API Key"}), 400
    conn = get_db()
    c = conn.cursor()
    today = datetime.date.today()
    start = (today - datetime.timedelta(days=14)).isoformat()
    c.execute("SELECT * FROM weights WHERE date >= ? ORDER BY date", (start,))
    weights = [dict(r) for r in c.fetchall()]
    c.execute("SELECT * FROM diet WHERE date >= ? ORDER BY date", (start,))
    diets = [dict(r) for r in c.fetchall()]
    c.execute("SELECT * FROM exercises WHERE date >= ? ORDER BY date", (start,))
    exs = [dict(r) for r in c.fetchall()]
    c.execute("SELECT * FROM sleep WHERE date >= ? ORDER BY date", (start,))
    sleeps = [dict(r) for r in c.fetchall()]
    conn.close()
    prompt = f"""你是一位专业的赛博朋克风格健身教练。请根据以下用户数据进行战术分析，用中文回复。
用户档案：
- 昵称：{cfg.get('nickname', '指挥官')}
- 身高：{cfg.get('height', '171')} cm
- 初始体重：{cfg.get('initial_weight', '88.5')} kg
- 目标体重：{cfg.get('target_weight', '72.5')} kg
- 目标日期：{cfg.get('target_date', '2026-08-01')}
最近14天数据：
体重记录：{json.dumps(weights, ensure_ascii=False)}
饮食记录：{json.dumps(diets, ensure_ascii=False)}
运动记录：{json.dumps(exs, ensure_ascii=False)}
睡眠记录：{json.dumps(sleeps, ensure_ascii=False)}
请提供：
1. 体重趋势分析
2. 饮食建议
3. 运动建议
4. 睡眠建议
5. 预估达成目标日期
6. 今日战术指令（一句话激励）
保持赛博朋克风格语气，简洁有力。"""
    try:
        resp = requests.post(
            "https://api.moonshot.cn/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"model": "moonshot-v1-8k", "messages": [{"role": "user", "content": prompt}], "temperature": 0.7},
            timeout=60
        )
        data = resp.json()
        if 'choices' not in data:
            return jsonify({"error": "API 返回异常: " + str(data.get('error', 'unknown'))}), 500
        text = data['choices'][0]['message']['content']
        return jsonify({"result": text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze_preview', methods=['GET'])
def analyze_preview():
    cfg = get_config()
    conn = get_db()
    c = conn.cursor()
    today = datetime.date.today()
    start = (today - datetime.timedelta(days=14)).isoformat()
    c.execute("SELECT * FROM weights WHERE date >= ? ORDER BY date", (start,))
    weights = [dict(r) for r in c.fetchall()]
    c.execute("SELECT * FROM diet WHERE date >= ? ORDER BY date", (start,))
    diets = [dict(r) for r in c.fetchall()]
    c.execute("SELECT * FROM exercises WHERE date >= ? ORDER BY date", (start,))
    exs = [dict(r) for r in c.fetchall()]
    c.execute("SELECT * FROM sleep WHERE date >= ? ORDER BY date", (start,))
    sleeps = [dict(r) for r in c.fetchall()]
    conn.close()
    full_data = {
        "nickname": cfg.get('nickname', '指挥官'),
        "height": cfg.get('height', '171'),
        "initial_weight": cfg.get('initial_weight', '88.5'),
        "target_weight": cfg.get('target_weight', '72.5'),
        "target_date": cfg.get('target_date', '2026-08-01'),
        "weights": weights,
        "diet": diets,
        "exercises": exs,
        "sleep": sleeps
    }
    return jsonify({
        "prompt": "[PROMPT PREVIEW] 赛博朋克健身教练分析请求",
        "data": full_data
    })

@app.route('/api/export', methods=['GET'])
def export_data():
    conn = get_db()
    c = conn.cursor()
    result = {}
    for table in ['weights', 'diet', 'exercises', 'sleep', 'photos', 'pain', 'checkins', 'custom_foods', 'custom_exercises']:
        c.execute(f"SELECT * FROM {table}")
        rows = [dict(r) for r in c.fetchall()]
        result[table] = rows
    conn.close()
    cfg = get_config()
    result['_config'] = cfg
    return Response(
        json.dumps(result, ensure_ascii=False, indent=2),
        mimetype='application/json',
        headers={'Content-Disposition': f'attachment; filename=cyber-fit-backup-{datetime.date.today()}.json'}
    )

@app.route('/api/import', methods=['POST'])
def import_data():
    data = request.json
    conn = get_db()
    for table in ['weights', 'diet', 'exercises', 'sleep', 'photos', 'pain', 'checkins', 'custom_foods', 'custom_exercises']:
        conn.execute(f"DELETE FROM {table}")
        if table in data:
            for row in data[table]:
                cols = [k for k in row.keys() if k != 'id']
                if not cols:
                    continue
                vals = [row[k] for k in cols]
                placeholders = ','.join('?' * len(cols))
                conn.execute(f"INSERT INTO {table} ({','.join(cols)}) VALUES ({placeholders})", vals)
    conn.commit()
    conn.close()
    if '_config' in data:
        save_config(data['_config'])
    return jsonify({"ok": True})

@app.route('/api/clear', methods=['POST'])
def clear_all():
    conn = get_db()
    for table in ['weights', 'diet', 'exercises', 'sleep', 'photos', 'pain', 'checkins', 'custom_foods', 'custom_exercises']:
        conn.execute(f"DELETE FROM {table}")
    conn.commit()
    conn.close()
    save_config(DEFAULT_SETTINGS)
    init_defaults()
    return jsonify({"ok": True})

@app.route('/api/dashboard', methods=['GET'])
def dashboard():
    today = datetime.date.today().isoformat()
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM weights ORDER BY date DESC LIMIT 1")
    row = c.fetchone()
    latest_weight = dict(row) if row else None
    c.execute("SELECT SUM(calories) as total FROM diet WHERE date=?", (today,))
    intake = c.fetchone()['total'] or 0
    c.execute("SELECT SUM(calories) as total FROM exercises WHERE date=?", (today,))
    burn = c.fetchone()['total'] or 0
    c.execute("SELECT date FROM checkins ORDER BY date DESC")
    checkins = [r['date'] for r in c.fetchall()]
    streak = 0
    if checkins:
        dates = sorted(set(checkins), reverse=True)
        cur_date = datetime.date.today()
        for d_str in dates:
            d = datetime.date.fromisoformat(d_str)
            if d == cur_date:
                streak += 1
                cur_date -= datetime.timedelta(days=1)
            elif d < cur_date:
                break
    start = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    c.execute("SELECT date, weight FROM weights WHERE date >= ? ORDER BY date", (start,))
    weight_trend = [{"date": r['date'], "weight": r['weight']} for r in c.fetchall()]
    c.execute("SELECT body_part, level FROM pain WHERE date=?", (today,))
    pain_today = {r['body_part']: r['level'] for r in c.fetchall()}
    conn.close()
    return jsonify({
        "latest_weight": latest_weight,
        "today_intake": round(intake, 1),
        "today_burn": round(burn, 1),
        "streak": streak,
        "checkins": checkins,
        "weight_trend": weight_trend,
        "pain_today": pain_today
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
