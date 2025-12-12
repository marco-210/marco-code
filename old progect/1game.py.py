import pygame
import math
import random
import time

# 初始化 Pygame
pygame.init()

# 设置屏幕尺寸
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("猫咪弹幕射击游戏")

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)

# 使用系统中文字体
font = pygame.font.SysFont('simhei', 24)  # SimHei 是常见的中文字体

# 玩家类
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # 简单贴图：用圆形代表小猫，添加耳朵和尾巴效果
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        # 身体
        pygame.draw.circle(self.image, YELLOW, (20, 20), 20)
        # 耳朵
        pygame.draw.polygon(self.image, YELLOW, [(10, 5), (15, 15), (20, 10)])
        pygame.draw.polygon(self.image, YELLOW, [(30, 5), (25, 15), (20, 10)])
        # 眼睛
        pygame.draw.circle(self.image, BLACK, (12, 15), 3)
        pygame.draw.circle(self.image, BLACK, (28, 15), 3)
        # 尾巴
        pygame.draw.line(self.image, YELLOW, (20, 40), (20, 50), 5)
        self.rect = self.image.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.speed = 5
        self.health = 100
        self.max_health = 100
        self.damage = 10
        self.exp = 0
        self.level = 1
        self.exp_to_level = 100
        self.gold = 0
        self.fire_rate = 0.2  # 每秒射击次数
        self.last_shot = time.time()

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_d] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_w] and self.rect.top > 0:
            self.rect.y -= self.speed
        if keys[pygame.K_s] and self.rect.bottom < SCREEN_HEIGHT:
            self.rect.y += self.speed

    def shoot(self, mouse_pos):
        if time.time() - self.last_shot > self.fire_rate:
            bullet = Bullet(self.rect.centerx, self.rect.centery, mouse_pos, self.damage)
            bullets.add(bullet)
            all_sprites.add(bullet)
            self.last_shot = time.time()

    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_level:
            self.level_up()

    def level_up(self):
        self.exp -= self.exp_to_level
        self.level += 1
        self.damage += 5  # 升级提升武器伤害
        self.exp_to_level += 50  # 下一级所需经验增加

# 子弹类
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, target, damage):
        super().__init__()
        self.image = pygame.Surface((10, 10))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 10
        self.damage = damage
        dx = target[0] - x
        dy = target[1] - y
        dist = math.hypot(dx, dy)
        self.dx = dx / dist * self.speed if dist != 0 else 0
        self.dy = dy / dist * self.speed if dist != 0 else 0

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        if not (0 < self.rect.x < SCREEN_WIDTH and 0 < self.rect.y < SCREEN_HEIGHT):
            self.kill()

# 敌人类
class Enemy(pygame.sprite.Sprite):
    def __init__(self, type):
        super().__init__()
        self.type = type
        if type == 1:  # 弱敌人
            self.image = pygame.Surface((30, 30))
            self.image.fill(RED)
            self.health = 20
            self.damage = 5
            self.speed = 2
            self.exp_value = 10
            self.gold_value = 5
        elif type == 2:  # 中等敌人
            self.image = pygame.Surface((40, 40))
            self.image.fill(RED)
            self.health = 50
            self.damage = 10
            self.speed = 1.5
            self.exp_value = 20
            self.gold_value = 10
        elif type == 3:  # 强敌人
            self.image = pygame.Surface((50, 50))
            self.image.fill(RED)
            self.health = 100
            self.damage = 15
            self.speed = 1
            self.exp_value = 30
            self.gold_value = 15
        self.rect = self.image.get_rect(center=(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)))
        # 确保不在玩家附近生成
        while abs(self.rect.centerx - player.rect.centerx) < 100 and abs(self.rect.centery - player.rect.centery) < 100:
            self.rect.center = (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT))

    def update(self):
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist != 0:
            self.rect.x += (dx / dist) * self.speed
            self.rect.y += (dy / dist) * self.speed

# 金币类
class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y, value):
        super().__init__()
        self.image = pygame.Surface((20, 20))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(center=(x, y))
        self.value = value
        self.drop_time = time.time()

    def update(self):
        if time.time() - self.drop_time > 10:
            self.kill()

