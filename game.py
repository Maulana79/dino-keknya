# 1. Import Library
import pygame
import random
import os

# 2. Inisialisasi Game
pygame.init()
screen_width = 800
screen_height = 600
screen = pygame.display.set_mode((screen_width,screen_height))
pygame.display.set_caption("Game Dino")

# 2.1 Warna
white = (255,255,255)
green = (0,255,0)
black = (0,0,0)

# 2.2 Game Speed
game_speed = 11 

# 3 Load Game Assets
# 3.1 Font Setting
font = pygame.font.SysFont("Arial",20)

# 3.2 Load Images
dino_run1 = pygame.image.load("dino_chrome/resources/images/dino_run_left.png")
dino_run1 = pygame.transform.scale(dino_run1, (60, 60)) # Skala gambar dino lari kiri

dino_run2 = pygame.image.load("dino_chrome/resources/images/dino_run_right.png")
dino_run2 = pygame.transform.scale(dino_run2, (60, 60)) # Skala gambar dino lari kanan

dino_duck1 = pygame.image.load("dino_chrome/resources/images/dino_duck_left.png")
dino_duck1 = pygame.transform.scale(dino_duck1, (60, 40)) # Skala gambar dino nunduk kiri

dino_duck2 = pygame.image.load("dino_chrome/resources/images/dino_duck_right.png")
dino_duck2 = pygame.transform.scale(dino_duck2, (60, 40)) # Skala gambar dino nunduk kanan

dino_jump = pygame.image.load("dino_chrome/resources/images/dino_jump.png")
dino_jump = pygame.transform.scale(dino_jump, (60, 60)) # Skala gambar dino lompat

cactus_img = pygame.image.load("dino_chrome/resources/images/cactus.png")
cactus_img = pygame.transform.scale(cactus_img,(30,60)) # Skala gambar cactus

bullet_img = pygame.image.load("dino_chrome/resources/images/bullet.png")
bullet_img = pygame.transform.scale(bullet_img, (40, 10)) # Skal gambar peluru

ufo_img = pygame.image.load("dino_chrome/resources/images/ufo.png")
ufo_img = pygame.transform.scale(ufo_img, (120, 70)) # Skala gambar ufo

pterodactyl_up_img = pygame.image.load("dino_chrome/resources/images/pterodactyl_wing_up.png")
pterodactyl_up_img = pygame.transform.scale(pterodactyl_up_img, (70, 50)) # Skala gambar pterodactyl

pterodactyl_down_img = pygame.image.load("dino_chrome/resources/images/pterodactyl_wing_down.png")
pterodactyl_down_img = pygame.transform.scale(pterodactyl_down_img, (70, 50)) # Skala gambar pterodactyl

meteor_img = pygame.image.load("dino_chrome/resources/images/meteor.png")
meteor_img = pygame.transform.scale(meteor_img, (100, 150)) # Skala gambar meteor

# 3.3 Load Audio
pygame.mixer.init()
shoot_sound = pygame.mixer.Sound("dino_chrome/resources/audio/shoot.wav")
shoot_sound.set_volume(0.04)  # Menurunkan volume suara menjadi 4%

# Background Music
pygame.mixer.music.load("dino_chrome/resources/audio/backsound.ogg")
pygame.mixer.music.play(-1,0.0)
pygame.mixer.music.set_volume(0.25)

