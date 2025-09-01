import pygame
import random

# Constants
MAX_TUBES = 100
FLOPPY_RADIUS = 10
TUBE_WIDTH = 80
TUBE_HEIGHT = 200
TUBE_GAP = 150
GRAVITY = 0.5
JUMP_STRENGTH = -6

# Enum for game states
MENU, GAMEPLAY, GAMEOVER = "MENU", "GAMEPLAY", "GAMEOVER"

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (169, 169, 169)

# Initialize pygame
pygame.init()

class Game:
    def __init__(self):
        self.screen_width = 800
        self.screen_height = 450
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Classic Game: Floppy Bird")
        self.clock = pygame.time.Clock()

        self.game_state = MENU
        self.pause = False
        self.score = 0
        self.hi_score = 0

        self.floppy = self.create_floppy()
        self.floppy_velocity = 0
        self.tubes = self.create_tubes()

        self.tube_speed = 2

        # Load assets
        self.background = pygame.image.load("latar.png")
        self.tube_image = pygame.image.load("pipa.png").convert_alpha()
        self.menu_background = pygame.image.load("main menu.png")
        self.floppy_image = pygame.image.load("bird.png").convert_alpha()
        self.pip_sound = pygame.mixer.Sound("pip.mp3")
        self.backsound = pygame.mixer.Sound("backsound.mp3")
        pygame.mixer.Sound.set_volume(self.backsound, 0.5)
        self.backsound.play(-1)

    def create_floppy(self):
        return {
            "position": pygame.Vector2(80, self.screen_height / 2 - FLOPPY_RADIUS),
            "radius": FLOPPY_RADIUS,
        }

    def create_tubes(self):
        tubes = []
        for i in range(MAX_TUBES):
            x_pos = 400 + 280 * i
            y_pos = random.randint(-self.screen_height // 4, 0)
            top_tube = pygame.Rect(x_pos, y_pos, TUBE_WIDTH, TUBE_HEIGHT)
            bottom_tube = pygame.Rect(x_pos, y_pos + TUBE_HEIGHT + TUBE_GAP, TUBE_WIDTH, TUBE_HEIGHT)
            tubes.append((top_tube, bottom_tube, True))  # True indicates the tube is active
        return tubes

    def reset_game(self):
        self.score = 0
        self.floppy = self.create_floppy()
        self.floppy_velocity = 0
        self.tubes = self.create_tubes()
        self.game_state = GAMEPLAY

    def update_gameplay(self):
        # Apply gravity
        self.floppy_velocity += GRAVITY
        self.floppy["position"].y += self.floppy_velocity

        # Move tubes
        for i, (top_tube, bottom_tube, active) in enumerate(self.tubes):
            top_tube.x -= self.tube_speed
            bottom_tube.x -= self.tube_speed

            # Check for scoring
            if top_tube.right < self.floppy["position"].x and active:
                self.score += 50
                self.tubes[i] = (top_tube, bottom_tube, False)
                if self.score > self.hi_score:
                    self.hi_score = self.score

        # Check for collisions
        floppy_rect = pygame.Rect(
            self.floppy["position"].x - self.floppy_image.get_width() // 2,
            self.floppy["position"].y - self.floppy_image.get_height() // 2,
            self.floppy_image.get_width(),
            self.floppy_image.get_height(),
        )

        for top_tube, bottom_tube, _ in self.tubes:
            if floppy_rect.colliderect(top_tube) or floppy_rect.colliderect(bottom_tube):
                self.game_state = GAMEOVER
                return

        # Check if the floppy hits the ground or goes out of bounds
        if self.floppy["position"].y > self.screen_height or self.floppy["position"].y < 0:
            self.game_state = GAMEOVER

    def draw_gameplay(self):
        self.screen.blit(self.background, (0, 0))
        self.screen.blit(
            self.floppy_image,
            (self.floppy["position"].x - self.floppy_image.get_width() // 2, 
             self.floppy["position"].y - self.floppy_image.get_height() // 2),
        )

        for top_tube, bottom_tube, _ in self.tubes:
            self.screen.blit(self.tube_image, (top_tube.x, top_tube.y))
            self.screen.blit(self.tube_image, (bottom_tube.x, bottom_tube.y))

        score_text = pygame.font.Font(None, 36).render(f"SCORE: {self.score:04}", True, YELLOW)
        hi_score_text = pygame.font.Font(None, 36).render(f"HI-SCORE: {self.hi_score:04}", True, YELLOW)
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(hi_score_text, (10, 50))

    def draw_menu(self):
        self.screen.blit(self.menu_background, (0, 0))
        title_text = pygame.font.Font(None, 48).render("CLASSIC GAME: FLOPPY BIRD", True, BLACK)
        instruction_text = pygame.font.Font(None, 36).render("PRESS [ENTER] TO PLAY", True, BLACK)
        self.screen.blit(title_text, (self.screen_width // 2 - title_text.get_width() // 2, 150))
        self.screen.blit(instruction_text, (self.screen_width // 2 - instruction_text.get_width() // 2, 250))

    def draw_gameover(self):
        self.screen.blit(self.menu_background, (0, 0))
        gameover_text = pygame.font.Font(None, 48).render("GAME OVER", True, BLACK)
        instruction_text = pygame.font.Font(None, 36).render("PRESS [ENTER] TO PLAY AGAIN", True, BLACK)
        self.screen.blit(gameover_text, (self.screen_width // 2 - gameover_text.get_width() // 2, 150))
        self.screen.blit(instruction_text, (self.screen_width // 2 - instruction_text.get_width() // 2, 250))

    def run(self):
        running = True
        while running:
            self.screen.fill(WHITE)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if self.game_state == GAMEPLAY and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.floppy_velocity = JUMP_STRENGTH
                        self.pip_sound.play()

            if self.game_state == MENU:
                if pygame.key.get_pressed()[pygame.K_RETURN]:
                    self.reset_game()
                self.draw_menu()

            elif self.game_state == GAMEPLAY:
                self.update_gameplay()
                self.draw_gameplay()

            elif self.game_state == GAMEOVER:
                if pygame.key.get_pressed()[pygame.K_RETURN]:
                    self.reset_game()
                self.draw_gameover()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
