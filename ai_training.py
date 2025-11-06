import random
import json

# --- State and action space ---
states = [(ball, paddle, direction) for ball in range(5) for paddle in range(5) for direction in [-1, 0, 1]]
actions = ["up", "down", "stay"]
Q = {str(s): {a: 0.0 for a in actions} for s in states}

# --- Hyperparameters ---
alpha = 0.1
gamma = 0.9
epsilon = 0.2
episodes = 20000  # longer training usually leads to better performance

# --- Reward function ---
def get_reward(ball, paddle):
    diff = abs(ball - paddle)
    if diff == 0:
        return 2
    elif diff == 1:
        return 1
    else:
        return -1

# --- Q-learning loop ---
for ep in range(episodes):
    ball_y = random.randint(0, 4)
    paddle_y = random.randint(0, 4)
    ball_dir = random.choice([-1, 1])

    for _ in range(20):
        state = (ball_y, paddle_y, ball_dir)

        # Epsilon-greedy policy
        if random.uniform(0, 1) < epsilon:
            action = random.choice(actions)
        else:
            action = max(Q[str(state)], key=Q[str(state)].get)

        # Paddle movement
        if action == "up":
            paddle_y = max(0, paddle_y - 1)
        elif action == "down":
            paddle_y = min(4, paddle_y + 1)

        # Ball movement
        ball_y += ball_dir
        if ball_y <= 0:
            ball_y, ball_dir = 0, 1
        elif ball_y >= 4:
            ball_y, ball_dir = 4, -1

        # Reward and Q-table update
        reward = get_reward(ball_y, paddle_y)
        next_state = (ball_y, paddle_y, ball_dir)
        best_next = max(Q[str(next_state)], key=Q[str(next_state)].get)

        Q[str(state)][action] += alpha * (
            reward + gamma * Q[str(next_state)][best_next] - Q[str(state)][action]
        )

    if ep % 2000 == 0:
        print(f"Episode {ep} completed.")

# --- Save Q-table ---
with open("q_table.json", "w") as f:
    json.dump(Q, f)

print("✅ Training completed and q_table.json has been saved.")
