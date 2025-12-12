# -*- coding: utf-8 -*-
"""
2D像素射击游戏《静脉注射 2》核心玩法演示
依赖安装：pip install pygame
运行方式：python game_pixel_shooter.py
参数修改：见代码顶部注释
"""

import pygame
import sys
import math
import random

# ====== 可修改参数 ======
PLAYER_SPEED = 3         # 玩家移动速度
BULLET_SPEED = 8         # 子弹速度
BULLET_DAMAGE = 25       # 子弹伤害
RELOAD_TIME = 900        # 换弹时间（毫秒）
MAX_AMMO = 8             # 弹夹容量
ENEMY_HP = 60            # 敌人血量
ENEMY_SPEED = 2          # 敌人移动速度
PIXEL_BRIGHTNESS = 220   # 像素特效亮度（0-255）
SCREEN_SIZE = (640, 400) # 窗口大小
# =======================

pygame.init()
screen = pygame.display.set_mode(SCREEN_SIZE)
pygame.display.set_caption("静脉注射 2 - 2D像素射击")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Consolas", 18, bold=True)

# 像素化颜色
def px(c): return (max(0, min(255, c)),) * 3

# 生成像素角色动画帧
def make_player_frames():
    frames = []
    for i in range(3):
        surf = pygame.Surface((20, 28), pygame.SRCALPHA)
        pygame.draw.rect(surf, (80, 80, 80), (4, 18, 12, 8))  # 腿
        pygame.draw.rect(surf, (180, 60, 60), (6, 6, 8, 12))  # 身体
        pygame.draw.rect(surf, (220, 200, 160), (7, 2, 6, 6)) # 头
        if i == 1:  # 移动帧
            pygame.draw.rect(surf, (80, 80, 80), (2, 20, 6, 6))
        if i == 2:  # 射击帧
            pygame.draw.rect(surf, (255, 220, 100), (16, 12, 4, 4))
        frames.append(surf)
    return frames

# 生成像素敌人动画帧
def make_enemy_frames(type_id):
    frames = []
    for i in range(2):
        surf = pygame.Surface((20, 28), pygame.SRCALPHA)
        if type_id == 0:
            pygame.draw.rect(surf, (60, 120, 200), (6, 6, 8, 12))  # 蓝色身体
            pygame.draw.rect(surf, (220, 220, 220), (7, 2, 6, 6))  # 头
        else:
            pygame.draw.rect(surf, (200, 120, 60), (6, 6, 8, 12))  # 棕色身体
            pygame.draw.rect(surf, (120, 80, 40), (7, 2, 6, 6))    # 深色头
        if i == 1:  # 追击/攻击帧
            pygame.draw.rect(surf, (255, 80, 80), (16, 12, 4, 4))
        frames.append(surf)
    return frames

# 生成像素掩体
def make_cover(x, y, w, h, color):
    surf = pygame.Surface((w, h))
    surf.fill(color)
    pygame.draw.rect(surf, (0, 0, 0), (0, 0, w, h), 2)
    return {"rect": pygame.Rect(x, y, w, h), "surf": surf}

# 玩家类
class Player:
    def __init__(self):
        self.x, self.y = 100, 200
        self.hp = 100
        self.ammo = MAX_AMMO
        self.reload = False
        self.reload_timer = 0
        self.covering = False
        self.frames = make_player_frames()
        self.anim = 0
        self.last_shot = 0

    def move(self, dx, dy, covers):
        nx, ny = self.x + dx, self.y + dy
        rect = pygame.Rect(nx, ny, 20, 28)
        for c in covers:
            if rect.colliderect(c["rect"]):
                return
        self.x, self.y = nx, ny

    def update(self, keys, covers):
        dx = dy = 0
        if keys[pygame.K_w]: dy -= PLAYER_SPEED
        if keys[pygame.K_s]: dy += PLAYER_SPEED
        if keys[pygame.K_a]: dx -= PLAYER_SPEED
        if keys[pygame.K_d]: dx += PLAYER_SPEED
        if dx or dy:
            self.move(dx, dy, covers)
            self.anim = 1
        else:
            self.anim = 0

    def draw(self, surf):
        frame = self.frames[self.anim]
        surf.blit(frame, (self.x, self.y))
        # 掩体贴靠动画：贴靠时角色偏移并显示探头
        if self.covering:
            pygame.draw.rect(surf, (120, 255, 120), (self.x-2, self.y+24, 24, 6), 0)
            # 探头像素动画
            pygame.draw.rect(surf, (255, 220, 100), (self.x+18, self.y+10, 6, 8))
            pygame.draw.rect(surf, (255, 80, 80), (self.x+20, self.y+14, 2, 2))

