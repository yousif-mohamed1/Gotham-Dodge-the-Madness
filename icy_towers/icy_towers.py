import pygame
import random
import sys

# -----------------------------
# Game Constants
# -----------------------------
PANEL_WIDTH = 800
PANEL_HEIGHT = 600
FPS = 60

# Player
PLAYER_SPEED = 8

# Enemies
ENEMY_COUNT = 7

pygame.init()
# Initialize audio mixer
try:
    pygame.mixer.init()
except Exception:
    pass

screen = pygame.display.set_mode((PANEL_WIDTH, PANEL_HEIGHT))
pygame.display.set_caption("Dodger Game - Python Graphics Project")
clock = pygame.time.Clock()

# Load and play background music
try:
    pygame.mixer.music.load("Arcade2.mp3")
    pygame.mixer.music.set_volume(0.6)
    pygame.mixer.music.play(-1)  # loop forever
except Exception:
    pass

# Load background and scale to panel size
background_raw = pygame.image.load("back_ground_lvl_1.gif").convert()
background = pygame.transform.scale(background_raw, (PANEL_WIDTH, PANEL_HEIGHT))

# Load player sprite (ensure this path is correct in your project)
# The image file 'bat_man.png' should be in the same folder as this script (icy_towers.py)
player_img_raw = pygame.image.load("bat_man.png").convert()
player_img_raw.set_colorkey((255, 0, 255))  # make magenta background transparent

# Scale sprite to a fixed size similar to enemy balls
PLAYER_WIDTH = 40
PLAYER_HEIGHT = 40
player_img = pygame.transform.scale(player_img_raw, (PLAYER_WIDTH, PLAYER_HEIGHT))

# Load enemy sprite (freeze shot 2)
# The file is in the same folder as this script
enemy_img_raw = pygame.image.load("freeze_shot_2.png").convert_alpha()
ENEMY_SPRITE_WIDTH = 40
ENEMY_SPRITE_HEIGHT = 40
enemy_img = pygame.transform.scale(enemy_img_raw, (ENEMY_SPRITE_WIDTH, ENEMY_SPRITE_HEIGHT))

# Fonts
font_small = pygame.font.SysFont("consolas", 16)
font_medium = pygame.font.SysFont("consolas", 20)
font_large = pygame.font.SysFont("consolas", 60)

# -----------------------------
# Player
# -----------------------------
player_x = PANEL_WIDTH // 2 - PLAYER_WIDTH // 2
player_y = PANEL_HEIGHT - PLAYER_HEIGHT - 30
left_pressed = False
right_pressed = False

# -----------------------------
# Enemies
# -----------------------------
enemy_x = []
enemy_y = []
enemy_radius = []
enemy_speed = []

# Difficulty scaling
difficulty_level = 1.0
DIFFICULTY_STEP = 0.0005
MAX_DIFFICULTY = 3.0

def reset_enemy(i, start_above=True):
    # Use radius from randomized range, this will be the circle hitbox
    enemy_radius[i] = random.randint(15, 35)
    # Position refers to top-left of the sprite; center is top-left + radius
    enemy_x[i] = random.randint(0, PANEL_WIDTH - enemy_radius[i] * 2)
    enemy_y[i] = -random.randint(0, PANEL_HEIGHT) if start_above else -enemy_radius[i] * 2

    # Base random speed, then scale to current difficulty
    base_speed = random.uniform(2.5, 5.5)
    enemy_speed[i] = base_speed * difficulty_level

def init_enemies():
    enemy_x.clear()
    enemy_y.clear()
    enemy_radius.clear()
    enemy_speed.clear()
    for i in range(ENEMY_COUNT):
        enemy_x.append(0)
        enemy_y.append(0)
        enemy_radius.append(0)
        enemy_speed.append(0)
        reset_enemy(i, True)

# -----------------------------
# Game State
# -----------------------------
score = 0
game_over = False

init_enemies()

# -----------------------------
# Collision Helpers
# -----------------------------
# Clamp value between a and b
_def_clamp = lambda v, a, b: max(a, min(v, b))

def circle_rect_collision(cx, cy, r, rect: pygame.Rect) -> bool:
    """
    Circle (cx, cy, r) vs axis-aligned Rect collision.
    Uses closest-point distance from circle center to rectangle.
    """
    closest_x = _def_clamp(cx, rect.left, rect.right)
    closest_y = _def_clamp(cy, rect.top, rect.bottom)
    dx = cx - closest_x
    dy = cy - closest_y
    return dx * dx + dy * dy <= r * r

