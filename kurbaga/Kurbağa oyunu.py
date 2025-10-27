import pygame
import sys
import random
import os

# --- BAŞLATMA ---
pygame.init()
pygame.mixer.init()  # Ses için mixer'ı başlat

# --- EKRAN VE KARO AYARLARI ---
TILE_SIZE = 40
GRID_WIDTH = 16
GRID_HEIGHT = 9
WIDTH = TILE_SIZE * GRID_WIDTH * 2
HEIGHT = TILE_SIZE * GRID_HEIGHT * 2

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Kurbağa Oyunu")

# --- VARLIK YÜKLEME ---
try:
    # Görseller 'graphics' klasöründen yükleniyor
    water_tile_img = pygame.image.load(os.path.join('graphics', 'water.png')).convert()
    lilypad_img = pygame.image.load(os.path.join('graphics', 'lilypad.png')).convert_alpha()
    lilypad_flower_img = pygame.image.load(os.path.join('graphics', 'lilypad_flower.png')).convert_alpha()
    # Yılan görsellerini hareket yönüne göre yükle
    snake_up_base_img = pygame.image.load(os.path.join('graphics', 'snake_up.png')).convert_alpha()
    snake_down_base_img = pygame.image.load(os.path.join('graphics', 'snake_down.png')).convert_alpha()

    frog_still_base = pygame.image.load(os.path.join('graphics', 'frog.png')).convert_alpha()
    frog_moving_base = pygame.image.load(os.path.join('graphics', 'frog_moving.png')).convert_alpha()
    mosquito_img = pygame.image.load(os.path.join('graphics', 'mosquito.png')).convert_alpha()
    background_img = pygame.image.load(os.path.join('graphics', 'background.png')).convert()

    # Sesler 'music' klasöründen yükleniyor
    pygame.mixer.music.load(os.path.join('music', 'music.mp3'))
    move_sound = pygame.mixer.Sound(os.path.join('music', 'water.mp3'))

except pygame.error as e:
    print(f"Dosya yükleme hatası: {e}")
    print("\nLütfen tüm GÖRSEL dosyalarının 'graphics' adlı bir klasörde,")
    print("ve tüm SES dosyalarının 'music' adlı bir klasörde olduğundan emin olun.")
    sys.exit()

# --- MÜZİK BAŞLATMA ---
pygame.mixer.music.play(-1)  # Müziği döngüde çal

# --- VARLIK BOYUTLANDIRMA VE DÖNDÜRME ---
water_tile_img = pygame.transform.scale(water_tile_img, (TILE_SIZE, TILE_SIZE))
lilypad_img = pygame.transform.scale(lilypad_img, (TILE_SIZE, TILE_SIZE))
lilypad_flower_img = pygame.transform.scale(lilypad_flower_img, (TILE_SIZE, TILE_SIZE))
frog_still_base = pygame.transform.scale(frog_still_base, (TILE_SIZE, TILE_SIZE))
frog_moving_base = pygame.transform.scale(frog_moving_base, (TILE_SIZE, TILE_SIZE))
mosquito_img = pygame.transform.scale(mosquito_img, (TILE_SIZE, TILE_SIZE))
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

# Yılan görsellerini boyutlandır
snake_up_base_img = pygame.transform.scale(snake_up_base_img, (TILE_SIZE, TILE_SIZE))
snake_down_base_img = pygame.transform.scale(snake_down_base_img, (TILE_SIZE, TILE_SIZE))

# Yılan animasyonu için iki sprite seti oluştur
# Her sette orijinal sprite ve yatayda çevrilmiş (flip edilmiş) sprite bulunur
snake_animation_sprites = {
    'up': [snake_up_base_img, pygame.transform.flip(snake_up_base_img, True, False)],
    'down': [snake_down_base_img, pygame.transform.flip(snake_down_base_img, True, False)]
}

frog_images = {
    'still': {
        'up': frog_still_base,
        'down': pygame.transform.rotate(frog_still_base, 180),
        'left': pygame.transform.rotate(frog_still_base, 90),
        'right': pygame.transform.rotate(frog_still_base, -90),
    },
    'moving': {
        'up': frog_moving_base,
        'down': pygame.transform.rotate(frog_moving_base, 180),
        'left': pygame.transform.rotate(frog_moving_base, 90),
        'right': pygame.transform.rotate(frog_moving_base, -90),
    }
}

# --- LABİRENT VE NİLÜFER AYARLARI ---
maze_layout = [
    "LLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLL",
    "LP      L     L     L     L   M",
    "L L L L L L L L L L L L L L L  L",
    "L L   L   L   L     L     L  L",
    "L LLLLL L LLLLL L LLL L LLL L  L",
    "L   L   L   L   L     L L L  L",
    "L L L L LLL L L L L L L L L L  L",
    "L L L   L L L     L   L   L  L",
    "L L LLLLL L L LLLLL LLL LLL L SL",
    "L   L   L       L     L   L  L",
    "LSLLL LLL LLLLLLL LSLLL L LLL  L",
    "L   L   L   L     L   L     L  L",
    "L L LLL LLL L L LLL L LLLLL L  L",
    "L L     L   L     L            ",
    "L LLLLLLLLLLLLLLLLLLLLLLLLLLL  L",
    "LL                             LL",
    "L L L L L L L L L L L L L L L LLL",
    "LLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLL"
]