# 物品类（商店用）
class Item:
    def __init__(self, name, price, effect):
        self.name = name
        self.price = price
        self.effect = effect  # 函数，应用效果

# 商店系统
shop_items = [
    Item("血包", 20, lambda: setattr(player, 'health', min(player.health + 50, player.max_health))),
    Item("武器升级", 30, lambda: setattr(player, 'damage', player.damage + 10)),
    Item("生命上限提升", 50, lambda: (setattr(player, 'max_health', player.max_health + 20), setattr(player, 'health', player.health + 20))),
    Item("速度提升", 40, lambda: setattr(player, 'speed', player.speed + 1))
]

in_shop = False
selected_item = 0

def enter_shop():
    global in_shop
    in_shop = True

def draw_shop():
    screen.fill(BLACK)
    text = font.render(f"金币: {player.gold}", True, WHITE)
    screen.blit(text, (10, 10))
    for i, item in enumerate(shop_items):
        color = GREEN if i == selected_item else WHITE
        text = font.render(f"{item.name} - {item.price} 金币", True, color)
        screen.blit(text, (100, 100 + i * 50))
    pygame.display.flip()

def handle_shop_input(event):
    global selected_item, in_shop
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_UP:
            selected_item = (selected_item - 1) % len(shop_items)
        elif event.key == pygame.K_DOWN:
            selected_item = (selected_item + 1) % len(shop_items)
        elif event.key == pygame.K_RETURN:
            item = shop_items[selected_item]
            if player.gold >= item.price:
                player.gold -= item.price
                item.effect()
            else:
                pass  # 可以添加提示
        elif event.key == pygame.K_ESCAPE:
            in_shop = False

# 精灵组
all_sprites = pygame.sprite.Group()
bullets = pygame.sprite.Group()
enemies = pygame.sprite.Group()
coins = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

# 游戏主循环
running = True
clock = pygame.time.Clock()
enemy_spawn_timer = time.time()
shop_timer = time.time()  # 每30秒进入商店

while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if not in_shop:
                player.shoot(pygame.mouse.get_pos())
        elif in_shop:
            handle_shop_input(event)

    if in_shop:
        draw_shop()
        continue

    # 更新
    all_sprites.update()
    coins.update()

    # 生成敌人
    if time.time() - enemy_spawn_timer > 2:  # 每2秒生成一个敌人
        enemy_type = random.choice([1, 2, 3])
        enemy = Enemy(enemy_type)
        enemies.add(enemy)
        all_sprites.add(enemy)
        enemy_spawn_timer = time.time()

    # 进入商店（例如每30秒）
    if time.time() - shop_timer > 30:
        enter_shop()
        shop_timer = time.time()

    # 子弹击中敌人
    for bullet in bullets:
        hit_enemies = pygame.sprite.spritecollide(bullet, enemies, False)
        for enemy in hit_enemies:
            enemy.health -= bullet.damage
            if enemy.health <= 0:
                player.gain_exp(enemy.exp_value)
                coin = Coin(enemy.rect.centerx, enemy.rect.centery, enemy.gold_value)
                coins.add(coin)
                all_sprites.add(coin)
                enemy.kill()
            bullet.kill()

    # 敌人击中玩家
    hit_enemies = pygame.sprite.spritecollide(player, enemies, False)
    for enemy in hit_enemies:
        player.health -= enemy.damage
        enemy.kill()
        if player.health <= 0:
            running = False  # 游戏结束

    # 玩家捡金币
    collected_coins = pygame.sprite.spritecollide(player, coins, True)
    for coin in collected_coins:
        player.gold += coin.value

    # 绘制
    screen.fill(BLACK)
    all_sprites.draw(screen)

    # UI
    health_text = font.render(f"生命: {player.health}/{player.max_health}", True, WHITE)
    screen.blit(health_text, (10, 10))
    level_text = font.render(f"等级: {player.level} 经验: {player.exp}/{player.exp_to_level}", True, WHITE)
    screen.blit(level_text, (10, 40))
    gold_text = font.render(f"金币: {player.gold}", True, WHITE)
    screen.blit(gold_text, (10, 70))

    pygame.display.flip()

pygame.quit()