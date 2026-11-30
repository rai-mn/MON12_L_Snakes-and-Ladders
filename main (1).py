import tkinter as tk
from tkinter import messagebox
import random

def init_game_data():
    # 玩家資料：[目前位置, 棋子顏色]
    players = {
        "玩家1 (紅)": {"pos": 0, "color": "#E74C3C"},
        "玩家2 (藍)": {"pos": 0, "color": "#3498DB"},
        "玩家3 (綠)": {"pos": 0, "color": "#2ECC71"},
        "玩家4 (黃)": {"pos": 0, "color": "#F1C40F"}
    }
    
    # 梯子（底部 -> 頂部）
    ladders = {3: 22, 5: 8, 11: 26, 20: 29, 27: 56, 36: 44, 51: 67, 71: 92}
    
    # 蛇（頭部 -> 尾巴）
    snakes = {17: 4, 19: 7, 21: 9, 43: 34, 54: 31, 62: 18, 87: 24, 98: 79}
    
    return players, ladders, snakes

def get_cell_center(cell_num, cell_size=60):
    if cell_num <= 0:
        return (20, 10 * cell_size + 20) # 尚未進入棋盤的起點準備區
    
    index = cell_num - 1
    row = index // 10          # 第幾列（0 為最下面那列，9 為最上面）
    col = index % 10           # 該列的第幾格
    
    # 奇數列（第 2, 4, 6... 排）由右往左排列
    if row % 2 == 1:
        col = 9 - col
        
    x = col * cell_size + cell_size // 2
    y = (9 - row) * cell_size + cell_size // 2
    return (x, y)

def draw_board(canvas, ladders, snakes, cell_size=60):
    # 1. 畫 100 個格子與編號
    for num in range(1, 101):
        cx, cy = get_cell_center(num, cell_size)
        x1, y1 = cx - cell_size // 2, cy - cell_size // 2
        x2, y2 = cx + cell_size // 2, cy + cell_size // 2
        
        # 交錯底色讓棋盤更清晰
        bg_color = "#F9F9F9" if num % 2 == 0 else "#EBF5FB"
        if num == 100:
            bg_color = "#FADBD8" # 終點特別標色
            
        canvas.create_rectangle(x1, y1, x2, y2, fill=bg_color, outline="#BDC3C7")
        canvas.create_text(x1 + 15, y1 + 12, text=str(num), font=("Arial", 9, "bold"), fill="#555555")

    # 2. 畫梯子（綠色實線）
    for start, end in ladders.items():
        x1, y1 = get_cell_center(start, cell_size)
        x2, y2 = get_cell_center(end, cell_size)
        canvas.create_line(x1, y1, x2, y2, fill="#27AE60", width=5, arrow=tk.LAST)

    # 3. 畫蛇（紅色虛線，箭頭指向蛇尾）
    for head, tail in snakes.items():
        x1, y1 = get_cell_center(head, cell_size)
        x2, y2 = get_cell_center(tail, cell_size)
        canvas.create_line(x1, y1, x2, y2, fill="#C0392B", width=4, dash=(6, 4), arrow=tk.LAST)
def update_pieces(canvas, players, cell_size=60):
    canvas.delete("piece") # 清除舊棋子
    
    # 4 位玩家的微調偏移量，避免重疊在同一格時被蓋住
    offsets = [(-12, -12), (12, -12), (-12, 12), (12, 12)]
    
    for idx, (name, info) in enumerate(players.items()):
        pos = info["pos"]
        color = info["color"]
        
        if pos == 0:
            # 尚未出發時排在畫布最下方外面
            cx, cy = 40 + idx * 140, 10 * cell_size + 25
        else:
            base_x, base_y = get_cell_center(pos, cell_size)
            ox, oy = offsets[idx]
            cx, cy = base_x + ox, base_y + oy
            
        r = 10 # 棋子半徑
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline="black", width=2, tags="piece")
def roll_dice():
    return random.randint(1, 6)

def calculate_next_position(current_pos, dice, ladders, snakes):
    new_pos = current_pos + dice
    event_msg = ""
    
    # 超過 100 停在原地
    if new_pos > 100:
        return current_pos, f"點數 {dice} 超過 100，停留在第 {current_pos} 格！"
    
    # 檢查梯子與蛇
    if new_pos in ladders:
        target = ladders[new_pos]
        event_msg = f"踩到梯子！從 {new_pos} 爬升到 {target}！"
        return target, event_msg
    elif new_pos in snakes:
        target = snakes[new_pos]
        event_msg = f"遇到蛇頭！從 {new_pos} 滑落到 {target}..."
        return target, event_msg
        
    return new_pos, f"前進到第 {new_pos} 格。"

def check_win(pos):
    return pos == 100

def main():
    root = tk.Tk()
    root.title("貪吃蛇大冒險 - 4人線上蛇棋")
    root.resizable(False, False)
    
    players, ladders, snakes = init_game_data()
    player_names = list(players.keys())
    game_state = {"turn_idx": 0} # 記錄目前輪到第幾位玩家
    
    # 建立棋盤畫布（600x600 棋盤 + 下方 50 像素起點區）
    canvas = tk.Canvas(root, width=600, height=650, bg="white")
    canvas.pack(padx=10, pady=10)
    
    draw_board(canvas, ladders, snakes)
    update_pieces(canvas, players)
    
    # 狀態顯示文字
    status_var = tk.StringVar(value=f"遊戲開始！輪到【{player_names[0]}】擲骰子")
    status_label = tk.Label(root, textvariable=status_var, font=("微軟正黑體", 12, "bold"), fg="#2C3E50")
    status_label.pack(pady=5)
    
    # 按鈕點擊觸發的回合函式
    def on_roll_click():
        idx = game_state["turn_idx"]
        current_player = player_names[idx]
        current_pos = players[current_player]["pos"]
        
        dice = roll_dice()
        final_pos, msg = calculate_next_position(current_pos, dice, ladders, snakes)
        players[current_player]["pos"] = final_pos
        
        # 更新畫面棋子
        update_pieces(canvas, players)
        
        # 判斷是否獲勝
        if check_win(final_pos):
            status_var.set(f"🎉 恭喜【{current_player}】抵達第 100 格獲勝！")
            roll_btn.config(state=tk.DISABLED)
            messagebox.showinfo("遊戲結束", f"恭喜【{current_player}】獲得第一名！")
            return
            
        # 切換到下一位玩家
        next_idx = (idx + 1) % 4
        game_state["turn_idx"] = next_idx
        next_player = player_names[next_idx]
        status_var.set(f"【{current_player}】擲出 {dice} 點：{msg}\n下一位輪到：【{next_player}】")

    # 擲骰子按鈕
    roll_btn = tk.Button(root, text="🎲 擲骰子", font=("微軟正黑體", 14, "bold"),
                         bg="#3498DB", fg="white", width=15, command=on_roll_click)
    roll_btn.pack(pady=10)
    
    root.mainloop()

if __name__ == "__main__":
    main()