lily_pad_rects = []
player_start_pos = (0, 0)
snake_start_positions = []
mosquito_start_pos = (0, 0)

for row_index, row in enumerate(maze_layout):
    for col_index, char in enumerate(row):
        if char == 'L':
            rect = pygame.Rect(col_index * TILE_SIZE, row_index * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            image = random.choice([lilypad_img, lilypad_flower_img])
            lily_pad_rects.append((rect, image))
        elif char == 'P':
            player_start_pos = (col_index * TILE_SIZE, row_index * TILE_SIZE)
        elif char == 'S':
            snake_start_positions.append((col_index * TILE_SIZE, row_index * TILE_SIZE))
        elif char == 'M':
            mosquito_start_pos = (col_index * TILE_SIZE, row_index * TILE_SIZE)

# --- NESNE AYARLARI ---
player_rect = pygame.Rect(player_start_pos, (TILE_SIZE, TILE_SIZE))
player_direction = 'down'
is_moving = False
animation_timer = 0
ANIMATION_DURATION = 150

snakes = []
snake_speed = 2
snake_move_range = TILE_SIZE * 3

mosquito_rect = pygame.Rect(mosquito_start_pos, (TILE_SIZE, TILE_SIZE))
mosquito_visible = True

# --- Yılan Animasyon Ayarları ---
FLIP_INTERVAL = 250  # Milisaniye cinsinden yılan sprite'ının her iki yönde kalma süresi

# --- OYUN DURUMU VE YAZI TİPİ ---
game_state = 'start_menu'  # 'start_menu', 'playing', 'win_screen', 'lose_screen'
font = pygame.font.SysFont(None, 80)
button_font = pygame.font.SysFont(None, 60)


# --- YARDIMCI FONKSİYONLAR ---
def draw_text(text, font, color, surface, x, y):
    textobj = font.render(text, 1, color)
    textrect = textobj.get_rect(center=(x, y))
    surface.blit(textobj, textrect)


def draw_button(text, rect, active_color, inactive_color):
    mouse_pos = pygame.mouse.get_pos()

    if rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, active_color, rect)
    else:
        pygame.draw.rect(screen, inactive_color, rect)

    draw_text(text, button_font, (255, 255, 255), screen, rect.centerx, rect.centery)


def reset_game():
    global player_rect, player_direction, is_moving, animation_timer, snakes, mosquito_visible
    player_rect.topleft = player_start_pos
    player_direction = 'down'
    is_moving = False
    animation_timer = 0
    mosquito_visible = True

    snakes.clear()
    for pos in snake_start_positions:
        snake_rect = pygame.Rect(pos, (TILE_SIZE, TILE_SIZE))
        # Yılanın başlangıç yönü, animasyon sayacı ve sprite indeksi sıfırlanıyor
        snakes.append({'rect': snake_rect, 'direction': 'up', 'start_y': pos[1],
                       'flip_timer': pygame.time.get_ticks(), 'current_sprite_index': 0})


# --- MENÜ EKRANLARI (Sadece çizim) ---
def show_start_menu():
    screen.blit(background_img, (0, 0))
    draw_text("Kurbağa Oyunu", font, (255, 255, 0), screen, WIDTH / 2, HEIGHT / 4)
    play_button = pygame.Rect(WIDTH / 2 - 100, HEIGHT / 2, 200, 80)
    draw_button("Play", play_button, (0, 200, 0), (0, 150, 0))


def show_win_screen():
    screen.blit(background_img, (0, 0))
    draw_text("Kazandın!", font, (0, 255, 0), screen, WIDTH / 2, HEIGHT / 4)
    play_again_button = pygame.Rect(WIDTH / 2 - 150, HEIGHT / 2, 300, 80)
    draw_button("Play Again", play_again_button, (0, 200, 0), (0, 150, 0))


def show_lose_screen():
    screen.blit(background_img, (0, 0))
    draw_text("Kaybettin", font, (255, 0, 0), screen, WIDTH / 2, HEIGHT / 4)
    play_again_button = pygame.Rect(WIDTH / 2 - 150, HEIGHT / 2, 300, 80)
    draw_button("Play Again", play_again_button, (200, 0, 0), (150, 0, 0))


# --- OYUN FONKSİYONLARI ---

