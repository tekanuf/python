import pygame
import sys
import random
import time

# -----------------------------
# 초기 설정
# -----------------------------
pygame.init()
pygame.mixer.init()
WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Rhythm Runner - Full Build")

clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 28, True)

WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 80)
YELLOW = (255, 220, 30)

# -----------------------------
# 이미지 불러오기
# -----------------------------
background = pygame.image.load("background.png").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

player_img = pygame.image.load("character.png").convert_alpha()
player_img = pygame.transform.scale(player_img, (90, 90))
player_crouch_img = pygame.transform.scale(player_img, (90, 60))  # 숙인 상태

# -----------------------------
# 캐릭터
# -----------------------------
player_rect = player_img.get_rect(midbottom=(150, 420))
player_gravity = 0
jump_count = 0
is_crouching = False

# -----------------------------
# 장애물 & 아이템
# -----------------------------
obstacle_low_img = pygame.Surface((50, 70))
obstacle_low_img.fill(RED)
obstacle_high_img = pygame.Surface((50, 50))
obstacle_high_img.fill((255, 150, 0))
item_img = pygame.Surface((40, 40))
item_img.fill(GREEN)

obstacles = []
items = []
SPAWN_EVENT = pygame.USEREVENT + 1

# -----------------------------
# 게임 변수
# -----------------------------
score = 0
combo = 0
best_combo = 0
judgement = ""

music_bpm = 120
beat_interval = 60 / music_bpm
last_beat = time.time()

difficulty = 1

# -----------------------------
# 음악 불러오기
# -----------------------------
pygame.mixer.music.load("music.mp3")  # 여기에 재생할 MP3 파일
pygame.mixer.music.set_volume(0.5)

# -----------------------------
# 텍스트 출력 함수
# -----------------------------
def draw_text(text, x, y, color=WHITE):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))

# -----------------------------
# 시작 화면
# -----------------------------
def start_screen():
    global difficulty

    while True:
        screen.fill((20, 20, 20))
        draw_text("RHYTHM RUNNER", 300, 150)
        draw_text("1. NORMAL MODE", 320, 260)
        draw_text("2. HARD MODE", 320, 310)
        draw_text("난이도를 선택하세요", 300, 380)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    difficulty = 1
                    return
                if event.key == pygame.K_2:
                    difficulty = 2
                    return

        pygame.display.update()
        clock.tick(60)

# -----------------------------
# 비트 판정
# -----------------------------
def beat_judgement():
    global judgement, combo, score, best_combo, last_beat

    now = time.time()
    diff = abs(now - last_beat)

    if diff < 0.10:
        judgement = "PERFECT"
        score += 300
        combo += 1
    elif diff < 0.20:
        judgement = "GOOD"
        score += 150
        combo += 1
    else:
        judgement = "MISS"
        combo = 0

    best_combo = max(best_combo, combo)
    last_beat = now

# -----------------------------
# 게임 종료
# -----------------------------
def game_over():
    pygame.mixer.music.stop()  # 게임 종료 시 음악 정지
    while True:
        screen.fill((0, 0, 0))
        draw_text("GAME OVER", 350, 150)
        draw_text(f"Score : {score}", 350, 230)
        draw_text(f"Best Combo : {best_combo}", 350, 270)
        draw_text("Press R to Restart", 300, 370)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return

        pygame.display.update()
        clock.tick(60)

# -----------------------------
# 메인 게임
# -----------------------------
def main_game():
    global player_gravity, score, combo, best_combo
    global judgement, jump_count, is_crouching, player_rect, last_beat

    score = 0
    combo = 0
    best_combo = 0
    judgement = ""
    jump_count = 0
    is_crouching = False

    player_rect.bottom = 420
    obstacles.clear()
    items.clear()

    spawn_time = 1300 if difficulty == 1 else 900
    pygame.time.set_timer(SPAWN_EVENT, spawn_time)

    bg_x = 0
    last_beat = time.time()

    pygame.mixer.music.play(-1)  # 음악 반복 재생

    while True:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # 키 입력 처리
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and jump_count < 2:
                    player_gravity = -17
                    jump_count += 1
                    beat_judgement()

                if event.key == pygame.K_DOWN and player_rect.bottom == 420:
                    is_crouching = True
                    x = player_rect.centerx
                    player_rect = player_crouch_img.get_rect(midbottom=(x, 420))

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN and is_crouching:
                    is_crouching = False
                    x = player_rect.centerx
                    player_rect = player_img.get_rect(midbottom=(x, 420))

            # 장애물 & 아이템 스폰
            if event.type == SPAWN_EVENT:
                pattern = random.randint(1, 5)

                if pattern == 1:
                    obstacles.append(("low", obstacle_low_img.get_rect(midbottom=(950, 420))))
                elif pattern == 2:
                    obstacles.append(("high", obstacle_high_img.get_rect(midbottom=(950, 350))))
                elif pattern == 3:
                    obstacles.append(("low", obstacle_low_img.get_rect(midbottom=(950, 420))))
                    obstacles.append(("low", obstacle_low_img.get_rect(midbottom=(1100, 420))))
                elif pattern == 4:
                    obstacles.append(("low", obstacle_low_img.get_rect(midbottom=(950, 420))))
                    obstacles.append(("high", obstacle_high_img.get_rect(midbottom=(1050, 350))))
                elif pattern == 5:
                    items.append(item_img.get_rect(midbottom=(950, 380)))

        # 배경 스크롤
        bg_x -= 4
        if bg_x <= -WIDTH:
            bg_x = 0
        screen.blit(background, (bg_x, 0))
        screen.blit(background, (bg_x + WIDTH, 0))

        # 캐릭터 중력
        player_gravity += 1
        player_rect.y += player_gravity

        if player_rect.bottom >= 420:
            player_rect.bottom = 420
            player_gravity = 0
            jump_count = 0

        # 캐릭터 그리기
        if is_crouching:
            screen.blit(player_crouch_img, player_rect)
        else:
            screen.blit(player_img, player_rect)

        # 장애물 이동 & 충돌
        new_obstacles = []
        for typ, obs in obstacles:
            obs.x -= 6
            if typ == "low":
                screen.blit(obstacle_low_img, obs)
            else:
                screen.blit(obstacle_high_img, obs)
            if obs.x + obs.width > 0:
                new_obstacles.append((typ, obs))
            if player_rect.colliderect(obs):
                return
        obstacles[:] = new_obstacles

        # 아이템 이동
        new_items = []
        for item in items:
            item.x -= 6
            screen.blit(item_img, item)
            if item.x + item.width > 0:
                new_items.append(item)
            if player_rect.colliderect(item):
                score += 500
        items[:] = [item for item in new_items if not player_rect.colliderect(item)]

        # 판정 출력
        if judgement != "":
            color = GREEN if judgement == "PERFECT" else YELLOW if judgement == "GOOD" else RED
            draw_text(judgement, 400, 120, color)

        draw_text(f"Score : {score}", 20, 20)
        draw_text(f"Combo : {combo}", 20, 60)

        pygame.display.update()
        clock.tick(60)

# -----------------------------
# 게임 루프
# -----------------------------
while True:
    start_screen()
    main_game()
    game_over()
