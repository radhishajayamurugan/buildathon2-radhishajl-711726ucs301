
import pygame
import random
import math

# ---------- Setup ----------
pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SHADOW ESCAPE")

clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 28, bold=True)
big_font = pygame.font.SysFont("arial", 75, bold=True)

# ---------- Colours ----------
BG = (13, 10, 30)
WHITE = (255, 255, 255)
BLUE = (50, 200, 255)
PURPLE = (150, 40, 210)
RED = (255, 50, 90)
GOLD = (255, 220, 50)
DARK = (35, 25, 55)
GREEN = (70, 255, 150)

PLAYER_SPEED = 5


# ---------- Game Variables ----------
def reset_game():
    global player, shadow, score, orbs
    global obstacles, shadow_speed, game_time

    player = pygame.Rect(100, 300, 35, 35)
    shadow = pygame.Rect(650, 300, 40, 40)

    score = 0
    shadow_speed = 2
    game_time = 0

    orbs = []
    obstacles = []

    # Create collectibles
    for i in range(8):
        x = random.randint(50, WIDTH - 50)
        y = random.randint(50, HEIGHT - 50)
        orbs.append(pygame.Rect(x, y, 18, 18))

    # Create obstacles
    for i in range(7):
        x = random.randint(100, WIDTH - 100)
        y = random.randint(80, HEIGHT - 80)
        obstacles.append(pygame.Rect(x, y, 55, 55))


# ---------- Text ----------
def draw_text(text, the_font, color, y):
    surface = the_font.render(text, True, color)
    rect = surface.get_rect(center=(WIDTH // 2, y))
    screen.blit(surface, rect)


# ---------- Glow Effect ----------
def draw_glow(x, y, color, radius):
    for r in range(radius, 0, -5):
        alpha_surface = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        alpha = max(5, 35 - r // 2)
        pygame.draw.circle(
            alpha_surface,
            (*color, alpha),
            (r, r),
            r
        )
        screen.blit(alpha_surface, (x - r, y - r))


# ---------- Drawing ----------
def draw_player():
    x, y = player.center

    draw_glow(x, y, BLUE, 40)

    pygame.draw.circle(screen, BLUE, (x, y), 18)
    pygame.draw.circle(screen, WHITE, (x - 5, y - 5), 5)


def draw_shadow():
    x, y = shadow.center

    draw_glow(x, y, PURPLE, 55)

    pygame.draw.circle(screen, PURPLE, (x, y), 21)
    pygame.draw.circle(screen, RED, (x - 7, y - 4), 4)
    pygame.draw.circle(screen, RED, (x + 7, y - 4), 4)


def draw_orbs():
    for orb in orbs:
        x, y = orb.center

        draw_glow(x, y, GOLD, 25)

        pygame.draw.circle(screen, GOLD, (x, y), 9)
        pygame.draw.circle(screen, WHITE, (x - 2, y - 2), 3)


# ---------- Start ----------
reset_game()
state = "start"

running = True

while running:

    # ===== EVENTS =====
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_SPACE:
                if state in ("start", "game_over"):
                    reset_game()
                    state = "playing"

    # ===== UPDATE =====
    if state == "playing":

        game_time += 1

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            player.x -= PLAYER_SPEED

        if keys[pygame.K_RIGHT]:
            player.x += PLAYER_SPEED

        if keys[pygame.K_UP]:
            player.y -= PLAYER_SPEED

        if keys[pygame.K_DOWN]:
            player.y += PLAYER_SPEED

        player.clamp_ip(screen.get_rect())

        # Shadow follows player
        dx = player.centerx - shadow.centerx
        dy = player.centery - shadow.centery

        distance = math.hypot(dx, dy)

        if distance > 0:
            shadow.x += int(dx / distance * shadow_speed)
            shadow.y += int(dy / distance * shadow_speed)

        # Increase shadow speed
        shadow_speed = min(5, 2 + score * 0.15)

        # Collect orbs
        for orb in orbs[:]:

            if player.colliderect(orb):
                orbs.remove(orb)
                score += 1

                # Spawn another orb
                while True:
                    x = random.randint(30, WIDTH - 30)
                    y = random.randint(30, HEIGHT - 30)
                    new_orb = pygame.Rect(x, y, 18, 18)

                    if not new_orb.colliderect(player):
                        break

                orbs.append(new_orb)

        # Check obstacle collision
        for obstacle in obstacles:
            if player.colliderect(obstacle):
                state = "game_over"

        # Shadow catches player
        if player.colliderect(shadow):
            state = "game_over"

    # ===== DRAW =====
    screen.fill(BG)

    # Background decoration
    for x in range(0, WIDTH, 50):
        pygame.draw.line(screen, DARK, (x, 0), (x, HEIGHT), 1)

    for y in range(0, HEIGHT, 50):
        pygame.draw.line(screen, DARK, (0, y), (WIDTH, y), 1)

    if state == "start":

        draw_text("SHADOW ESCAPE", big_font, PURPLE, 200)

        draw_text("Your shadow is hunting you...", font, WHITE, 290)
        draw_text("Collect golden energy orbs!", font, GOLD, 340)
        draw_text("Avoid the dark obstacles!", font, WHITE, 385)

        draw_text("Use ARROW KEYS to move", font, BLUE, 450)
        draw_text("PRESS SPACE TO START", font, GREEN, 510)

    elif state == "playing":

        # Draw obstacles
        for obstacle in obstacles:
            pygame.draw.rect(
                screen, DARK, obstacle,
                border_radius=8
            )
            pygame.draw.rect(
                screen, PURPLE, obstacle,
                width=2, border_radius=8
            )

        draw_orbs()
        draw_player()
        draw_shadow()

        # Score
        score_text = font.render(
            f"Score: {score}", True, WHITE
        )
        screen.blit(score_text, (15, 15))

        # Shadow warning
        if distance < 150:
            warning = font.render(
                "THE SHADOW IS CLOSE!", True, RED
            )
            screen.blit(warning, (WIDTH - 340, 15))

    elif state == "game_over":

        draw_text("GAME OVER", big_font, RED, 220)

        draw_text(
            "Your shadow caught you!",
            font, WHITE, 310
        )

        draw_text(
            f"Orbs collected: {score}",
            font, GOLD, 370
        )

        draw_text(
            "PRESS SPACE TO TRY AGAIN",
            font, GREEN, 450
        )

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
