import pygame
import sys
import math
import os
import random
from collections import deque

try:
    import pygame.gfxdraw

    HAS_GFXDRAW = True
except ImportError:
    HAS_GFXDRAW = False
    print("提示：安装 pygame-gfxdraw 可以获得更平滑的抗锯齿效果：pip install pygame-gfxdraw")

# 初始化
pygame.init()
pygame.display.set_caption("Eat dor · 高清版")

# 常量
COLS, ROWS = 16, 16
TILE = 30
WIDTH, HEIGHT = COLS * TILE, ROWS * TILE
UI_HEIGHT = 80
FPS = 60

# 颜色 (更高级的赛博配色)
BG_COLOR = (14, 20, 30)  # 深邃夜空
WALL_COLOR = (35, 55, 85)  # 幽蓝墙壁
WALL_HIGHLIGHT = (55, 85, 125)  # 墙壁高光
BEAN_COLOR = (255, 220, 100)  # 黄金豆子
EXIT_COLOR = (64, 224, 128)  # 翠绿出口
TEXT_COLOR = (240, 230, 180)  # 暖色文字
HEART_COLOR = (255, 99, 132)  # 樱花红心
STAR_COLOR = (255, 215, 0)  # 亮金黄色
WHITE = (255, 255, 255)
GRAY = (120, 120, 140)
PLAYER_COLOR = (255, 230, 120)  # 暖黄吃豆人

