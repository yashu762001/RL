from ursina import *
import random

app = Ursina()

window.title = "3D Subway Runner"
window.borderless = False
window.fullscreen = False

LANES = [-3, 0, 3]
player_lane = 1
speed = 14
score = 0
game_over = False

camera.position = (0, 10, -18)
camera.rotation_x = 30

player = Entity(
    model='cube',
    color=color.azure,
    scale=(1, 2, 1),
    position=(LANES[player_lane], 1, -5)
)

ground = Entity(
    model='cube',
    color=color.dark_gray,
    scale=(12, 0.2, 200),
    position=(0, -0.1, 45)
)

# rails / lanes
for x in LANES:
    Entity(model='cube', color=color.gray, scale=(0.15, 0.1, 200), position=(x, 0.05, 45))

obstacles = []
coins = []


def spawn_obstacle():
    lane = random.randint(0, 2)
    kind = random.choice(["train", "barrier", "high"])

    if kind == "train":
        obs = Entity(model='cube', color=color.red, scale=(2.4, 3, 8), position=(LANES[lane], 1.5, 80))
    elif kind == "barrier":
        obs = Entity(model='cube', color=color.orange, scale=(2, 1, 1), position=(LANES[lane], 0.5, 80))
    else:
        obs = Entity(model='cube', color=color.violet, scale=(2, 0.6, 1), position=(LANES[lane], 2.2, 80))

    obs.kind = kind
    obstacles.append(obs)


def spawn_coin_row():
    lane = random.randint(0, 2)
    for i in range(5):
        coin = Entity(
            model='sphere',
            color=color.yellow,
            scale=0.45,
            position=(LANES[lane], 1.2, 75 + i * 3)
        )
        coins.append(coin)


jumping = False
rolling = False
vy = 0
roll_timer = 0


def input(key):
    global player_lane, jumping, vy, rolling, roll_timer

    if game_over:
        return

    if key == 'left arrow':
        player_lane = max(0, player_lane - 1)

    elif key == 'right arrow':
        player_lane = min(2, player_lane + 1)

    elif key == 'up arrow' and not jumping and not rolling:
        jumping = True
        vy = 11

    elif key == 'down arrow' and not jumping:
        rolling = True
        roll_timer = 0.45
        player.scale_y = 1


def update():
    global speed, score, game_over, jumping, vy, rolling, roll_timer

    if game_over:
        return

    dt = time.dt
    score += dt * 10
    speed += dt * 0.15

    # smooth lane movement
    target_x = LANES[player_lane]
    player.x = lerp(player.x, target_x, 8 * dt)

    # jump physics
    if jumping:
        player.y += vy * dt
        vy -= 28 * dt

        if player.y <= 1:
            player.y = 1
            jumping = False
            vy = 0

    # roll
    if rolling:
        roll_timer -= dt
        if roll_timer <= 0:
            rolling = False
            player.scale_y = 2

    # move world toward player
    for obs in obstacles[:]:
        obs.z -= speed * dt

        if obs.z < -15:
            destroy(obs)
            obstacles.remove(obs)
            continue

        if distance_xz(player, obs) < 1.5:
            if obs.kind == "barrier" and player.y < 2:
                game_over = True
            elif obs.kind == "train":
                game_over = True
            elif obs.kind == "high" and not rolling:
                game_over = True

    for coin in coins[:]:
        coin.z -= speed * dt
        coin.rotation_y += 200 * dt

        if coin.z < -15:
            destroy(coin)
            coins.remove(coin)
            continue

        if distance(player.position, coin.position) < 1.3:
            score += 50
            destroy(coin)
            coins.remove(coin)

    if random.random() < 0.025:
        spawn_obstacle()

    if random.random() < 0.015:
        spawn_coin_row()

    score_text.text = f"Score: {int(score)}"

    if game_over:
        score_text.text = f"GAME OVER | Score: {int(score)}"


def distance_xz(a, b):
    return ((a.x - b.x) ** 2 + (a.z - b.z) ** 2) ** 0.5


score_text = Text(text="Score: 0", position=(-0.85, 0.45), scale=2)

Sky()

app.run()