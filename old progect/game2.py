import pygame
import random
import math
import time

# 初始化pygame
pygame.init()

# 屏幕设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("肉鸽弹幕射击游戏")

# 颜色
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)

# 字体，使用系统中文字体（如SimHei，如果系统有）
font = pygame.font.SysFont('SimHei', 24)  # 系统字体，支持中文
small_font = pygame.font.SysFont('SimHei', 18)

# 玩家类
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 50))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.speed = 5
        self.health = 100
        self.max_health = 100
        self.damage = 10
        self.exp = 0
        self.max_exp = 100
        self.level = 1
        self.gold = 0
        self.last_shot = time.time()
        self.shot_delay = 0.2  # 射击间隔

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

        # 自动射击向鼠标方向
        if time.time() - self.last_shot > self.shot_delay:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            bullet = Bullet(self.rect.centerx, self.rect.centery, mouse_x, mouse_y, self.damage)
            bullets.add(bullet)
            all_sprites.add(bullet)
            self.last_shot = time.time()

    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= self.max_exp:
            self.level_up()

    def level_up(self):
        self.exp = 0
        self.max_exp += 50
        self.damage += 5  # 升级提升伤害，不恢复血
        self.level += 1

    def heal(self, amount):
        self.health = min(self.health + amount, self.max_health)

# 子弹类
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, target_x, target_y, damage):
        super().__init__()
        self.image = pygame.Surface((10, 10))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 10
        self.damage = damage
        angle = math.atan2(target_y - y, target_x - x)
        self.dx = math.cos(angle) * self.speed
        self.dy = math.sin(angle) * self.speed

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
        if type == 1:  # 弱敌
            self.health = 20
            self.damage = 5
            self.speed = 3
            self.image = pygame.Surface((30, 30))
            self.image.fill(RED)
            self.exp_value = 10
            self.gold_drop = 5
        elif type == 2:  # 中敌
            self.health = 50
            self.damage = 10
            self.speed = 2
            self.image = pygame.Surface((40, 40))
            self.image.fill(BLUE)
            self.exp_value = 20
            self.gold_drop = 10
        elif type == 3:  # 强敌
            self.health = 100
            self.damage = 20
            self.speed = 1
            self.image = pygame.Surface((50, 50))
            self.image.fill((255, 0, 255))
            self.exp_value = 50
            self.gold_drop = 20

        self.rect = self.image.get_rect(center=(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)))
        # 确保不在玩家附近生成
        while abs(self.rect.centerx - player.rect.centerx) < 100 and abs(self.rect.centery - player.rect.centery) < 100:
            self.rect.center = (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT))

    def update(self):
        # 追玩家
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist != 0:
            dx /= dist
            dy /= dist
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed

        # 碰撞玩家
        if pygame.sprite.collide_rect(self, player):
            player.health -= self.damage
            self.kill()

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            player.gain_exp(self.exp_value)
            coin = Coin(self.rect.centerx, self.rect.centery, self.gold_drop)
            coins.add(coin)
            all_sprites.add(coin)
            self.kill()

# 金币类
class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y, value):
        super().__init__()
        self.image = pygame.Surface((20, 20))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(center=(x, y))
        self.value = value
        self.spawn_time = time.time()

    def update(self):
        if time.time() - self.spawn_time > 10:
            self.kill()
        if pygame.sprite.collide_rect(self, player):
            player.gold += self.value
            self.kill()

# 商店物品
class ShopItem:
    def __init__(self, name, price, effect):
        self.name = name
        self.price = price
        self.effect = effect  # 函数，应用效果

# 组
all_sprites = pygame.sprite.Group()
bullets = pygame.sprite.Group()
enemies = pygame.sprite.Group()
coins = pygame.sprite.Group()

# 创建玩家
player = Player()
all_sprites.add(player)

# 游戏变量
clock = pygame.time.Clock()
running = True
shop_open = False
shop_items = []
enemy_spawn_timer = time.time()
enemy_spawn_delay = 2  # 每2秒生成敌人

# 生成商店物品
def generate_shop_items():
    items = []
    # 血包
    items.append(ShopItem("血包 (恢复50血)", 20, lambda: player.heal(50)))
    # 武器提升
    items.append(ShopItem("武器提升 (+5伤害)", 30, lambda: setattr(player, 'damage', player.damage + 5)))
    # 属性提升：速度
    items.append(ShopItem("速度提升 (+1速度)", 25, lambda: setattr(player, 'speed', player.speed + 1)))
    # 随机更多
    random.shuffle(items)
    return items[:3]  # 每次3个物品

shop_items = generate_shop_items()

while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                shop_open = not shop_open
                if shop_open:
                    shop_items = generate_shop_items()  # 刷新商店

    if not shop_open:
        # 更新
        all_sprites.update()

        # 生成敌人
        if time.time() - enemy_spawn_timer > enemy_spawn_delay:
            enemy_type = random.choice([1, 2, 3])
            enemy = Enemy(enemy_type)
            enemies.add(enemy)
            all_sprites.add(enemy)
            enemy_spawn_timer = time.time()

        # 子弹击中敌人
        for bullet in bullets:
            hit_enemies = pygame.sprite.spritecollide(bullet, enemies, False)
            for enemy in hit_enemies:
                enemy.take_damage(bullet.damage)
                bullet.kill()

        # 检查玩家死亡
        if player.health <= 0:
            running = False

    # 绘制
    screen.fill(BLACK)
    all_sprites.draw(screen)

    # UI
    health_text = font.render(f"血量: {player.health}/{player.max_health}", True, WHITE)
    screen.blit(health_text, (10, 10))
    exp_text = font.render(f"经验: {player.exp}/{player.max_exp} 等级: {player.level}", True, WHITE)
    screen.blit(exp_text, (10, 40))
    gold_text = font.render(f"金币: {player.gold}", True, WHITE)
    screen.blit(gold_text, (10, 70))
    damage_text = font.render(f"伤害: {player.damage}", True, WHITE)
    screen.blit(damage_text, (10, 100))

    if shop_open:
        shop_bg = pygame.Surface((400, 300))
        shop_bg.fill((50, 50, 50))
        shop_bg_rect = shop_bg.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        screen.blit(shop_bg, shop_bg_rect)
        shop_title = font.render("商店 (空格关闭)", True, WHITE)
        screen.blit(shop_title, (shop_bg_rect.x + 10, shop_bg_rect.y + 10))

        for i, item in enumerate(shop_items):
            item_text = small_font.render(f"{i+1}. {item.name} - {item.price} 金币", True, WHITE)
            screen.blit(item_text, (shop_bg_rect.x + 10, shop_bg_rect.y + 50 + i*30))

        # 购买逻辑
        keys = pygame.key.get_pressed()
        if keys[pygame.K_1] and len(shop_items) >= 1 and player.gold >= shop_items[0].price:
            shop_items[0].effect()
            player.gold -= shop_items[0].price
            shop_items = generate_shop_items()
        if keys[pygame.K_2] and len(shop_items) >= 2 and player.gold >= shop_items[1].price:
            shop_items[1].effect()
            player.gold -= shop_items[1].price
            shop_items = generate_shop_items()
        if keys[pygame.K_3] and len(shop_items) >= 3 and player.gold >= shop_items[2].price:
            shop_items[2].effect()
            player.gold -= shop_items[2].price
            shop_items = generate_shop_items()

    pygame.display.flip()

pygame.quit()