# 全连通迷宫
BASE_MAZE = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 2, 1],
    [1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
]


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT + UI_HEIGHT))
        self.clock = pygame.time.Clock()

        # 加载字体
        font_dir = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
        simhei_path = os.path.join(font_dir, 'simhei.ttf')
        emoji_path = os.path.join(font_dir, 'seguiemj.ttf')
        title_font_path = os.path.join(font_dir, 'msyhbd.ttc')

        if not os.path.exists(simhei_path):
            simhei_path = os.path.join(font_dir, 'msyh.ttc')
        if not os.path.exists(title_font_path):
            title_font_path = simhei_path

        # 加载中文字体和 Emoji
        if os.path.exists(simhei_path):
            self.font = pygame.font.Font(simhei_path, 22)
            self.big_font = pygame.font.Font(simhei_path, 36)
            self.small_font = pygame.font.Font(simhei_path, 18)
        else:
            self.font = pygame.font.Font(None, 24)
            self.big_font = pygame.font.Font(None, 36)
            self.small_font = pygame.font.Font(None, 18)

        if os.path.exists(emoji_path):
            self.emoji_font = pygame.font.Font(emoji_path, 28)
            self.emoji_font_big = pygame.font.Font(emoji_path, 40)
        else:
            self.emoji_font = self.font
            self.emoji_font_big = self.big_font

        if os.path.exists(title_font_path):
            self.title_font = pygame.font.Font(title_font_path, 56)
        else:
            self.title_font = pygame.font.Font(None, 56)

        # 全局数据
        self.total_points = 0
        self.unlocked_skins = ["默认"]
        self.current_skin = "默认"
        self.difficulty = "简单"

        self.skins_data = [
            {"name": "默认", "cost": 0, "emoji": "😄"},
            {"name": "酷", "cost": 50, "emoji": "😎"},
            {"name": "邪恶", "cost": 100, "emoji": "😈"},
            {"name": "思考", "cost": 150, "emoji": "🤔"},
            {"name": "狂笑", "cost": 200, "emoji": "🤣"},
            {"name": "墨镜", "cost": 250, "emoji": "😏"},
            {"name": "困倦", "cost": 300, "emoji": "🥱"}
        ]

        self.state = "main"
        self.show_difficulty_popup = False
        self.reset_game()

    def reset_game(self):
        self.maze = [row[:] for row in BASE_MAZE]
        self.player_x, self.player_y = 1, 1
        self.black_x, self.black_y = 14, 14
        self.score = 0
        self.lives = 3
        self.stars = 0
        self.active = True
        self.win = False
        self.dead = False
        self.toast_msg = ""
        self.toast_timer = 0

        self.black_bean_counter = 0
        self.black_bean_speed = 2 if self.difficulty == "简单" else 1

        if self.maze[self.player_y][self.player_x] == 0:
            self.maze[self.player_y][self.player_x] = 3
        if self.maze[self.black_y][self.black_x] == 0:
            self.maze[self.black_y][self.black_x] = 3

    def count_beans(self):
        return sum(row.count(0) for row in self.maze)

    def can_move(self, x, y):
        return 0 <= x < COLS and 0 <= y < ROWS and self.maze[y][x] != 1

    def show_toast(self, text, duration=90):
        self.toast_msg = text
        self.toast_timer = duration

    # ---------------- 混合文字渲染 ----------------
    def draw_mixed_text(self, text, ch_font, emoji_font, color, center_x, center_y):
        parts = []
        current_type = None
        current_str = ""

        for ch in text:
            is_emoji = ord(ch) > 0xFFFF
            ch_type = "emoji" if is_emoji else "text"

            if current_type is None:
                current_type = ch_type
            if ch_type == current_type:
                current_str += ch
            else:
                parts.append((current_type, current_str))
                current_type = ch_type
                current_str = ch
        if current_str:
            parts.append((current_type, current_str))

        surfaces = []
        total_width = 0
        max_height = 0
        for part_type, part_str in parts:
            font = emoji_font if part_type == "emoji" else ch_font
            surf = font.render(part_str, True, color)
            surfaces.append(surf)
            total_width += surf.get_width()
            max_height = max(max_height, surf.get_height())

        start_x = center_x - total_width // 2
        start_y = center_y - max_height // 2
        current_x = start_x

        for surf in surfaces:
            blit_y = start_y + (max_height - surf.get_height())
            self.screen.blit(surf, (current_x, blit_y))
            current_x += surf.get_width()

    # ---------------- 逻辑更新 ----------------
    def move_player(self, dx, dy):
        if not self.active: return
        nx, ny = self.player_x + dx, self.player_y + dy
        if not self.can_move(nx, ny): return
        self.player_x, self.player_y = nx, ny

        if self.maze[ny][nx] == 0:
            self.maze[ny][nx] = 3
            self.score += 1
            self.total_points += 1

        if self.maze[ny][nx] == 2 and not self.win:
            self.win = True
            self.active = False
            self.check_end_game(win=True)

        self.check_collision()
        if self.active:
            self.black_bean_counter += 1
            if self.black_bean_counter >= self.black_bean_speed:
                self.move_black_bean()
                self.black_bean_counter = 0
            self.check_collision()

    def move_black_bean(self):
        if not self.active or self.win or self.dead: return
        start = (self.black_x, self.black_y)
        target = (self.player_x, self.player_y)
        if start == target: return

        queue = deque([(start, [])])
        visited = set([start])
        path = []

        while queue:
            (cx, cy), current_path = queue.popleft()
            if (cx, cy) == target:
                path = current_path
                break
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx, ny = cx + dx, cy + dy
                if self.can_move(nx, ny) and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append(((nx, ny), current_path + [(nx, ny)]))

        if path:
            self.black_x, self.black_y = path[0]

    def check_collision(self):
        if not self.active or self.win or self.dead: return
        if self.player_x == self.black_x and self.player_y == self.black_y:
            self.lives -= 1
            if self.lives <= 0:
                self.lives = 0
                self.dead = True
                self.active = False
                self.check_end_game(win=False)
            else:
                corners = [(1, 1), (14, 1), (1, 14), (14, 14)]
                best_pos = (14, 14)
                best_dist = -1
                for cx, cy in corners:
                    if self.maze[cy][cx] != 1:
                        dist = abs(cx - self.player_x) + abs(cy - self.player_y)
                        if dist > best_dist:
                            best_dist = dist
                            best_pos = (cx, cy)
                self.black_x, self.black_y = best_pos
                if self.maze[self.black_y][self.black_x] == 0:
                    self.maze[self.black_y][self.black_x] = 3
                self.show_toast("被咬了一口！")

    def check_end_game(self, win):
        if not win:
            self.stars = 0
        else:
            remaining = self.count_beans()
            if remaining == 0:
                if self.lives == 3:
                    self.stars = 3
                else:
                    self.stars = 2
            else:
                if self.lives == 3:
                    self.stars = 2
                else:
                    self.stars = 1
        self.state = "result"

    # ---------------- 绘制方法（全面抗锯齿与美化） ----------------
    def draw_heart(self, x, y, filled=True):
        color = HEART_COLOR if filled else (60, 60, 70)
        # 使用多边形画平滑的心
        points = [
            (x + 7, y + 12), (x, y + 5), (x, y + 1), (x + 4, y),
            (x + 7, y + 3), (x + 10, y), (x + 14, y + 1), (x + 14, y + 5)
        ]
        if HAS_GFXDRAW:
            pygame.gfxdraw.aapolygon(self.screen, points, color)
            pygame.gfxdraw.filled_polygon(self.screen, points, color)
        else:
            pygame.draw.polygon(self.screen, color, points)

    def draw_star(self, x, y, filled=True):
        color = STAR_COLOR if filled else (60, 60, 70)
        points = []
        for i in range(10):
            angle = math.pi / 2 + i * math.pi / 5
            r = 14 if i % 2 == 0 else 6
            points.append((x + r * math.cos(angle), y - r * math.sin(angle)))

        if HAS_GFXDRAW:
            pygame.gfxdraw.aapolygon(self.screen, points, color)
            pygame.gfxdraw.filled_polygon(self.screen, points, color)
        else:
            pygame.draw.polygon(self.screen, color, points)

    def draw_maze(self):
        for y in range(ROWS):
            for x in range(COLS):
                px, py = int(x * TILE), int(y * TILE)
                cell = self.maze[y][x]

                if cell == 1:
                    # 绘制立体墙壁（带渐变阴影）
                    pygame.draw.rect(self.screen, (20, 30, 45), (px, py, TILE, TILE))
                    pygame.draw.rect(self.screen, WALL_COLOR, (px + 1, py + 1, TILE - 2, TILE - 2))
                    # 增加右上角高光，制造 2.5D 立体感
                    pygame.draw.line(self.screen, WALL_HIGHLIGHT, (px + 2, py + 2), (px + TILE - 4, py + 2), 2)
                    pygame.draw.line(self.screen, WALL_HIGHLIGHT, (px + 2, py + 2), (px + 2, py + TILE - 4), 2)

                elif cell == 0:
                    # 绘制发光豆子（外圈半透明光晕 + 内核）
                    center = (px + TILE // 2, py + TILE // 2)
                    # 光晕
                    s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
                    pygame.draw.circle(s, (*BEAN_COLOR, 40), (TILE // 2, TILE // 2), 8)
                    self.screen.blit(s, (px, py))
                    # 豆子本体
                    if HAS_GFXDRAW:
                        pygame.gfxdraw.aacircle(self.screen, center[0], center[1], 5, BEAN_COLOR)
                        pygame.gfxdraw.filled_circle(self.screen, center[0], center[1], 5, BEAN_COLOR)
                    else:
                        pygame.draw.circle(self.screen, BEAN_COLOR, center, 5)

                elif cell == 2:
                    # 绘制出口
                    pygame.draw.rect(self.screen, (20, 30, 45), (px + 2, py + 2, TILE - 4, TILE - 4), border_radius=6)
                    pygame.draw.rect(self.screen, EXIT_COLOR, (px + 3, py + 3, TILE - 6, TILE - 6), border_radius=6)
                    exit_text = self.small_font.render("门", True, (20, 40, 30))
                    text_rect = exit_text.get_rect(center=(px + TILE // 2, py + TILE // 2))
                    self.screen.blit(exit_text, text_rect)

    def draw_player(self):
        px = self.player_x * TILE + TILE // 2
        py = self.player_y * TILE + TILE // 2

        # 绘制阴影和光晕
        s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        pygame.draw.circle(s, (*PLAYER_COLOR, 60), (TILE // 2, TILE // 2), 15)
        self.screen.blit(s, (self.player_x * TILE, self.player_y * TILE))

        # 身体本体（抗锯齿）
        if HAS_GFXDRAW:
            pygame.gfxdraw.aacircle(self.screen, px, py, 12, PLAYER_COLOR)
            pygame.gfxdraw.filled_circle(self.screen, px, py, 12, PLAYER_COLOR)
        else:
            pygame.draw.circle(self.screen, PLAYER_COLOR, (px, py), 12)

        # Emoji 渲染
        emoji_char = "😄"
        for skin in self.skins_data:
            if skin["name"] == self.current_skin:
                emoji_char = skin["emoji"]
                break
        text_surf = self.emoji_font.render(emoji_char, True, WHITE)
        text_rect = text_surf.get_rect(center=(px, py))
        self.screen.blit(text_surf, text_rect)

    def draw_black_bean(self):
        bx = self.black_x * TILE + TILE // 2
        by = self.black_y * TILE + TILE // 2

        # 黑豆红色光晕
        s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        pygame.draw.circle(s, (255, 0, 0, 50), (TILE // 2, TILE // 2), 16)
        self.screen.blit(s, (self.black_x * TILE, self.black_y * TILE))

        # 黑豆本体
        if HAS_GFXDRAW:
            pygame.gfxdraw.aacircle(self.screen, bx, by, 13, (20, 20, 20))
            pygame.gfxdraw.filled_circle(self.screen, bx, by, 13, (20, 20, 20))
        else:
            pygame.draw.circle(self.screen, (20, 20, 20), (bx, by), 13)

        # 眼睛和眉毛
        pygame.draw.circle(self.screen, (255, 59, 59), (bx - 4, by - 3), 4)
        pygame.draw.circle(self.screen, (255, 59, 59), (bx + 4, by - 3), 4)
        pygame.draw.circle(self.screen, (0, 0, 0), (bx - 4, by - 3), 2)
        pygame.draw.circle(self.screen, (0, 0, 0), (bx + 4, by - 3), 2)
        pygame.draw.line(self.screen, (255, 59, 59), (bx - 9, by - 9), (bx - 2, by - 6), 2)
        pygame.draw.line(self.screen, (255, 59, 59), (bx + 9, by - 9), (bx + 2, by - 6), 2)

    def draw_game_ui(self):
        # 绘制磨砂玻璃质感的 UI 背景板
        ui_surface = pygame.Surface((WIDTH, UI_HEIGHT))
        ui_surface.set_alpha(220)
        ui_surface.fill((20, 30, 45))
        self.screen.blit(ui_surface, (0, HEIGHT))
        pygame.draw.line(self.screen, (40, 60, 90), (0, HEIGHT), (WIDTH, HEIGHT), 2)

        ui_y = HEIGHT + 20
        # 1. 得分
        score_text = self.font.render(f"SCORE: {self.score}", True, TEXT_COLOR)
        self.screen.blit(score_text, (20, ui_y))

        # 2. 血量（红心）
        for i in range(3):
            self.draw_heart(150 + i * 30, ui_y, i < self.lives)

        # 3. 积分（移到右侧合适的位置）
        info_text1 = self.font.render(f"积分: {self.total_points}", True, (150, 180, 220))
        self.screen.blit(info_text1, (260, ui_y))

        # 4. 难度（紧跟在积分后面，拉开间距，去掉预览后这里空间很足）
        info_text2 = self.font.render(f"难度: {self.difficulty}", True, (150, 180, 220))
        self.screen.blit(info_text2, (350, ui_y))

        # 5. 底部操作提示
        hint_text = self.small_font.render("WASD/方向键:移动 | R:重来 | ESC:退出", True, GRAY)
        self.screen.blit(hint_text, (20, ui_y + 35))

    def draw_toast(self):
        if self.toast_timer > 0:
            text_surf = self.big_font.render(self.toast_msg, True, WHITE)
            text_rect = text_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2))

            # 绘制带透明度的悬浮提示框
            bg_surf = pygame.Surface((text_rect.width + 40, text_rect.height + 30), pygame.SRCALPHA)
            pygame.draw.rect(bg_surf, (0, 0, 0, 180), bg_surf.get_rect(), border_radius=10)
            pygame.draw.rect(bg_surf, (255, 100, 100, 200), bg_surf.get_rect(), 2, border_radius=10)

            self.screen.blit(bg_surf, (text_rect.x - 20, text_rect.y - 15))
            self.screen.blit(text_surf, text_rect)

    # ---------------- 界面渲染 ----------------
    def draw_main_menu(self):
        self.screen.fill(BG_COLOR)

        # 标题阴影
        title_surf = self.title_font.render("Eat dor", True, TEXT_COLOR)
        title_shadow = self.title_font.render("Eat dor", True, (0, 0, 0))
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 100))

        self.screen.blit(title_shadow, (title_rect.x + 4, title_rect.y + 4))
        self.screen.blit(title_surf, title_rect)

        self.btn_start = pygame.Rect(WIDTH // 2 - 100, 200, 200, 60)
        self.btn_shop = pygame.Rect(WIDTH // 2 - 100, 280, 200, 60)
        self.btn_diff = pygame.Rect(WIDTH // 2 - 100, 360, 200, 60)

        # 绘制按钮底框与高亮
        for btn, txt in [(self.btn_start, "开始游戏"), (self.btn_shop, "皮肤商城"),
                         (self.btn_diff, f"难度: {self.difficulty}")]:
            pygame.draw.rect(self.screen, (30, 45, 65), btn, border_radius=15)
            pygame.draw.rect(self.screen, (60, 90, 130), btn, 2, border_radius=15)

            color = STAR_COLOR if "难度" in txt else WHITE
            text_surf = self.font.render(txt, True, color)
            self.screen.blit(text_surf, text_surf.get_rect(center=btn.center))

        pts_txt = self.small_font.render(f"我的总积分: {self.total_points}", True, STAR_COLOR)
        self.screen.blit(pts_txt, pts_txt.get_rect(center=(WIDTH // 2, 450)))

        if self.show_difficulty_popup:
            s = pygame.Surface((WIDTH, HEIGHT + UI_HEIGHT))
            s.set_alpha(180)
            s.fill((0, 0, 0))
            self.screen.blit(s, (0, 0))

            popup_rect = pygame.Rect(WIDTH // 2 - 160, HEIGHT // 2 - 80, 320, 160)
            pygame.draw.rect(self.screen, (30, 45, 65), popup_rect, border_radius=15)
            pygame.draw.rect(self.screen, STAR_COLOR, popup_rect, 3, border_radius=15)

            self.draw_mixed_text("选择困难模式？有种👉🫡", self.font, self.emoji_font, TEXT_COLOR, WIDTH // 2,
                                 HEIGHT // 2 - 30)

            self.btn_popup_yes = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 20, 90, 40)
            self.btn_popup_no = pygame.Rect(WIDTH // 2 + 10, HEIGHT // 2 + 20, 90, 40)

            pygame.draw.rect(self.screen, (40, 200, 100), self.btn_popup_yes, border_radius=10)
            pygame.draw.rect(self.screen, (200, 60, 60), self.btn_popup_no, border_radius=10)

            yes_txt = self.font.render("确定", True, WHITE)
            no_txt = self.font.render("取消", True, WHITE)

            self.screen.blit(yes_txt, yes_txt.get_rect(center=self.btn_popup_yes.center))
            self.screen.blit(no_txt, no_txt.get_rect(center=self.btn_popup_no.center))

    def draw_shop(self):
        self.screen.fill(BG_COLOR)
        title = self.big_font.render("皮肤商城", True, TEXT_COLOR)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 50)))

        pts_txt = self.font.render(f"可用积分: {self.total_points}", True, STAR_COLOR)
        self.screen.blit(pts_txt, (20, 20))

        self.shop_buttons = []
        for i, skin in enumerate(self.skins_data):
            col = i % 2
            row = i // 2
            x = 20 + col * 220
            y = 90 + row * 100
            rect = pygame.Rect(x, y, 200, 85)

            # 卡片背景
            pygame.draw.rect(self.screen, (25, 35, 50), rect, border_radius=10)
            pygame.draw.rect(self.screen, (50, 70, 100), rect, 1, border_radius=10)

            emoji_surf = self.emoji_font_big.render(skin["emoji"], True, WHITE)
            self.screen.blit(emoji_surf, emoji_surf.get_rect(center=(x + 40, y + 42)))

            name_txt = self.font.render(f"{skin['name']}", True, WHITE)
            self.screen.blit(name_txt, (x + 75, y + 15))

            if skin["name"] in self.unlocked_skins:
                if self.current_skin == skin["name"]:
                    status_txt = self.small_font.render("已装备", True, EXIT_COLOR)
                else:
                    status_txt = self.small_font.render("点击装备", True, (150, 180, 220))
            else:
                status_txt = self.small_font.render(f"价格: {skin['cost']} 积分", True, STAR_COLOR)

            self.screen.blit(status_txt, (x + 75, y + 45))
            self.shop_buttons.append((rect, skin))

        self.btn_back = pygame.Rect(WIDTH // 2 - 80, HEIGHT + UI_HEIGHT - 70, 160, 50)
        pygame.draw.rect(self.screen, (30, 45, 65), self.btn_back, border_radius=10)
        pygame.draw.rect(self.screen, (60, 90, 130), self.btn_back, 2, border_radius=10)
        back_txt = self.font.render("返回主界面", True, WHITE)
        self.screen.blit(back_txt, back_txt.get_rect(center=self.btn_back.center))

    def draw_result(self):
        # 绘制带有模糊质感的半透明遮罩
        s = pygame.Surface((WIDTH, HEIGHT + UI_HEIGHT), pygame.SRCALPHA)
        s.fill((10, 15, 25, 230))
        self.screen.blit(s, (0, 0))

        if self.win:
            title = self.big_font.render("游 戏 胜 利", True, EXIT_COLOR)
        else:
            title = self.big_font.render("游 戏 失 败", True, HEART_COLOR)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 150)))

        # 绘制星星评定
        for i in range(3):
            self.draw_star(WIDTH // 2 - 60 + i * 60, 240, i < self.stars)

        if self.win:
            msg = f"本局得分: {self.score}"
        else:
            msg = "很遗憾，你被咬死了，菜就多练..."

        score_txt = self.font.render(msg, True, WHITE)
        self.screen.blit(score_txt, score_txt.get_rect(center=(WIDTH // 2, 320)))

        self.btn_result_back = pygame.Rect(WIDTH // 2 - 100, 400, 200, 60)
        pygame.draw.rect(self.screen, (30, 45, 65), self.btn_result_back, border_radius=15)
        pygame.draw.rect(self.screen, (60, 90, 130), self.btn_result_back, 2, border_radius=15)
        back_txt = self.font.render("返回主界面", True, WHITE)
        self.screen.blit(back_txt, back_txt.get_rect(center=self.btn_result_back.center))

    # ---------------- 主循环 ----------------
    def run(self):
        running = True
        while running:
            mouse_pos = pygame.mouse.get_pos()
            click = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        click = True
                elif event.type == pygame.KEYDOWN:
                    if self.state == "game":
                        if event.key == pygame.K_ESCAPE:
                            self.state = "main"
                        elif event.key == pygame.K_r:
                            self.reset_game()

                    if self.state == "game" and self.active:
                        dx, dy = 0, 0
                        if event.key in (pygame.K_UP, pygame.K_w):
                            dy = -1
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            dy = 1
                        elif event.key in (pygame.K_LEFT, pygame.K_a):
                            dx = -1
                        elif event.key in (pygame.K_RIGHT, pygame.K_d):
                            dx = 1

                        if dx != 0 or dy != 0:
                            self.move_player(dx, dy)

            if click:
                if self.state == "main":
                    if self.show_difficulty_popup:
                        if self.btn_popup_yes.collidepoint(mouse_pos):
                            self.difficulty = "困难"
                            self.show_difficulty_popup = False
                            self.reset_game()
                            self.state = "game"
                        elif self.btn_popup_no.collidepoint(mouse_pos):
                            self.show_difficulty_popup = False
                    else:
                        if self.btn_start.collidepoint(mouse_pos):
                            self.reset_game()
                            self.state = "game"
                        elif self.btn_shop.collidepoint(mouse_pos):
                            self.state = "shop"
                        elif self.btn_diff.collidepoint(mouse_pos):
                            if self.difficulty == "简单":
                                self.show_difficulty_popup = True
                            else:
                                self.difficulty = "简单"

                elif self.state == "shop":
                    if self.btn_back.collidepoint(mouse_pos):
                        self.state = "main"
                    else:
                        for rect, skin in self.shop_buttons:
                            if rect.collidepoint(mouse_pos):
                                if skin["name"] in self.unlocked_skins:
                                    self.current_skin = skin["name"]
                                elif self.total_points >= skin["cost"]:
                                    self.total_points -= skin["cost"]
                                    self.unlocked_skins.append(skin["name"])
                                    self.current_skin = skin["name"]
                                break

                elif self.state == "result":
                    if self.btn_result_back.collidepoint(mouse_pos):
                        self.state = "main"

            if self.toast_timer > 0:
                self.toast_timer -= 1

            self.screen.fill(BG_COLOR)

            if self.state == "main":
                self.draw_main_menu()
            elif self.state == "shop":
                self.draw_shop()
            elif self.state in ("game", "result"):
                self.draw_maze()
                self.draw_player()
                self.draw_black_bean()
                self.draw_game_ui()
                self.draw_toast()
                if self.state == "result":
                    self.draw_result()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()