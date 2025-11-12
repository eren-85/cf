"""
Punch Path - Endless Runner Game
Duvarları delik açarak geç! Oyuncu sabit, duvarlar akıyor.

Kontroller:
- Fare hareketi: Delik Y konumunu ayarla
- Sol tık BASILI TUT: Her duvara PUNCH yap! (delik büyür + duvara kaydeder)
- Sol tık BIRAK: Delik küçülür, punch yapılmaz
- Q: Yarı Zaman (2 sn bullet-time) - Yavaşlatır
- W: Acil Tünel (sıradaki duvara otomatik punch)
- E: Delik Takviye (max delik boyu +%50)
- R: Ölünce yeniden başlat

ÖNEMLİ: Her duvara manuel olarak PUNCH (basılı tut) yapmalısın!
"""

import pygame
import random
import math
import time

# Oyun sabitleri
W, H = 420, 740
PLAYER_X = int(W * 0.62)
WALL_W = 46
BASE_GAP = 84
IMPRINT_L = float(W * 0.50)
IMPRINT_R = float(W * 0.68)

# Renkler
COLOR_BG = (16, 17, 22)
COLOR_IMPRINT_ZONE = (35, 40, 55)
COLOR_PLAYER = (240, 240, 240)
COLOR_HOLE_GUIDE = (120, 200, 255)
COLOR_WALL = (80, 80, 90)
COLOR_WALL_UNIMPRINTED = (70, 70, 78)
COLOR_TEXT = (230, 230, 230)
COLOR_COIN = (200, 220, 255)
COLOR_SPEED = (180, 180, 190)
COLOR_BOOST = (170, 210, 180)
COLOR_BULLET = (200, 200, 255)
COLOR_DEATH = (255, 160, 160)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Punch Path - Delik Aç Geç!")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22)
font_small = pygame.font.SysFont("Arial", 18)


class BoosterInventory:
    """Oyuncu envanteri - boost'ları tutar"""
    def __init__(self):
        self.holeplus = 0      # Delik Takviye (max delik boyu artışı)
        self.autotunnel = 0    # Acil Tünel (otomatik delik)
        self.bullet = 0        # Yarı Zaman (bullet-time)

    def reset_demo(self):
        """Demo için başlangıç boost'ları"""
        self.holeplus = 1
        self.autotunnel = 1
        self.bullet = 1


def clamp(value, min_val, max_val):
    """Değeri min ve max arasında sınırla"""
    return max(min_val, min(max_val, value))


class Wall:
    """Duvar objesi - soldan sağa akar"""
    def __init__(self, speed):
        self.x = W + 20
        self.speed = speed
        self.gap_y = None      # Delik Y konumu (imprint sonrası)
        self.gap_h = None      # Delik yüksekliği (imprint sonrası)
        self.imprinted = False # İmprint yapıldı mı?
        self.passed = False    # Oyuncu geçti mi?

    def update(self, dt):
        """Duvarı sola hareket ettir"""
        self.x -= self.speed * dt

    def try_imprint(self, hole_y, hole_h):
        """Imprint bölgesinde delik kaydını yap"""
        if self.imprinted:
            return
        if IMPRINT_L < self.x < IMPRINT_R:
            self.gap_y = hole_y
            self.gap_h = hole_h
            self.imprinted = True

    def draw(self, surface):
        """Duvarı çiz"""
        x = int(self.x)
        if self.imprinted:
            # Delikli duvar - üst ve alt parça
            gy = int(self.gap_y)
            gh = int(self.gap_h)
            top_height = gy - gh // 2
            bottom_y = gy + gh // 2
            bottom_height = H - bottom_y

            if top_height > 0:
                pygame.draw.rect(surface, COLOR_WALL, (x, 0, WALL_W, top_height))
            if bottom_height > 0:
                pygame.draw.rect(surface, COLOR_WALL, (x, bottom_y, WALL_W, bottom_height))
        else:
            # Henüz imprint yapılmamış - tam duvar
            pygame.draw.rect(surface, COLOR_WALL_UNIMPRINTED, (x, 0, WALL_W, H))