# 4 Inisialisasi Class and Score Function
# 4.1 Dino Class
class Dino:
    def __init__(self):
        self.x = 50
        self.y = screen_height - 60
        self.jump = False
        self.duck = False
        self.jump_height = 50
        self.velocity = 17
        self.last_shot_time = 0
        self.rect = pygame.Rect(self.x, self.y, 60, 60)
        self.shield = False
        self.double_points = False
        self.super_jump = False
        self.unlimited_ammo = False
        self.power_up_end_time = 0
        
        # Animasi Lari
        self.run_animation_frame = 0 # Untuk mengatur frame animasi lari
        self.run_frames = [dino_run1, dino_run2] # Frame animasi lari
        
        # Animasi Nunduk
        self.duck_animation_frame = 0 # Untuk mengatur frame animasi nunduk
        self.duck_frames = [dino_duck1, dino_duck2] # Frame animasi nunduk
        
        # Timer untuk animasi nunduk
        self.duck_animation_timer = 0 # Timer untuk mengubah animasi nunduk
            
    def can_shoot(self):
        """Cek apakah bisa menembak (setiap 5 detik)"""
        return pygame.time.get_ticks() - self.last_shot_time > 5000
    
    def activate_power_up(self, power_up):
        """Aktifkan power-up berdasarkan objek PowerUp."""
        if power_up.type == "UnlimitedAmmo":
            self.power_up_type = "UnlimitedAmmo"
            self.power_up_end_time = pygame.time.get_ticks() + 5000  # Aktif selama 5 detik
        elif power_up.type == "Shield":
            self.power_up_type = "Shield"
            self.power_up_end_time = pygame.time.get_ticks() + 5000
        elif power_up.type == "DoublePoints":
            self.power_up_type = "DoublePoints"
            self.power_up_end_time = pygame.time.get_ticks() + 5000
        elif power_up.type == "SuperJump":
            self.power_up_type = "SuperJump"
            self.power_up_end_time = pygame.time.get_ticks() + 5000
    
    def deactivate_power_up(self):
        self.unlimited_ammo = False
        self.shield = False
        self.double_points = False
        self.super_jump = False
        
    def check_power_up_expiry(self):
        if pygame.time.get_ticks() > self.power_up_end_time:
            self.deactivate_power_up()
    
    def draw(self):
        if self.jump:
            screen.blit(dino_jump, (self.x, self.y)) # Jika dino melompat gunakan gambar melompat
        elif self.duck:
            screen.blit(self.duck_frames[self.duck_animation_frame], (self.x, self.y)) # Jika dino nunduk gunakan gambar nunduk
        else:
            screen.blit(self.run_frames[self.run_animation_frame], (self.x, self.y)) # Jika bukan keduanya maka gunakan gambar lari
    
    def move(self):
        if self.jump:
            self.y -= self.velocity
            self.velocity -= 1.3
            if self.velocity < -17:
                self.jump = False
                self.velocity = 17
                self.y = screen_height - 60 # Kembali ke tanah
        elif self.duck: # Jika dino sedang nunduk, sesuaikan posisi y
            self.y = screen_height - 40 # Posisinya lebih rendah
        else:
            self.y = screen_height - 60 # Tetap di tanah
        self.rect.y = self.y
        
    def update_run_animation(self):
        """Memperbarui frame animasi lari dino setiap beberapa frame"""
        if not self.jump and not self.duck : # Hanya ubah animasi saat dino tidak melompat atau nunduk
            self.run_animation_frame = (self.run_animation_frame + 1) % len(self.run_frames)
    
    def update_duck_animation(self):
        if self.duck: # Jika dino nunduk, perbarui animasi
            # Cek timer untuk ganti frame nunduk
            current_time = pygame.time.get_ticks()
            if current_time - self.duck_animation_timer > 500: # Ganti frame setiap 500ms
                self.duck_animation_frame = (self.duck_animation_frame + 1) % len(self.duck_frames)
                self.duck_animation_timer = current_time

# 4.2 Cactus Class
class Cactus:
    def __init__(self, width=30, height=60):
        self.x = screen_width
        self.y = screen_height - 60
        self.width = 30
        self.height = 60 
        self.speed = game_speed
        self.rect = pygame.Rect(self.x, self.y, 30, 60)
    
    def draw(self):
        screen.blit(cactus_img,(self.x, self.y))
    
    def move(self):
        self.x -= self.speed
    
    def off_screen(self):
        return self.x < 0
    
# 4.3 Bullet Class
class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 10
        self.height = 5
        self.speed = 20

    def draw(self):
        screen.blit(bullet_img, (self.x, self.y))
    
    def move(self):
        self.x += self.speed
    
    def off_screen(self):
        return self.x > screen_width

# 4.4 Fungsi Skor
def display_score(score):
    score_text = font.render(f"Score: {score}", True, black)
    screen.blit(score_text, (10,10))