# 敌人类
class Enemy:
    def __init__(self, x, y, type_id):
        self.x, self.y = x, y
        self.type_id = type_id
        self.hp = ENEMY_HP
        self.state = "patrol"
        self.target = None
        self.frames = make_enemy_frames(type_id)
        self.anim = 0
        self.dir = 1
        self.patrol_timer = random.randint(30, 90)

    def update(self, player, covers):
        dist = math.hypot(player.x - self.x, player.y - self.y)
        if self.hp <= 0:
            return
        # AI状态切换：发现玩家后优先靠近掩体
        if dist < 100:
            self.state = "attack"
        elif dist < 160:
            self.state = "seek_cover"
        elif dist > 200:
            self.state = "patrol"
        if self.state == "patrol":
            self.anim = 0
            self.patrol_timer -= 1
            if self.patrol_timer <= 0:
                self.dir *= -1
                self.patrol_timer = random.randint(30, 90)
            new_x = self.x + self.dir * ENEMY_SPEED
            enemy_rect = pygame.Rect(new_x, self.y, 20, 28)
            can_move = True
            for c in covers:
                if enemy_rect.colliderect(c["rect"]):
                    can_move = False
                    self.dir *= -1 # 碰到墙反向
                    break
            if can_move:
                self.x = new_x
        elif self.state == "seek_cover":
            # 寻找最近掩体并靠近
            self.anim = 0
            nearest = min(covers, key=lambda c: math.hypot(self.x-c["rect"].x, self.y-c["rect"].y))
            dx = nearest["rect"].x - self.x
            dy = nearest["rect"].y - self.y
            d = math.hypot(dx, dy)
            if d > 0:
                new_x = self.x + ENEMY_SPEED * dx / d
                new_y = self.y + ENEMY_SPEED * dy / d
                enemy_rect = pygame.Rect(new_x, new_y, 20, 28)
                can_move = True
                for c in covers:
                    if enemy_rect.colliderect(c["rect"]):
                        can_move = False
                        break
                if can_move:
                    self.x = new_x
                    self.y = new_y
        elif self.state == "attack":
            self.anim = 1
            dx = player.x - self.x
            dy = player.y - self.y
            d = math.hypot(dx, dy)
            if d > 0:
                new_x = self.x + ENEMY_SPEED * dx / d
                new_y = self.y + ENEMY_SPEED * dy / d
                enemy_rect = pygame.Rect(new_x, new_y, 20, 28)
                can_move = True
                for c in covers:
                    if enemy_rect.colliderect(c["rect"]):
                        can_move = False
                        break
                if can_move:
                    self.x = new_x
                    self.y = new_y

    def draw(self, surf):
        frame = self.frames[self.anim]
        surf.blit(frame, (self.x, self.y))
        # 血条
        pygame.draw.rect(surf, (255, 0, 0), (self.x, self.y-8, 20, 4))
        pygame.draw.rect(surf, (0, 255, 0), (self.x, self.y-8, 20*self.hp/ENEMY_HP, 4))

# 子弹类
class Bullet:
    def __init__(self, x, y, angle):
        self.x, self.y = x, y
        self.vx = BULLET_SPEED * math.cos(angle)
        self.vy = BULLET_SPEED * math.sin(angle)
        self.life = 60

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surf):
        # 像素子弹轨迹
        for i in range(3):
            px_x = int(self.x - i*self.vx/3)
            px_y = int(self.y - i*self.vy/3)
            pygame.draw.rect(surf, (PIXEL_BRIGHTNESS,)*3, (px_x, px_y, 2, 2))

# 场景与掩体
covers = [
    make_cover(180, 120, 40, 32, (160, 120, 60)),  # 木箱
    make_cover(320, 200, 60, 20, (120, 120, 120)), # 矮墙
    make_cover(480, 100, 36, 36, (100, 180, 100)), # 箱子
    make_cover(400, 300, 60, 20, (120, 80, 40)),   # 木板
]

player = Player()
enemies = [Enemy(500, 150, 0), Enemy(300, 320, 1)]
bullets = []

