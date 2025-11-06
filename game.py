import pygame
import random
import sys
import json
import numpy as np

# --- Load the Q-table ---
with open("q_table.json", "r") as f:
    Q = json.load(f)

actions = ["up", "down", "stay"]

pygame.init()
WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Tennis AI 🟣")

# --- Colors (Neon theme) ---
PURPLE = (60, 0, 90)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 100)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

font = pygame.font.Font(None, 40)

# --- Paddle settings ---
PADDLE_WIDTH, PADDLE_HEIGHT = 12, 90
player_x, player_y = 40, HEIGHT // 2 - PADDLE_HEIGHT // 2
ai_x, ai_y = WIDTH - 52, HEIGHT // 2 - PADDLE_HEIGHT // 2
paddle_speed = 6

# --- Ball settings ---
ball_size = 12
ball_x, ball_y = WIDTH // 2, HEIGHT //2
ball_dx, ball_dy = random.choice([-4, 4]), random.choice([-3, 3])

# --- Score ---
player_score = 0
ai_score = 0
clock = pygame.time.Clock()

# --- Functions ---
def reset_ball(direction):
    """Reset ball to center and set direction"""
    global ball_x, ball_y, ball_dx, ball_dy
    ball_x, ball_y = WIDTH // 2, HEIGHT // 2
    ball_dx = 4 * direction
    ball_dy = random.choice([-3, 3])

def discretize(y):
    """Divide Y position into 0–4 discrete states"""
    return int(np.clip(y // (HEIGHT / 5), 0, 4))

# --- Game loop ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # --- Player movement ---
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP] and player_y > 0:
        player_y -= paddle_speed
    if keys[pygame.K_DOWN] and player_y < HEIGHT - PADDLE_HEIGHT:
        player_y += paddle_speed

    # --- Ball movement ---
    ball_x += ball_dx
    ball_y += ball_dy

    if ball_y <= 0 or ball_y >= HEIGHT - ball_size:
        ball_dy *= -1

    # --- Collisions ---
    if (player_x < ball_x < player_x + PADDLE_WIDTH) and (player_y < ball_y < player_y + PADDLE_HEIGHT):
        ball_dx *= -1
    if (ai_x < ball_x + ball_size < ai_x + PADDLE_WIDTH) and (ai_y < ball_y < ai_y + PADDLE_HEIGHT):
        ball_dx *= -1

    # --- AI movement (Q-learning + slight delay) ---
    ball_state = discretize(ball_y)
    paddle_state = discretize(ai_y)
    ball_dir = 1 if ball_dy > 0 else -1
    state_key = str((ball_state, paddle_state, ball_dir))

    if state_key in Q:
        action = max(Q[state_key], key=Q[state_key].get)
    else:
        action = random.choice(actions)

    # AI paddle moves with a slight delay (for realism)
    if random.random() < 0.9:
        if action == "up" and ai_y > 0:
            ai_y -= paddle_speed - 1
        elif action == "down" and ai_y < HEIGHT - PADDLE_HEIGHT:
            ai_y += paddle_speed - 1

    # --- Score check ---
    if ball_x <= 0:
        ai_score += 1
        reset_ball(1)
    elif ball_x >= WIDTH:
        player_score += 1
        reset_ball(-1)

    # --- Drawing section ---
    screen.fill(PURPLE)

    # Neon glow effect around the ball
    pygame.draw.circle(screen, CYAN, (ball_x + ball_size // 2, ball_y + ball_size // 2), 15)
    pygame.draw.ellipse(screen, YELLOW, (ball_x, ball_y, ball_size, ball_size))

    # Paddles
    pygame.draw.rect(screen, MAGENTA, (player_x, player_y, PADDLE_WIDTH, PADDLE_HEIGHT), border_radius=8)
    pygame.draw.rect(screen, CYAN, (ai_x, ai_y, PADDLE_WIDTH, PADDLE_HEIGHT), border_radius=8)

    # Score display
    score_text = font.render(f"Player {player_score}  |  AI {ai_score}", True, WHITE)
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 20))

    pygame.display.flip()
    clock.tick(60)