class Game:
    """Ana oyun sınıfı"""
    def __init__(self):
        self.reset()

    def reset(self):
        """Oyunu sıfırla"""
        self.player_y = H // 2
        self.hole_y = self.player_y
        self.hole_h = 0
        self.max_hole = 180
        self.speed = 160.0
        self.accel = 2.0
        self.spawn_timer = 0
        self.spawn_interval = 0.9
        self.walls = []
        self.alive = True
        self.score = 0
        self.coins = 0
        self.bullet_left = 0.0
        self.mouse_down = False
        self.inventory = BoosterInventory()
        self.inventory.reset_demo()
        self.holeplus_active = False

    def handle_input(self, event):
        """Kullanıcı girişlerini işle"""
        if not self.alive:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.reset()
            return

        if event.type == pygame.MOUSEMOTION:
            self.hole_y = event.pos[1]

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.mouse_down = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.mouse_down = False

        elif event.type == pygame.KEYDOWN:
            # Q: Yarı Zaman (Bullet-time)
            if event.key == pygame.K_q and self.inventory.bullet > 0:
                self.bullet_left = 2.0
                self.inventory.bullet -= 1

            # W: Acil Tünel (Otomatik delik)
            elif event.key == pygame.K_w and self.inventory.autotunnel > 0:
                target = next(
                    (w for w in self.walls
                     if (IMPRINT_L < w.x < IMPRINT_R) and not w.imprinted),
                    None
                )
                if target:
                    target.try_imprint(self.player_y, max(BASE_GAP, BASE_GAP))
                    self.inventory.autotunnel -= 1

            # E: Delik Takviye
            elif event.key == pygame.K_e and self.inventory.holeplus > 0:
                self.max_hole = 270
                self.holeplus_active = True
                self.inventory.holeplus -= 1

    def update(self, dt):
        """Oyun mantığını güncelle"""
        if not self.alive:
            return

        # Bullet-time hesaplama
        game_mult = 0.35 if self.bullet_left > 0 else 1.0
        bt_dt = dt * game_mult

        if self.bullet_left > 0:
            self.bullet_left = max(0.0, self.bullet_left - dt)

        # Hız artışı
        self.speed += self.accel * bt_dt
        self.spawn_timer += bt_dt

        # Delik büyüme/küçülme
        if self.mouse_down:
            self.hole_h = clamp(self.hole_h + 220 * bt_dt, 0, self.max_hole)
        else:
            self.hole_h = clamp(self.hole_h - 110 * bt_dt, 0, self.max_hole)

        # Duvar spawn
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            self.walls.append(Wall(speed=self.speed))

        # Duvarları güncelle
        for wall in self.walls:
            wall.speed = self.speed
            wall.update(bt_dt)

            # MANUEL PUNCH: Sadece mouse BASILIYKEN imprint yap!
            if self.mouse_down:
                if not wall.imprinted and IMPRINT_L < wall.x < IMPRINT_R:
                    wall.try_imprint(self.hole_y, max(BASE_GAP, int(self.hole_h)))

            # Çarpışma kontrolü
            if not wall.passed and wall.x + WALL_W < PLAYER_X:
                wall.passed = True
                if wall.gap_y is None:
                    # İmprint yapılmamış duvar - ölüm
                    self.alive = False
                else:
                    # Delik içinde mi kontrol et
                    gap_top = wall.gap_y - wall.gap_h // 2
                    gap_bottom = wall.gap_y + wall.gap_h // 2
                    if not (gap_top <= self.player_y <= gap_bottom):
                        self.alive = False
                    else:
                        # Başarılı geçiş
                        self.score += 1
                        self.coins += 1

        # Ekrandan çıkan duvarları temizle
        self.walls = [w for w in self.walls if w.x > -WALL_W - 20]

    def draw(self, surface):
        """Oyunu çiz"""
        # Arka plan
        surface.fill(COLOR_BG)

        # Imprint zone (görsel ipucu)
        pygame.draw.rect(
            surface, COLOR_IMPRINT_ZONE,
            (IMPRINT_L, 0, IMPRINT_R - IMPRINT_L, H)
        )

        # Duvarlar
        for wall in self.walls:
            wall.draw(surface)

        # Mevcut delik rehberi (oyuncunun açacağı delik)
        gh = max(BASE_GAP, int(self.hole_h))
        pygame.draw.line(
            surface, COLOR_HOLE_GUIDE,
            (PLAYER_X, self.hole_y - gh // 2),
            (PLAYER_X, self.hole_y + gh // 2),
            3
        )

        # Oyuncu
        pygame.draw.circle(surface, COLOR_PLAYER, (PLAYER_X, self.player_y), 10)

        # HUD - Sol üst
        y_offset = 10
        txt = font.render(f"Skor: {self.score}", True, COLOR_TEXT)
        surface.blit(txt, (12, y_offset))
        y_offset += 26

        txt = font.render(f"Coin: {self.coins}", True, COLOR_COIN)
        surface.blit(txt, (12, y_offset))
        y_offset += 26

        txt = font.render(f"Hız: {int(self.speed)}", True, COLOR_SPEED)
        surface.blit(txt, (12, y_offset))

        # HUD - Alt (Boost'lar)
        boost_text = f"Q Bullet:{self.inventory.bullet}  W Tünel:{self.inventory.autotunnel}  E Delik+:{self.inventory.holeplus}"
        txt = font_small.render(boost_text, True, COLOR_BOOST)
        surface.blit(txt, (12, H - 30))

        # Bullet-time progress bar
        if self.bullet_left > 0:
            bar_width = int(110 * (self.bullet_left / 2.0))
            pygame.draw.rect(surface, COLOR_BULLET, (W - 120, 10, bar_width, 10))

        # Ölüm ekranı
        if not self.alive:
            txt = font.render("ÖLDÜN! R tuşu: Yeniden başlat", True, COLOR_DEATH)
            text_x = W // 2 - txt.get_width() // 2
            text_y = H // 2

            # Yarı saydam arka plan
            overlay = pygame.Surface((txt.get_width() + 40, txt.get_height() + 20))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            surface.blit(overlay, (text_x - 20, text_y - 10))

            surface.blit(txt, (text_x, text_y))


def main():
    """Ana oyun döngüsü"""
    game = Game()
    running = True

    while running:
        dt = clock.tick(60) / 1000.0

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_input(event)

        # Update
        game.update(dt)

        # Draw
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
