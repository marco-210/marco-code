import pygame
import sys
import math
import random

# ================== 基础参数 ==================
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
PLAYER_SPEED = 4         # 玩家移动速度
BULLET_SPEED = 12        # 子弹速度
BULLET_DAMAGE = 25       # 子弹伤害
RELOAD_TIME = 800        # 换弹时间（毫秒）
MAX_AMMO = 8             # 弹夹容量
ENEMY_SPEED = 2          # 敌人移动速度
PIXEL_BULLET_COLOR = (255, 255, 0)  # 子弹像素颜色
COVER_COLOR = (120, 80, 40)         # 掩体颜色
BG_COLOR = (40, 40, 40)             # 背景色

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("像素掩体快节奏射击")
clock = pygame.time.Clock()

# ================== 像素字体 ==================
def draw_pixel_text(surf, text, pos, color=(255,255,255), size=2):
    font = pygame.font.SysFont("Consolas", 16)
    img = font.render(text, True, color)
    img = pygame.transform.scale(img, (img.get_width()*size, img.get_height()*size))
    surf.blit(img, pos)

# ================== 玩家类 ==================
class Player(pygame.sprite.Sprite):
    def __init__(self, covers):
        super().__init__()
        # 三帧像素动画（站立、移动、射击）
        self.images = [
            pygame.Surface((32,32)),  # 站立
            pygame.Surface((32,32)),  # 移动
            pygame.Surface((32,32)),  # 射击
        ]
        for img in self.images:
            img.fill((0, 180, 255))
            pygame.draw.rect(img, (255,255,255), (8,8,16,16), 2)
            # Draw gun (player: right side)
            pygame.draw.rect(img, (60, 60, 60), (24, 14, 12, 4))  # gun body
            pygame.draw.rect(img, (120, 120, 120), (34, 15, 6, 2))  # gun barrel highlight
        self.cover_img = pygame.Surface((32,32))
        self.cover_img.fill((0, 100, 200))
        pygame.draw.rect(self.cover_img, (255,255,0), (8,8,16,16), 2)
        self.image = self.images[0]
        self.rect = self.image.get_rect(center=(100, SCREEN_HEIGHT//2))
        self.covers = covers
        self.speed = PLAYER_SPEED
        self.hp = 100
        self.ammo = MAX_AMMO
        self.reloading = False
        self.reload_timer = 0
        self.in_cover = False
        self.anim_frame = 0
        self.shoot_cooldown = 0

    def update(self, keys, mouse_pos, dt):
        # 换弹逻辑
        if self.reloading:
            self.reload_timer -= dt
            if self.reload_timer <= 0:
                self.ammo = MAX_AMMO
                self.reloading = False
            return

        dx, dy = 0, 0
        if keys[pygame.K_w]: dy -= self.speed
        if keys[pygame.K_s]: dy += self.speed
        if keys[pygame.K_a]: dx -= self.speed
        if keys[pygame.K_d]: dx += self.speed
        
        if dx or dy:
            self.anim_frame = 1
        else:
            self.anim_frame = 0

        # 掩体判定与贴靠动画
        self.in_cover = False
        if keys[pygame.K_LSHIFT]:
            for cover in self.covers:
                if self.rect.colliderect(cover.rect.inflate(10,10)):
                    self.in_cover = True
                    break
        if self.in_cover:
            self.image = self.cover_img
        else:
            self.image = self.images[self.anim_frame]

        # 角色移动
        self.rect.x += dx
        self.rect.y += dy
        self.rect.clamp_ip(screen.get_rect())

        # 射击动画
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= dt
            self.image = self.images[2]

    def shoot(self, mouse_pos):
        if self.ammo > 0 and not self.reloading:
            self.ammo -= 1
            self.shoot_cooldown = 100
            # 生成子弹
            angle = math.atan2(mouse_pos[1]-self.rect.centery, mouse_pos[0]-self.rect.centerx)
            return Bullet(self.rect.center, angle, True)
        return None

    def reload(self):
        if not self.reloading and self.ammo < MAX_AMMO:
            self.reloading = True
            self.reload_timer = RELOAD_TIME

# ================== 子弹类 ==================
class Bullet(pygame.sprite.Sprite):
    def __init__(self, pos, angle, is_player):
        super().__init__()
        self.image = pygame.Surface((6,2))
        self.image.fill(PIXEL_BULLET_COLOR)
        self.rect = self.image.get_rect(center=pos)
        self.angle = angle
        self.speed = BULLET_SPEED
        self.is_player = is_player

    def update(self):
        self.rect.x += int(self.speed * math.cos(self.angle))
        self.rect.y += int(self.speed * math.sin(self.angle))
        # 超出屏幕则销毁
        if not screen.get_rect().colliderect(self.rect):
            self.kill()

# ================== 掩体类 ==================
class Cover(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h))
        self.image.fill(COVER_COLOR)
        pygame.draw.rect(self.image, (80,40,20), (0,0,w,h), 2)
        self.rect = self.image.get_rect(topleft=(x, y))

# ================== 敌人类 ==================
class Enemy(pygame.sprite.Sprite):
    def __init__(self, covers, patrol=True):
        super().__init__()
        # 两种外形区分
        self.is_patrol = patrol
        self.images = [
            pygame.Surface((28,28)),
            pygame.Surface((28,28)),
        ]
        for img in self.images:
            img.fill((255, 80, 80) if patrol else (80,255,80))
            pygame.draw.rect(img, (0,0,0), (4,4,20,20), 2)
            # Draw gun (enemy: left side)
            pygame.draw.rect(img, (60, 60, 60), (2, 12, 12, 4))  # gun body
            pygame.draw.rect(img, (120, 120, 120), (2, 13, 6, 2))  # gun barrel highlight
        self.image = self.images[0]
        self.rect = self.image.get_rect(center=(random.randint(400,700), random.randint(100,500)))
        self.covers = covers
        self.hp = 60
        self.state = "patrol" if patrol else "chase"
        self.timer = 0
        self.shoot_timer = 0

    def update(self, player, bullets, dt):
        # AI状态机
        if self.state == "patrol":
            self.timer += dt
            if self.timer > 1200:
                self.timer = 0
                self.image = self.images[1] if self.image == self.images[0] else self.images[0]
            # 巡逻移动
            self.rect.x += random.choice([-1,0,1]) * ENEMY_SPEED
            self.rect.y += random.choice([-1,0,1]) * ENEMY_SPEED
            self.rect.clamp_ip(screen.get_rect())
            # 发现玩家
            if self.rect.colliderect(player.rect.inflate(120,120)):
                self.state = "chase"
        elif self.state == "chase":
            # 追击动画
            self.image = self.images[1]
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            dist = math.hypot(dx, dy)
            if dist > 5:
                self.rect.x += int(ENEMY_SPEED * dx / dist)
                self.rect.y += int(ENEMY_SPEED * dy / dist)
            # 攻击
            self.shoot_timer += dt
            if self.shoot_timer > 900:
                self.shoot_timer = 0
                angle = math.atan2(player.rect.centery-self.rect.centery, player.rect.centerx-self.rect.centerx)
                bullets.add(Bullet(self.rect.center, angle, False))
            # 距离远则回巡逻
            if dist > 200:
                self.state = "patrol"
                self.image = self.images[0]

# ================== 主循环 ==================
def main():
    # 创建掩体
    covers = pygame.sprite.Group(
        Cover(250, 200, 60, 60),
        Cover(500, 350, 80, 40),
        Cover(350, 100, 40, 80),
        Cover(600, 180, 60, 60)
    )
    # 创建玩家
    player = Player(covers)
    player_group = pygame.sprite.Group(player)
    # 创建敌人
    enemies = pygame.sprite.Group(
        Enemy(covers, patrol=True),
        Enemy(covers, patrol=False)
    )
    # 子弹组
    bullets = pygame.sprite.Group()
    enemy_bullets = pygame.sprite.Group()

    running = True
    while running:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            # 鼠标左键射击
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                b = player.shoot(pygame.mouse.get_pos())
                if b: bullets.add(b)
            # R键换弹
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                player.reload()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w] or keys[pygame.K_a] or keys[pygame.K_s] or keys[pygame.K_d]:
            print("WASD pressed:", keys[pygame.K_w], keys[pygame.K_a], keys[pygame.K_s], keys[pygame.K_d])
        player.update(keys, pygame.mouse.get_pos(), dt)
        bullets.update()
        enemy_bullets.update()
        for enemy in enemies:
            enemy.update(player, enemy_bullets, dt)

        # 玩家子弹命中敌人
        for b in bullets:
            hit = pygame.sprite.spritecollideany(b, enemies)
            if hit:
                hit.hp -= BULLET_DAMAGE
                b.kill()
                if hit.hp <= 0:
                    hit.kill()
        # 敌人子弹命中玩家
        for b in enemy_bullets:
            if player.rect.colliderect(b.rect):
                player.hp -= BULLET_DAMAGE
                b.kill()
        # 玩家与掩体碰撞
        for cover in covers:
            if player.rect.colliderect(cover.rect):
                # Undo movement if colliding with cover
                # Try to revert x movement
                if player.rect.x < cover.rect.x or player.rect.x > cover.rect.x + cover.rect.width:
                    player.rect.x -= dx
                # Try to revert y movement
                if player.rect.y < cover.rect.y or player.rect.y > cover.rect.y + cover.rect.height:
                    player.rect.y -= dy
                # If still colliding, revert both
                if player.rect.colliderect(cover.rect):
                    player.rect.x -= dx
                    player.rect.y -= dy
                
        

        # 绘制
        screen.fill(BG_COLOR)
        covers.draw(screen)
        player_group.draw(screen)
        enemies.draw(screen)
        bullets.draw(screen)
        enemy_bullets.draw(screen)

        # UI
        draw_pixel_text(screen, f"HP:{player.hp}", (10,10), (255,0,0), 2)
        draw_pixel_text(screen, f"AMMO:{player.ammo}", (10,40), (255,255,0), 2)
        if player.reloading:
            draw_pixel_text(screen, "RELOADING...", (10,70), (0,255,255), 2)

        pygame.display.flip()

        # 游戏结束
        if player.hp <= 0:
            pygame.time.wait(1000)
            running = False

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