# Debug toggle (set True to see outlines)
DEBUG_HITBOX = False

# -----------------------------
# Drawing Helpers
# -----------------------------
def draw_grid():
    for x in range(0, PANEL_WIDTH, 40):
        pygame.draw.line(screen, (40, 40, 40), (x, 0), (x, PANEL_HEIGHT))
    for y in range(0, PANEL_HEIGHT, 40):
        pygame.draw.line(screen, (40, 40, 40), (0, y), (PANEL_WIDTH, y))

def draw_centered(text, font, color, y):
    surface = font.render(text, True, color)
    rect = surface.get_rect(center=(PANEL_WIDTH // 2, y))
    screen.blit(surface, rect)

def draw_game_over():
    overlay = pygame.Surface((PANEL_WIDTH, PANEL_HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    draw_centered("GAME OVER", font_large, (255, 255, 0), PANEL_HEIGHT // 2 - 40)
    draw_centered(f"Final Score: {score}", font_medium, (255, 255, 255), PANEL_HEIGHT // 2 + 10)
    draw_centered("Press ENTER to restart", font_small, (255, 255, 255), PANEL_HEIGHT // 2 + 60)

def restart_game():
    global score, game_over, player_x, difficulty_level
    score = 0
    game_over = False
    player_x = PANEL_WIDTH // 2 - PLAYER_WIDTH // 2
    difficulty_level = 1.0
    init_enemies()
    # Restart music if available
    try:
        pygame.mixer.music.play(-1)
    except Exception:
        pass

# -----------------------------
# Main Game Loop
# -----------------------------
running = True
while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                left_pressed = True
            if event.key == pygame.K_RIGHT:
                right_pressed = True
            if event.key == pygame.K_RETURN and game_over:
                restart_game()
            if event.key == pygame.K_d:
                DEBUG_HITBOX = not DEBUG_HITBOX

        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT:
                left_pressed = False
            if event.key == pygame.K_RIGHT:
                right_pressed = False

    # -----------------------------
    # Update
    # -----------------------------
    if not game_over:
        if left_pressed:
            player_x -= PLAYER_SPEED
        if right_pressed:
            player_x += PLAYER_SPEED

        player_x = max(0, min(player_x, PANEL_WIDTH - PLAYER_WIDTH))

        for i in range(ENEMY_COUNT):
            enemy_y[i] += enemy_speed[i]
            if enemy_y[i] > PANEL_HEIGHT:
                reset_enemy(i, False)

        player_rect = pygame.Rect(player_x, player_y, PLAYER_WIDTH, PLAYER_HEIGHT)

        for i in range(ENEMY_COUNT):
            # Circle center is at top-left plus radius
            cx = enemy_x[i] + enemy_radius[i]
            cy = enemy_y[i] + enemy_radius[i]
            r = enemy_radius[i]
            if circle_rect_collision(cx, cy, r, player_rect):
                game_over = True
                # Pause music on game over
                try:
                    pygame.mixer.music.pause()
                except Exception:
                    pass
                break

        score += 1
        # Increase difficulty over time
        difficulty_level = min(MAX_DIFFICULTY, difficulty_level + DIFFICULTY_STEP)

    # -----------------------------
    # Draw
    # -----------------------------
    # Draw background
    screen.blit(background, (0, 0))

    # Optionally overlay the grid for debugging visuals
    if DEBUG_HITBOX:
        draw_grid()

    # Draw player sprite
    screen.blit(player_img, (player_x, player_y))

    # Draw enemy sprites and optional hitbox outline
    for i in range(ENEMY_COUNT):
        # Draw sprite scaled to the circle diameter for visual consistency
        diameter = enemy_radius[i] * 2
        enemy_sprite_scaled = pygame.transform.scale(enemy_img, (diameter, diameter))
        screen.blit(enemy_sprite_scaled, (enemy_x[i], enemy_y[i]))

        if DEBUG_HITBOX:
            pygame.draw.circle(screen, (0, 255, 0), (enemy_x[i] + enemy_radius[i], enemy_y[i] + enemy_radius[i]), enemy_radius[i], 1)

    score_text = font_medium.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (20, 20))

    instr = font_small.render("Use LEFT and RIGHT arrows to move (D to toggle hitbox)", True, (255, 255, 255))
    screen.blit(instr, (20, PANEL_HEIGHT - 40))

    if game_over:
        draw_game_over()

    pygame.display.flip()

pygame.quit()
sys.exit()
