import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Set up the game window
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Catch the Fruit!")

# Colors
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
RED = (255, 0, 0)

# Player (basket) properties
BASKET_WIDTH = 100
BASKET_HEIGHT = 50
basket_x = WINDOW_WIDTH // 2 - BASKET_WIDTH // 2
basket_y = WINDOW_HEIGHT - 60

# Fruit properties
FRUIT_SIZE = 30
fruit_x = random.randint(0, WINDOW_WIDTH - FRUIT_SIZE)
fruit_y = 0
FRUIT_SPEED = 5

# Game variables
score = 0
clock = pygame.time.Clock()
game_font = pygame.font.Font(None, 36)

def draw_game():
    window.fill(WHITE)
    
    # Draw basket
    pygame.draw.rect(window, BLUE, (basket_x, basket_y, BASKET_WIDTH, BASKET_HEIGHT))
    
    # Draw fruit
    pygame.draw.rect(window, RED, (fruit_x, fruit_y, FRUIT_SIZE, FRUIT_SIZE))
    
    # Draw score
    score_text = game_font.render(f"Score: {score}", True, (0, 0, 0))
    window.blit(score_text, (10, 10))
    
    pygame.display.update()

# Game loop
running = True
while running:
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
    # Move basket with arrow keys
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and basket_x > 0:
        basket_x -= 7
    if keys[pygame.K_RIGHT] and basket_x < WINDOW_WIDTH - BASKET_WIDTH:
        basket_x += 7
        
    # Move fruit down
    fruit_y += FRUIT_SPEED
    
    # Check if fruit is caught
    if (basket_x < fruit_x + FRUIT_SIZE and 
        basket_x + BASKET_WIDTH > fruit_x and 
        basket_y < fruit_y + FRUIT_SIZE and 
        basket_y + BASKET_HEIGHT > fruit_y):
        score += 1
        fruit_y = 0
        fruit_x = random.randint(0, WINDOW_WIDTH - FRUIT_SIZE)
        FRUIT_SPEED += 0.2  # Increase difficulty
        
    # Check if fruit is missed
    if fruit_y > WINDOW_HEIGHT:
        fruit_y = 0
        fruit_x = random.randint(0, WINDOW_WIDTH - FRUIT_SIZE)
        
    # Draw everything
    draw_game()
    
    # Control game speed
    clock.tick(60)

# Quit game
pygame.quit()
sys.exit()