# Sadece oyuncu girdisini işleyen fonksiyon (olay bazlı)
def handle_player_input(event):
    global player_direction, is_moving, animation_timer, player_rect

    if not is_moving and event.type == pygame.KEYDOWN:
        target_x, target_y = player_rect.x, player_rect.y
        moved = False

        if event.key in [pygame.K_w, pygame.K_UP]:
            player_direction = 'up'
            target_y -= TILE_SIZE
            moved = True
        elif event.key in [pygame.K_s, pygame.K_DOWN]:
            player_direction = 'down'
            target_y += TILE_SIZE
            moved = True
        elif event.key in [pygame.K_a, pygame.K_LEFT]:
            player_direction = 'left'
            target_x -= TILE_SIZE
            moved = True
        elif event.key in [pygame.K_d, pygame.K_RIGHT]:
            player_direction = 'right'
            target_x += TILE_SIZE
            moved = True

        if moved:
            target_rect = pygame.Rect(target_x, target_y, TILE_SIZE, TILE_SIZE)
            collision = any(target_rect.colliderect(pad[0]) for pad in lily_pad_rects)
            if not (0 <= target_x < WIDTH and 0 <= target_y < HEIGHT):
                collision = True
            if not collision:
                player_rect.topleft = target_rect.topleft
                is_moving = True
                animation_timer = pygame.time.get_ticks()
                move_sound.play()


# Her karede çalışan oyun mantığı ve çizim fonksiyonu
def update_and_draw_game_world():
    global game_state, is_moving, mosquito_visible

    # --- OYUN MANTIĞI GÜNCELLEMELERİ (Her karede çalışır) ---

    # Yılan Hareketi ve Animasyonu
    for snake in snakes:
        # Yılanın dikey hareketi
        if snake['direction'] == 'up':
            snake['rect'].y -= snake_speed
            if snake['rect'].y <= snake['start_y'] - snake_move_range:
                snake['direction'] = 'down'
        else:  # direction is 'down'
            snake['rect'].y += snake_speed
            if snake['rect'].y >= snake['start_y'] + snake_move_range:
                snake['direction'] = 'up'

        # Yılan Animasyon Mantığı (Sprite'ı sürekli yatayda çevirme)
        current_time = pygame.time.get_ticks()
        if current_time - snake['flip_timer'] > FLIP_INTERVAL:
            snake['current_sprite_index'] = (snake['current_sprite_index'] + 1) % 2  # 0 ve 1 arasında geçiş yap
            snake['flip_timer'] = current_time

    # Kurbağa Animasyon Mantığı
    if is_moving and pygame.time.get_ticks() - animation_timer > ANIMATION_DURATION:
        is_moving = False

    # Çarpışma Kontrolü
    for snake in snakes:
        if player_rect.colliderect(snake['rect']):
            game_state = 'lose_screen'
            return  # Çarpışma olduğunda çizim yapmadan çık

    if mosquito_visible and player_rect.colliderect(mosquito_rect):
        game_state = 'win_screen'
        mosquito_visible = False
        return  # Kazandığında çizim yapmadan çık

    # --- ÇİZİM (Her karede çalışır) ---
    for x in range(0, WIDTH, TILE_SIZE):
        for y in range(0, HEIGHT, TILE_SIZE):
            screen.blit(water_tile_img, (x, y))

    for rect, image in lily_pad_rects:
        screen.blit(image, rect.topleft)

    if is_moving:
        player_image = frog_images['moving'][player_direction]
    else:
        player_image = frog_images['still'][player_direction]
    screen.blit(player_image, player_rect.topleft)

    # Yılanları hareket yönüne göre ve animasyonlu olarak çiz
    for snake in snakes:
        # Hangi yöne baktığını belirle (hareket yönü)
        direction_sprites = snake_animation_sprites[snake['direction']]
        # Animasyon indeksine göre doğru sprite'ı seç
        current_snake_img = direction_sprites[snake['current_sprite_index']]
        screen.blit(current_snake_img, snake['rect'].topleft)

    if mosquito_visible:
        screen.blit(mosquito_img, mosquito_rect.topleft)


# --- OYUN DÖNGÜSÜ ---
clock = pygame.time.Clock()
running = True
reset_game()  # Oyun başlatıldığında yılanları ve kurbağayı sıfırla

while running:
    # --- 1. OLAY YÖNETİMİ (Sadece Girdi) ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

        # Menü tıklama mantığı
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if game_state == 'start_menu':
                play_button = pygame.Rect(WIDTH / 2 - 100, HEIGHT / 2, 200, 80)
                if play_button.collidepoint(event.pos):
                    reset_game()  # Oyuna başlarken oyunu sıfırla
                    game_state = 'playing'
            elif game_state in ['win_screen', 'lose_screen']:
                play_again_button = pygame.Rect(WIDTH / 2 - 150, HEIGHT / 2, 300, 80)
                if play_again_button.collidepoint(event.pos):
                    reset_game()  # Yeniden oynarken oyunu sıfırla
                    game_state = 'playing'

        # Oyuncu girdisini oyun oynanırken işle
        if game_state == 'playing':
            handle_player_input(event)

    # --- 2. GÜNCELLEME VE ÇİZİM (Her Karede) ---
    if game_state == 'playing':
        update_and_draw_game_world()
    elif game_state == 'start_menu':
        show_start_menu()
    elif game_state == 'win_screen':
        show_win_screen()
    elif game_state == 'lose_screen':
        show_lose_screen()

    pygame.display.flip()
    clock.tick(60)

# --- ÇIKIŞ ---
pygame.quit()
sys.exit()