# 4.5 Ufo class
class Ufo:
    def __init__(self):
        self.x = screen_width
        self.y = random.randint(50, 150)
        self.width = 100
        self.height = 50
        self.speed = random.randint(5, 10) 
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self):
        screen.blit(ufo_img, (self.x, self.y))
    
    def move(self):
        self.x -= self.speed
        self.rect.x = self.x
        
    def off_screen(self):
        return self.x < -self.width
    
# 4.6 Bullet Indicator
def draw_cooldown_indicator(dino):
    current_time = pygame.time.get_ticks()
    time_left = max(0, 5000 - (current_time - dino.last_shot_time))
    cooldown_ratio = time_left / 5000
    
    # Gambar bar indicator cooldown
    pygame.draw.rect(screen, black, (screen_width - 110,20,100,10))
    pygame.draw.rect(screen, green, (screen_width - 110,20,100 * cooldown_ratio, 10))
    
    # Tampilkan teks
    cooldown_text = font.render(f"{int(time_left / 1000)}s", True, black)
    screen.blit(cooldown_text, (screen_width - 60, 30))

# 4.7 Game Over Screen
def game_over (score):
    game_over_text = font.render(f"Game Over! Skor Akhir: {score}", True, black)
    screen.blit(game_over_text, (screen_width // 2 - 150, screen_height // 2))
    
    pygame.mixer.music.stop()
    
    pygame.display.update()
    pygame.time.wait(2000)

# 4.8 PowerUp Class
class PowerUp:
    def __init__(self, type, y_pos):
        self.x = screen_width
        self.y = y_pos
        self.width = 30
        self.height = 30
        self.type = type
        self.speed = game_speed
        self.rect = pygame.Rect(self.x , self.y, self.width, self.height)
        self.spawn_time = pygame.time.get_ticks()
    
    def draw(self):
        if self.type == "UnlimitedAmmo":
            pygame.draw.rect(screen, (255, 0, 0), self.rect)
        elif self.type == "Shield":
            pygame.draw.rect(screen, (0, 0, 255), self.rect)
        elif self.type == "DoublePoints":
            pygame.draw.rect(screen, (0, 255, 0), self.rect)
        elif self.type == "SuperJump":
            pygame.draw.rect(screen, (255, 255, 0), self.rect)
    
    def move(self):
        self.x -= self.speed
        self.rect.x = self.x
    
    def off_screen(self):
        return self.x < 0
    
    def is_expired(self):
        """Cek apakah power-up sudah kadaluarsa"""
        return pygame.time.get_ticks() - self.spawn_time > 10000
    
# 4.9 Power Up Timer
def draw_power_up_timer(dino):
# Cek apakah ada power-up yang aktif (waktu power-up masih lebih besar dari waktu sekarang)
    if dino.power_up_end_time > pygame.time.get_ticks():
        time_left = (dino.power_up_end_time - pygame.time.get_ticks()) // 1000
        timer_text = font.render(f"Power-Up Time: {time_left}s", True, black)
        screen.blit(timer_text, (screen_width - 200, 40))  # Posisi ditampilkan sedikit lebih rendah agar tidak tumpang tindih

# 4.10 Pterodactyl Class
class Pterodactyl:
    def __init__(self):
        self.x = screen_width # Mulai dari kanan layar
        self.y = random.randint(50, 200) # Posisi acak di Y
        self.width = 100
        self.height = 50
        self.speed = random.randint (5, 10) # Kecepatan bergerak
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        # Animasi sayap
        self.wing_animation_frame = 0
        self.wing_frames = [pterodactyl_up_img, pterodactyl_down_img]
        
        self.animation_timer = 0
    
    def draw(self):
        screen.blit(self.wing_frames[self.wing_animation_frame], (self.x, self.y)) # Gambar pterodactyl dengan animasi sayap
    
    def move(self):
        self.x -= self.speed # Bergerak ke kiri
        self.rect.x = self.x
        
    def off_screen(self):
        return self.x < -self.width # Pterodactyl keluar dari layar
    
    def update_wing_animation(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.animation_timer > 200: # Mengganti frame setiap 200ms
            self.wing_animation_frame = (self.wing_animation_frame + 1) %len(self.wing_frames)
            self.animation_timer = current_time

# 4.11 Fungsi untuk memuat gambar dengan pengecekan error
def load_and_scale_image(image_path, width, height):
    if os.path.exists(image_path):  # Cek apakah file gambar ada
        image = pygame.image.load(image_path)
        return pygame.transform.scale(image, (width, height)) # Ubah ukuran background menyesuaikan layar
    else:
        print(f"Error: {image_path} tidak ditemukan.")
        return None

# 4.12 Class Meteor
class Meteor:
    def __init__(self, x_position, speed):
        self.image = meteor_img
        self.rect = self.image.get_rect()
        self.rect.x = x_position 
        self.rect.y = -50
        self.speed = speed
        
    def move(self):
        self.rect.y += self.speed
    
    def draw(self,screen):
        if self.image:
            screen.blit(self.image, (self.rect.x, self.rect.y))
        
    def off_screen(self):
        # Cek jika meteor keluar layar
        return self.rect.y > screen_height

# 5 Game Loop
def spawn_power_up():
    power_up_types = ["UnlimitedAmmo", "Shield", "DoublePoints", "SuperJump"]
    type = random.choice(power_up_types)
    y_pos = screen_height - 100  # Posisi Y power-up, cukup rendah agar dino bisa melompat ke sana
    return PowerUp(type, y_pos)

# Memuat gambar background
backgrounds = [
    load_and_scale_image("dino_chrome/resources/images/background1.jpg", screen_width, screen_height),
    load_and_scale_image("dino_chrome/resources/images/background2.jpg", screen_width, screen_height)
]

# Fungsi untuk mengganti background berdasarkan skor
def get_background_by_score(score):
    # Ganti background setiap skor mencapai kelipatan 25
    index = (score//25) % len(backgrounds) # Siklus mengganti background
    return backgrounds[index]

def game_loop(): 
    dino = Dino()
    cactuses = []
    bullets = []
    ufos = []
    pterodactyls = []
    power_ups = []
    meteors = []
    spawn_timer = 0 # Timer untuk spawn meteor
    clock = pygame.time.Clock()
    
    score = 0
    running = True
    
    level = 1
    if score >= level * 50:
        level += 1
        game_speed += 1
        
    background_x = 0 # Posisi awal background
    background_speed = 5 # Kecepatan gerak background
    
    while running:
        screen.fill(white) # Mengatur latar belakang supaya putih
        
        game_speed = 11 + (score // 10)
        
        # Hitung background berdasarkan skor
        background = get_background_by_score(score)
        
        if background is not None: # Cek apakah gambar berhasil dimuat
            screen.blit(background, (0, 0))
        
        # 5.1 Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not dino.jump and not dino.duck:
                    dino.jump = True
                if event.key == pygame.K_DOWN:
                    dino.duck = True
                    
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN:
                    dino.duck = False
                    
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and dino.can_shoot():
                    shoot_sound.play()  # Mainkan suara tembakan
                    
                    bullets.append(Bullet(dino.x + 60, dino.y + 15))
                    dino.last_shot_time = pygame.time.get_ticks()
                    
        # 5.2 Mengatur background
        background_x -= background_speed # Menggerakkan background ke kiri
        
        screen.blit(background, (background_x, 0))
        if background_x <= screen_width: # Jika background sudah mencapai posisi ujung kiri
            background_x = 0 # Mengembalikan posisi background ke posisi semula
        
        # 5.2 Menambahkan Cactus, Ufo, Pterodactyl, Power-Ups dan Meteor
        if random.randint(1, 60) == 1:
            cactuses.append(Cactus())
        
        if random.randint(1, 200) == 1:
            ufos.append(Ufo())
            
        if random.randint(1, 150) == 1:
            pterodactyls.append(Pterodactyl())
        
        if random.randint(1, 350) == 1:
            power_up = spawn_power_up()
            power_ups.append(power_up)
        
        spawn_timer += 1
        if spawn_timer > 150:
            x_position = random.randint(0, screen_width - 50)
            speed = random.randint(5, 10)
            meteors.append(Meteor(x_position, speed))
            spawn_timer = 0
        
        # 5.3 Menggerakkan dan Menggambar Cactus
        for cactus in cactuses [:]:
            cactus.move()
            cactus.draw()
            if cactus.off_screen():
                cactuses.remove(cactus)
                score += 1
        
        # 5.4 Menggerakkan dan Menggambar Ufo
        for ufo in ufos [:]:
            ufo.move()
            ufo.draw()
            if ufo.off_screen():
                ufos.remove(ufo)
                
        # 5.5 Menggerakkan dan Menggambar Pterodactyl
        for pterodactyl in pterodactyls [:]:
            pterodactyl.move()
            pterodactyl.update_wing_animation()
            pterodactyl.draw()
            if pterodactyl.off_screen():
                pterodactyls.remove(pterodactyl)
                
        # 5.6 Menggerakkan dan Menggambar Power Ups
        for power_up in power_ups[:]:
            power_up.move()
            power_up.draw()
            
            if power_up.off_screen():
                power_ups.remove(power_up)
            
        # 5.7 Periksa Tabrakan Dino dan Power-Up
        for power_up in power_ups[:]:
            if dino.rect.colliderect(power_up.rect):
                dino.activate_power_up(power_up)
                power_ups.remove(power_up)  # Hapus power-up setelah diambil
        
        # 5.8 Menggerakkan dan Menggambar Peluru
        for bullet in bullets[:]:
            bullet.move()
            bullet.draw()
            if bullet.off_screen():
                bullets.remove(bullet)
                
        # 5.9 Menggerakkan dan Menggambar Meteor
        for meteor in meteors[:]:
            meteor.move()
            meteor.draw(screen)
            
            if meteor.rect.colliderect(dino.rect):
                if not dino.shield:
                    game_over(score)
                    running = False
                else:
                    meteors.remove(meteor) # Hapus meteor jika dino memiliki tameng
                    
        # 5.10 Periksa Tabrakan Peluru dan Kaktus
        for bullet in bullets[:]:
            for cactus in cactuses[:]:
                if (bullet.x + bullet.width > cactus.x and bullet.x < cactus.x + cactus.width) and (bullet.y + bullet.height > cactus.y and bullet.y < cactus.y + cactus.height):
                    cactuses.remove(cactus)
                    bullets.remove(bullet)
                    score += 1
        
        # 5.11 Periksa Tabrakan Dino dan Kaktus
        for cactus in cactuses:
            if (dino.x + 40 > cactus.x and dino.x < cactus.x + cactus.width) and (dino.y + 40 > cactus.y):
                if not dino.shield:
                    game_over(score)
                    running = False
                
        # 5.12 Periksa Tabrakan Dino dan Ufo
        for ufo in ufos:
            if (dino.x + 40 > ufo.x and dino.x < ufo.x + ufo.width) and (dino.y + 40 > ufo.y and dino.y < ufo.y + ufo.height):
                if not dino.shield:
                    game_over(score)
                    running = False
        
        # 5.13 Periksa Tabrakan Dino dan Pterodactyl
        for pterodactyl in pterodactyls:
            if (dino.x + 40 > pterodactyl.x and dino.x < pterodactyl.x + pterodactyl.width) and (dino.y + 40 > pterodactyl.y and dino.y < pterodactyl.y + pterodactyl.height):
                if not dino.shield:
                    game_over(score)
                    running = False
        
        # 5.14 Menggerakkan Dino
        dino.move()
        dino.update_run_animation()
        dino.update_duck_animation()
        dino.check_power_up_expiry()
        dino.draw()
        
        # 5.15 Menampilkan Skor
        display_score(score)
        
        # 5.16 Menampilkan Waktu Power-Up yang Tersisa
        draw_power_up_timer(dino)
        
        # 5.17 Menampilkan Indicator Cooldown
        draw_cooldown_indicator(dino)
        
        # 5.1 Update Event
        pygame.display.update()
        clock.tick(30) # Mengatur FPS menjadi 30
        
    pygame.quit()

# 6 Start Game
game_loop()