# 主循环
def main():
    global bullets
    running = True
    while running:
        dt = clock.tick(60)
        screen.fill((40, 40, 40))
        for c in covers:
            screen.blit(c["surf"], c["rect"].topleft)
        keys = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            # 鼠标射击
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not player.reload and player.ammo > 0:
                    mx, my = pygame.mouse.get_pos()
                    angle = math.atan2(my - (player.y+14), mx - (player.x+10))
                    bullets.append(Bullet(player.x+10, player.y+14, angle))
                    player.ammo -= 1
                    player.anim = 2
                    player.last_shot = pygame.time.get_ticks()
            # 换弹
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                if not player.reload and player.ammo < MAX_AMMO:
                    player.reload = True
                    player.reload_timer = pygame.time.get_ticks()
            # 贴靠掩体
            if event.type == pygame.KEYDOWN and event.key == pygame.K_LSHIFT:
                for c in covers:
                    if pygame.Rect(player.x, player.y, 20, 28).colliderect(c["rect"]):
                        player.covering = True
            if event.type == pygame.KEYUP and event.key == pygame.K_LSHIFT:
                player.covering = False

        # 换弹动画
        if player.reload:
            if pygame.time.get_ticks() - player.reload_timer > RELOAD_TIME:
                player.ammo = MAX_AMMO
                player.reload = False

        # 玩家移动
        player.update(keys, covers)

        # 子弹更新
        for b in bullets[:]:
            b.update()
            # 子弹碰撞敌人
            for e in enemies:
                if e.hp > 0 and pygame.Rect(e.x, e.y, 20, 28).collidepoint(b.x, b.y):
                    e.hp -= BULLET_DAMAGE
                    if e.hp < 0: e.hp = 0
                    if b in bullets: bullets.remove(b)
            # 子弹碰撞掩体
            for c in covers:
                if c["rect"].collidepoint(b.x, b.y):
                    if b in bullets: bullets.remove(b)
            if b.life <= 0 and b in bullets:
                bullets.remove(b)

        # 敌人AI
        for e in enemies:
            e.update(player, covers)
            # 敌人攻击
            if e.hp > 0 and math.hypot(player.x-e.x, player.y-e.y)<32:
                # 爆头判定：如果玩家头部被碰撞，伤害加倍
                head_rect = pygame.Rect(player.x+7, player.y+2, 6, 6)
                if head_rect.collidepoint(e.x+10, e.y+8):
                    player.hp -= 1.2
                    # 爆头像素特效
                    pygame.draw.rect(screen, (255,0,0), (player.x+7, player.y+2, 6, 6))
                else:
                    player.hp -= 0.3

        # 绘制
        player.draw(screen)
        for e in enemies:
            if e.hp > 0:
                e.draw(screen)
        for b in bullets:
            b.draw(screen)
        for c in covers:
            pygame.draw.rect(screen, (0,0,0), c["rect"], 2)

        # 像素风UI
        hp_text = font.render(f"HP:{int(player.hp)}", True, (255,80,80))
        ammo_text = font.render(f"AMMO:{player.ammo}", True, (255,255,80))
        screen.blit(hp_text, (12, 8))
        screen.blit(ammo_text, (12, 32))
        if player.reload:
            reload_text = font.render("RELOADING...", True, (80,255,80))
            screen.blit(reload_text, (12, 56))

        pygame.display.flip()
        if player.hp <= 0:
            # 死亡像素动画
            for i in range(16):
                pygame.draw.rect(screen, (255, random.randint(0,80), 80), (player.x+random.randint(0,20), player.y+random.randint(0,28), 4, 4))
                pygame.display.flip()
                pygame.time.delay(30)
            running = False

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()

"""
# 运行与修改说明
1. 依赖安装：在VS Code终端执行
   pip install pygame
2. 启动游戏：
   python project/project2/game_pixel_shooter.py
3. 可修改参数：
   - 玩家移动速度 PLAYER_SPEED
   - 子弹伤害 BULLET_DAMAGE
   - 子弹速度 BULLET_SPEED
   - 敌人血量 ENEMY_HP
   - 像素特效亮度 PIXEL_BRIGHTNESS
   - 更多参数见代码顶部
4. 控制说明：
   - WASD移动，鼠标左键射击，R换弹，Shift贴靠掩体
"""
