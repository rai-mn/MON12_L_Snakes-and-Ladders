import random
from flask import Flask, render_template_string

app = Flask(__name__)

def init_game_data():
    players = {
        "玩家1（綠蛇）": {
            "pos": 0,
            "img": "file_0000000027e08209b19fa70e3c7696f9.png",
            "color": "#2ecc71",
        },
        "玩家2（粉紅蛇）": {
            "pos": 0,
            "img": "file_00000000ca2882099888ef678538f7f9.png",
            "color": "#ff6b9d",
        },
        "玩家3（紫蛇）": {
            "pos": 0,
            "img": "file_00000000363482118a2ee446c6d22f99.png",
            "color": "#9b59b6",
        },
        "玩家4（藍蛇）": {
            "pos": 0,
            "img": "file_0000000002b08211ab60bf010420d14c.png",
            "color": "#3498db",
        },
    }
    ladders = {
        3: 22,
        24: 44,
        34: 53,
        73: 89,
    }
    snakes = {
        25: 5,
        32: 13,
        58: 42,
        84: 63,
        87: 67,
    }
    return players, ladders, snakes

def pos_to_xy(pos):
    """將 0~100 格轉成棋盤上的 (left%, top%) 百分比座標"""
    if pos <= 0:
        # 起點前放在左下角外側
        return 4.0, 96.0
    pos = min(pos, 100)
    idx = pos - 1
    row_from_bottom = idx // 10        # 0 是最底列 (1~10)，9 是最頂列 (91~100)
    col_in_row = idx % 10

    # 偶數列由左到右 (0->9)，奇數列由右到左 (9->0)
    if row_from_bottom % 2 == 1:
        col = 9 - col_in_row
    else:
        col = col_in_row

    row_from_top = 9 - row_from_bottom
    left_pct = (col + 0.5) * 10.0
    top_pct = (row_from_top + 0.5) * 10.0
    return left_pct, top_pct

players, ladders, snakes = init_game_data()
turn_index = 0
last_message = "遊戲開始！彩色蛇準備出發，請擲骰子。"
winner = None

HTML_TEMPLATE = """
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <title>蛇梯棋 Snakes and Ladders</title>
  <style>
    body {
      font-family: sans-serif;
      max-width: 760px;
      margin: 24px auto;
      padding: 0 16px;
      background: #14171f;
      color: #f3f4f6;
    }
    .controls {
      margin: 14px 0 18px;
    }
    button {
      padding: 10px 20px;
      font-size: 16px;
      border: none;
      border-radius: 8px;
      cursor: pointer;
      background: #22c55e;
      color: #0b1120;
      font-weight: bold;
    }
    button.secondary {
      background: #334155;
      color: #f8fafc;
      margin-left: 8px;
    }
    button:disabled {
      opacity: 0.45;
      cursor: not-allowed;
    }
    .board-stage {
      position: relative;
      width: 100%;
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }
    .board-img {
      width: 100%;
      height: auto;
      display: block;
    }
    .snake-token {
      position: absolute;
      width: 6.2%;
      height: 6.2%;
      object-fit: contain;
      transform: translate(-50%, -50%);
      transition: left 0.35s ease, top 0.35s ease;
      filter: drop-shadow(0 3px 6px rgba(0, 0, 0, 0.65));
      pointer-events: none;
    }
    /* 同格多隻蛇時稍微錯開一點，避免完全重疊 */
    .snake-token.offset-0 { transform: translate(-65%, -65%); }
    .snake-token.offset-1 { transform: translate(-35%, -65%); }
    .snake-token.offset-2 { transform: translate(-65%, -35%); }
    .snake-token.offset-3 { transform: translate(-35%, -35%); }

    .status-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 16px;
    }
    .player-pill {
      display: flex;
      align-items: center;
      gap: 8px;
      background: #1e2433;
      padding: 8px 12px;
      border-radius: 999px;
      font-size: 14px;
    }
    .player-pill img {
      width: 24px;
      height: 24px;
      object-fit: contain;
    }
  </style>
</head>
<body>
  <h1>蛇梯棋 Snakes and Ladders</h1>
  <p><strong>狀態：</strong>{{ message }}</p>

  <div class="controls">
    <form method="post" action="/roll" style="display:inline;">
      <button type="submit" {% if winner %}disabled{% endif %}>擲骰子</button>
    </form>
    <form method="post" action="/reset" style="display:inline;">
      <button type="submit" class="secondary">重新開始</button>
    </form>
  </div>

  <div class="board-stage">
    <img src="{{ url_for('static', filename='IMG_0590.jpeg') }}" alt="蛇梯棋棋盤" class="board-img">

    {% for p in token_items %}
      <img
        src="{{ url_for('static', filename=p.img) }}"
        alt="{{ p.name }}"
        title="{{ p.name }}：第 {{ p.pos }} 格"
        class="snake-token offset-{{ p.stack_idx }}"
        style="left: {{ p.left }}%; top: {{ p.top }}%;"
      >
    {% endfor %}
  </div>

  <div class="status-bar">
    {% for p in token_items %}
      <div class="player-pill" style="border: 1px solid {{ p.color }};">
        <img src="{{ url_for('static', filename=p.img) }}" alt="{{ p.name }}">
        <span>{{ p.name }}：<strong>第 {{ p.pos }} 格</strong></span>
      </div>
    {% endfor %}
  </div>
</body>
</html>
"""

def build_token_items():
    # 統計同一格有多少隻蛇，讓同格的蛇稍微錯開
    pos_groups = {}
    for name, info in players.items():
        pos_groups.setdefault(info["pos"], []).append(name)

    items = []
    for name, info in players.items():
        pos = info["pos"]
        left, top = pos_to_xy(pos)
        group = pos_groups[pos]
        stack_idx = group.index(name) if len(group) > 1 else 0
        items.append({
            "name": name,
            "pos": pos,
            "img": info["img"],
            "color": info["color"],
            "left": round(left, 2),
            "top": round(top, 2),
            "stack_idx": stack_idx,
        })
    return items

@app.route("/", methods=["GET"])
def index():
    return render_template_string(
        HTML_TEMPLATE,
        token_items=build_token_items(),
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
