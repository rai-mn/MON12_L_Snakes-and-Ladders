import random
from flask import Flask, render_template_string, request

app = Flask(__name__)

def init_game_data():
    players = {
        "玩家1（綠蛇）": {"pos": 0},
        "玩家2（粉紅蛇）": {"pos": 0},
        "玩家3（紫蛇）": {"pos": 0},
        "玩家4（藍蛇）": {"pos": 0},
    }
    # 梯子（底部 -> 頂部，往上爬）
    ladders = {
        3: 22,
        24: 44,
        34: 53,
        73: 89,
    }
    # 蛇（頭部 -> 尾巴，向下滑）
    snakes = {
        25: 5,
        32: 13,
        58: 42,
        84: 63,
        87: 67,
    }
    return players, ladders, snakes

players, ladders, snakes = init_game_data()
turn_index = 0
last_message = "遊戲開始！請擲骰子。"
winner = None

HTML_TEMPLATE = """
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <title>蛇梯棋 Snakes and Ladders</title>
  <style>
    body { font-family: sans-serif; max-width: 720px; margin: 30px auto; padding: 0 16px; }
    .board-img { max-width: 100%; border-radius: 8px; margin: 16px 0; }
    .board { display: grid; grid-template-columns: repeat(10, 1fr); gap: 4px; margin: 20px 0; }
    .cell { border: 1px solid #ccc; padding: 6px; min-height: 52px; font-size: 12px; background: #fafafa; }
    .ladder { background: #e8f5e9; }
    .snake { background: #ffebee; }
    .players { margin: 12px 0; }
    .players li { margin-bottom: 8px; list-style: none; }
    .token { width: 32px; height: 32px; object-fit: contain; vertical-align: middle; margin-right: 6px; }
    button { padding: 10px 18px; font-size: 16px; cursor: pointer; }
  </style>
</head>
<body>
  <h1>蛇梯棋 Snakes and Ladders</h1>
  <p><strong>狀態：</strong>{{ message }}</p>

  <form method="post" action="/roll" style="display:inline;">
    <button type="submit" {% if winner %}disabled{% endif %}>擲骰子</button>
  </form>
  <form method="post" action="/reset" style="display:inline; margin-left: 8px;">
    <button type="submit">重新開始</button>
  </form>

  <!-- 棋盤圖片 -->
  <div>
    <img src="{{ url_for('static', filename='<img src="{{ url_for('static', filename='IMG_0590.jpeg') }}" alt="蛇梯棋棋盤" class="board-img">') }}" alt="蛇梯棋棋盤" class="board-img">
  </div>

  <!-- 玩家位置與棋子圖片 -->
  <div class="players">
    <h3>玩家位置</h3>
    <ul style="padding-left: 0;">
      <li>
        <img src="{{ url_for('static', filename='file_0000000002b08211ab60bf010420d14c.png') }}" alt="玩家1棋子" class="token">
        玩家1（綠蛇）：第 <strong>{{ players["玩家1（綠蛇）"]["pos"] }}</strong> 格
      </li>
      <li>
        <img src="{{ url_for('static', filename='file_0000000027e08209b19fa70e3c7696f9.png') }}" alt="玩家2棋子" class="token">
        玩家2（粉紅蛇）：第 <strong>{{ players["玩家2（粉紅蛇）"]["pos"] }}</strong> 格
      </li>
      <li>
        <img src="{{ url_for('static', filename='file_00000000363482118a2ee446c6d22f99.png') }}" alt="玩家3棋子" class="token">
        玩家3（紫蛇）：第 <strong>{{ players["玩家3（紫蛇）"]["pos"] }}</strong> 格
      </li>
      <li>
        <img src="{{ url_for('static', filename='file_00000000ca2882099888ef678538f7f9.png') }}" alt="玩家4棋子" class="token">
        玩家4（藍蛇）：第 <strong>{{ players["玩家4（藍蛇）"]["pos"] }}</strong> 格
      </li>
    </ul>
  </div>

  <div class="board">
    {% for n in range(100, 0, -1) %}
      <div class="cell {% if n in ladders %}ladder{% elif n in snakes %}snake{% endif %}">
        <div><strong>{{ n }}</strong></div>
        {% if n in ladders %}<div>梯→{{ ladders[n] }}</div>{% endif %}
        {% if n in snakes %}<div>蛇→{{ snakes[n] }}</div>{% endif %}
        {% for name, info in players.items() %}
          {% if info.pos == n %}
            <div>• {{ name }}</div>
          {% endif %}
        {% endfor %}
      </div>
    {% endfor %}
  </div>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    return render_template_string(
        HTML_TEMPLATE,
        players=players,
        ladders=ladders,
        snakes=snakes,
        message=last_message,
        winner=winner,
    )

@app.route("/roll", methods=["POST"])
def roll():
    global turn_index, last_message, winner
    if winner:
        return index()

    player_names = list(players.keys())
    current_player = player_names[turn_index % len(player_names)]
    dice = random.randint(1, 6)
    pos = players[current_player]["pos"] + dice

    if pos > 100:
        pos = players[current_player]["pos"]
        msg = f"{current_player} 擲出 {dice} 點，超過 100 格，停留在第 {pos} 格。"
    else:
        msg = f"{current_player} 擲出 {dice} 點，走到第 {pos} 格"
        if pos in ladders:
            pos = ladders[pos]
            msg += f"，踩到梯子爬到第 {pos} 格！"
        elif pos in snakes:
            pos = snakes[pos]
            msg += f"，遇到蛇滑到第 {pos} 格！"
        else:
            msg += "。"

    players[current_player]["pos"] = pos
    last_message = msg

    if pos == 100:
        winner = current_player
        last_message += f" 🎉 {current_player} 獲勝！"
    else:
        turn_index += 1

    return index()

@app.route("/reset", methods=["POST"])
def reset():
    global players, ladders, snakes, turn_index, last_message, winner
    players, ladders, snakes = init_game_data()
    turn_index = 0
    winner = None
    last_message = "已重新開始！請擲骰子。"
    return index()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
