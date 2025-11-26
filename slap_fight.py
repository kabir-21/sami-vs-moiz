#!/usr/bin/env python3
"""
Sami v/s Moiz - A 1v1 Fighting Game
A simple 2D fighting game where you slap your opponent!
"""

import pygame
import sys
import random
import os

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
GROUND_Y = 500
GRAVITY = 0.5
JUMP_VELOCITY = -15
MOVE_SPEED = 5
SLAP_SPEED = 8.5
SLAP_LIFETIME = 2000  # milliseconds
MAX_HEALTH = 100
SLAP_DAMAGE = 20

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (50, 100, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

# Game states
STATE_HOME = "home"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game_over"


class Fighter:
    """Represents a fighter in the game"""
    
    def __init__(self, x, y, color, sprite_img=None, is_ai=False, name="Fighter"):
        self.x = x
        self.y = y
        self.width = 100  # Increased width for better visibility
        self.height = 150  # Increased height to match sprite
        self.color = color
        self.sprite_img = sprite_img
        self.is_ai = is_ai
        self.name = name
        
        self.velocity_y = 0
        self.on_ground = True
        self.health = MAX_HEALTH
        self.hit_flash = 0  # Frames remaining for hit flash effect
        self.has_active_slap = False  # Track if fighter has an active slap
        
        # AI timers
        self.ai_move_timer = 0
        self.ai_jump_timer = 0
        self.ai_attack_timer = 0
        self.ai_direction = 0
    
    def move(self, dx):
        """Move fighter horizontally"""
        self.x += dx
        # Keep within screen bounds
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x))
    
    def jump(self):
        """Make fighter jump"""
        if self.on_ground:
            self.velocity_y = JUMP_VELOCITY
            self.on_ground = False
    
    def update(self):
        """Update fighter physics"""
        # Apply gravity
        if not self.on_ground:
            self.velocity_y += GRAVITY
            self.y += self.velocity_y
        
        # Check ground collision
        if self.y >= GROUND_Y - self.height:
            self.y = GROUND_Y - self.height
            self.velocity_y = 0
            self.on_ground = True
        
        # Update hit flash
        if self.hit_flash > 0:
            self.hit_flash -= 1
    
    def take_damage(self, damage):
        """Apply damage to fighter"""
        self.health -= damage
        self.hit_flash = 10
        if self.health < 0:
            self.health = 0
    
    def draw(self, screen):
        """Draw fighter on screen"""
        # Draw sprite if available
        if self.sprite_img:
            sprite_to_draw = self.sprite_img
            
            # Apply red tint for hit flash effect
            if self.hit_flash > 0:
                # Create a red-tinted version
                sprite_to_draw = sprite_to_draw.copy()
                red_overlay = pygame.Surface((self.width, self.height))
                red_overlay.fill(RED)
                red_overlay.set_alpha(128)
                sprite_to_draw.blit(red_overlay, (0, 0))
            
            screen.blit(sprite_to_draw, (self.x, self.y))
        else:
            # Fallback to colored rectangle
            color = self.color
            if self.hit_flash > 0:
                color = RED
            
            pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height))
            # Draw simple face
            pygame.draw.circle(screen, WHITE, (int(self.x + self.width // 2), int(self.y + 20)), 15)
    
    def get_rect(self):
        """Get fighter's bounding rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Slap:
    """Represents a slap projectile"""
    
    def __init__(self, x, y, direction, slap_img=None, owner=None):
        self.x = x
        self.y = y
        self.direction = direction  # 1 for right, -1 for left
        self.speed = SLAP_SPEED
        self.radius = 20
        self.slap_img = slap_img
        self.spawn_time = pygame.time.get_ticks()
        self.owner = owner  # Fighter who threw this slap
    
    def update(self):
        """Update slap position"""
        self.x += self.speed * self.direction
    
    def is_expired(self):
        """Check if slap should be removed"""
        elapsed = pygame.time.get_ticks() - self.spawn_time
        return elapsed > SLAP_LIFETIME or self.x < -50 or self.x > SCREEN_WIDTH + 50
    
    def draw(self, screen, slap_img_flipped=None):
        """Draw slap on screen"""
        if self.slap_img:
            # Use flipped sprite for left-moving slaps (direction == -1)
            sprite_to_use = slap_img_flipped if self.direction == -1 and slap_img_flipped else self.slap_img
            # Draw slap image without rotation
            rect = sprite_to_use.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(sprite_to_use, rect)
        else:
            # Draw simple white circle
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius)
    
    def get_rect(self):
        """Get slap's bounding rectangle"""
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)


class Game:
    """Main game class"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Sami v/s Moiz")
        self.clock = pygame.time.Clock()
        self.state = STATE_HOME
        
        # Load assets
        self.load_assets()
        
        # Game variables
        self.selected_fighter = None  # 1 or 2
        self.player = None
        self.ai = None
        self.slaps = []
        self.winner = None
        
        # Fonts
        self.title_font = pygame.font.Font(None, 72)
        self.large_font = pygame.font.Font(None, 48)
        self.medium_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
    
    def load_assets(self):
        """Load game assets with fallbacks"""
        # Load full player sprites (increased width for better visibility)
        self.sami_sprite = self.load_image("assets/sami_player.png", (100, 150))
        self.moiz_sprite = self.load_image("assets/moiz_player.png", (100, 150))
        
        # Load face sprites for selection screen
        self.fighter1_face = self.load_image("assets/fighter1_face.png", (40, 40))
        self.fighter2_face = self.load_image("assets/fighter2_face.png", (40, 40))
        self.slap_sprite = self.load_image("assets/hand_slap.png", (60, 60))
        
        # Create flipped version of slap sprite for left-moving slaps
        if self.slap_sprite:
            self.slap_sprite_flipped = pygame.transform.flip(self.slap_sprite, True, False)
        else:
            self.slap_sprite_flipped = None
        
        # Load background
        self.background = self.load_image("assets/wall.jpg", (SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # Load sounds
        self.slap_sound = self.load_sound("assets/sound/slap.mp3")
        self.sami_hit_sound = self.load_sound("assets/sound/moiz.mp3")
        self.moiz_hit_sound = self.load_sound("assets/sound/sami.mp3")
    
    def load_image(self, path, size=None):
        """Load an image with error handling"""
        try:
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                if size:
                    img = pygame.transform.scale(img, size)
                return img
        except:
            pass
        return None
    
    def load_sound(self, path):
        """Load a sound with error handling"""
        try:
            if os.path.exists(path):
                return pygame.mixer.Sound(path)
        except:
            pass
        return None
    
    def reset_game(self):
        """Reset game for new round"""
        # Create fighters based on selection
        if self.selected_fighter == 1:
            player_sprite = self.sami_sprite
            player_name = "SAMI"
            ai_sprite = self.moiz_sprite
            ai_name = "MOIZ"
        else:
            player_sprite = self.moiz_sprite
            player_name = "MOIZ"
            ai_sprite = self.sami_sprite
            ai_name = "SAMI"
        
        self.player = Fighter(100, GROUND_Y - 150, BLUE, player_sprite, is_ai=False, name=player_name)
        self.ai = Fighter(600, GROUND_Y - 150, RED, ai_sprite, is_ai=True, name=ai_name)
        self.slaps = []
        self.winner = None
        self.state = STATE_PLAYING
    
    def update_ai(self):
        """Simple AI behavior"""
        self.ai.ai_move_timer += 1
        self.ai.ai_jump_timer += 1
        self.ai.ai_attack_timer += 1
        
        # Random movement every 60 frames
        if self.ai.ai_move_timer >= 60:
            self.ai.ai_move_timer = 0
            self.ai.ai_direction = random.choice([-1, 0, 1])
        
        if self.ai.ai_direction != 0:
            self.ai.move(self.ai.ai_direction * MOVE_SPEED)
        
        # Random jump every 120 frames
        if self.ai.ai_jump_timer >= 120:
            self.ai.ai_jump_timer = random.randint(0, 60)
            if random.random() < 0.5:
                self.ai.jump()
        
        # Attack logic - only attack if no active slap
        if not self.ai.has_active_slap:
            distance = abs(self.player.x - self.ai.x)
            attack_condition = self.ai.ai_attack_timer >= 180 or (distance < 200 and self.ai.ai_attack_timer >= 90)
            
            if attack_condition:
                self.ai.ai_attack_timer = 0
                # AI always throws slap leftward (toward player)
                slap_x = self.ai.x
                slap_y = self.ai.y + self.ai.height // 2
                self.slaps.append(Slap(slap_x, slap_y, -1, self.slap_sprite, owner=self.ai))
                self.ai.has_active_slap = True
    
    def handle_collisions(self):
        """Handle all collision detection"""
        # Check slap hits
        for slap in self.slaps[:]:
            # Check if slap hits player
            if slap.direction == -1 and slap.get_rect().colliderect(self.player.get_rect()):
                self.player.take_damage(SLAP_DAMAGE)
                
                # Play slap sound
                if self.slap_sound:
                    self.slap_sound.play()
                
                # Play fighter-specific sound
                if self.player.name == "SAMI" and self.sami_hit_sound:
                    self.sami_hit_sound.play()
                elif self.player.name == "MOIZ" and self.moiz_hit_sound:
                    self.moiz_hit_sound.play()
                
                # Clear active slap flag for owner
                if slap.owner:
                    slap.owner.has_active_slap = False
                
                self.slaps.remove(slap)
                continue
            
            # Check if slap hits AI
            if slap.direction == 1 and slap.get_rect().colliderect(self.ai.get_rect()):
                self.ai.take_damage(SLAP_DAMAGE)
                
                # Play slap sound
                if self.slap_sound:
                    self.slap_sound.play()
                
                # Play fighter-specific sound
                if self.ai.name == "SAMI" and self.sami_hit_sound:
                    self.sami_hit_sound.play()
                elif self.ai.name == "MOIZ" and self.moiz_hit_sound:
                    self.moiz_hit_sound.play()
                
                # Clear active slap flag for owner
                if slap.owner:
                    slap.owner.has_active_slap = False
                
                self.slaps.remove(slap)
                continue
        
        # Prevent fighter overlap and crossing positions
        player_center = self.player.x + self.player.width // 2
        ai_center = self.ai.x + self.ai.width // 2
        
        # Calculate distance between centers
        distance = abs(player_center - ai_center)
        min_distance = (self.player.width + self.ai.width) // 2
        
        # If fighters are too close or overlapping, push them apart
        if distance < min_distance:
            # Determine push direction based on current positions
            if player_center < ai_center:
                # Player is on left, AI on right - maintain this order
                overlap = min_distance - distance
                self.player.x -= overlap // 2 + 1
                self.ai.x += overlap // 2 + 1
            else:
                # AI is on left, Player on right - maintain this order
                overlap = min_distance - distance
                self.ai.x -= overlap // 2 + 1
                self.player.x += overlap // 2 + 1
            
            # Keep within screen bounds
            self.player.x = max(0, min(SCREEN_WIDTH - self.player.width, self.player.x))
            self.ai.x = max(0, min(SCREEN_WIDTH - self.ai.width, self.ai.x))
    
    def check_game_over(self):
        """Check if game is over"""
        if self.player.health <= 0:
            self.winner = "AI"
            self.state = STATE_GAME_OVER
        elif self.ai.health <= 0:
            self.winner = "Player"
            self.state = STATE_GAME_OVER
    
    def draw_home(self):
        """Draw home screen"""
        self.screen.fill(BLACK)
        
        # Title
        title = self.title_font.render("Sami v/s Moiz", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        # Fighter selection boxes
        box_width = 200
        box_height = 250
        box1_x = SCREEN_WIDTH // 2 - box_width - 50
        box2_x = SCREEN_WIDTH // 2 + 50
        box_y = 200
        
        # Fighter A box
        color1 = YELLOW if self.selected_fighter == 1 else WHITE
        pygame.draw.rect(self.screen, color1, (box1_x, box_y, box_width, box_height), 3)
        
        # Draw Fighter A (SAMI) preview - use face sprite
        if self.fighter1_face:
            # Scale up face for preview
            preview = pygame.transform.scale(self.fighter1_face, (100, 100))
            face_rect = preview.get_rect(center=(box1_x + box_width // 2, box_y + 90))
            self.screen.blit(preview, face_rect)
        else:
            # Fallback to colored rectangle
            pygame.draw.rect(self.screen, BLUE, (box1_x + 75, box_y + 40, 50, 80))
        
        text_a = self.medium_font.render("SAMI", True, WHITE)
        text_a_rect = text_a.get_rect(center=(box1_x + box_width // 2, box_y + 170))
        self.screen.blit(text_a, text_a_rect)
        
        press_1 = self.small_font.render("Press 1", True, GRAY)
        press_1_rect = press_1.get_rect(center=(box1_x + box_width // 2, box_y + 210))
        self.screen.blit(press_1, press_1_rect)
        
        # Fighter B box
        color2 = YELLOW if self.selected_fighter == 2 else WHITE
        pygame.draw.rect(self.screen, color2, (box2_x, box_y, box_width, box_height), 3)
        
        # Draw Fighter B (MOIZ) preview - use face sprite
        if self.fighter2_face:
            # Scale up face for preview
            preview = pygame.transform.scale(self.fighter2_face, (100, 100))
            face_rect = preview.get_rect(center=(box2_x + box_width // 2, box_y + 90))
            self.screen.blit(preview, face_rect)
        else:
            # Fallback to colored rectangle
            pygame.draw.rect(self.screen, RED, (box2_x + 75, box_y + 40, 50, 80))
        
        text_b = self.medium_font.render("MOIZ", True, WHITE)
        text_b_rect = text_b.get_rect(center=(box2_x + box_width // 2, box_y + 170))
        self.screen.blit(text_b, text_b_rect)
        
        press_2 = self.small_font.render("Press 2", True, GRAY)
        press_2_rect = press_2.get_rect(center=(box2_x + box_width // 2, box_y + 210))
        self.screen.blit(press_2, press_2_rect)
        
        # Start button
        if self.selected_fighter:
            start_text = self.large_font.render("Press ENTER to Start", True, GREEN)
        else:
            start_text = self.large_font.render("Select a Fighter", True, GRAY)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, 500))
        self.screen.blit(start_text, start_rect)
    
    def draw_game(self):
        """Draw game screen"""
        # Draw background
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill(BLACK)
        
        # Draw ground
        pygame.draw.line(self.screen, WHITE, (0, GROUND_Y), (SCREEN_WIDTH, GROUND_Y), 3)
        
        # Draw fighters
        self.player.draw(self.screen)
        self.ai.draw(self.screen)
        
        # Draw slaps
        for slap in self.slaps:
            slap.draw(self.screen, self.slap_sprite_flipped)
        
        # Draw health bars
        self.draw_health_bar(50, 30, self.player.health, self.player.name, GREEN)
        self.draw_health_bar(550, 30, self.ai.health, self.ai.name, RED)
        
        # Draw controls hint
        hint = self.small_font.render("Arrows: Move/Jump | Space: Slap", True, GRAY)
        self.screen.blit(hint, (10, SCREEN_HEIGHT - 30))
    
    def draw_health_bar(self, x, y, health, label, color):
        """Draw a health bar"""
        max_width = 200
        height = 25
        
        # Background
        pygame.draw.rect(self.screen, GRAY, (x, y, max_width, height))
        
        # Health
        health_width = int((health / MAX_HEALTH) * max_width)
        pygame.draw.rect(self.screen, color, (x, y, health_width, height))
        
        # Border
        pygame.draw.rect(self.screen, WHITE, (x, y, max_width, height), 2)
        
        # Label
        label_text = self.small_font.render(f"{label}: {health}", True, WHITE)
        label_rect = label_text.get_rect(center=(x + max_width // 2, y + height // 2))
        self.screen.blit(label_text, label_rect)
    
    def draw_game_over(self):
        """Draw game over screen"""
        # Draw game in background
        self.draw_game()
        
        # Draw overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Draw result with winner's name
        if self.winner == "Player":
            winner_name = self.player.name.capitalize()
            result_text = self.title_font.render(f"{winner_name} Wins!", True, GREEN)
        else:
            winner_name = self.ai.name.capitalize()
            result_text = self.title_font.render(f"{winner_name} Wins!", True, RED)
        
        result_rect = result_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(result_text, result_rect)
        
        # Draw restart instruction
        restart_text = self.medium_font.render("Press R to Restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(restart_text, restart_rect)
    
    def handle_events(self):
        """Handle input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if self.state == STATE_HOME:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.selected_fighter = 1
                    elif event.key == pygame.K_2:
                        self.selected_fighter = 2
                    elif event.key == pygame.K_RETURN and self.selected_fighter:
                        self.reset_game()
            
            elif self.state == STATE_PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        # Player throws slap - only if no active slap
                        if not self.player.has_active_slap:
                            # Player always throws slap rightward
                            slap_x = self.player.x + self.player.width
                            slap_y = self.player.y + self.player.height // 2
                            self.slaps.append(Slap(slap_x, slap_y, 1, self.slap_sprite, owner=self.player))
                            self.player.has_active_slap = True
            
            elif self.state == STATE_GAME_OVER:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.state = STATE_HOME
                        self.selected_fighter = None
        
        return True
    
    def update(self):
        """Update game logic"""
        if self.state == STATE_PLAYING:
            # Handle player input
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                self.player.move(-MOVE_SPEED)
            if keys[pygame.K_RIGHT]:
                self.player.move(MOVE_SPEED)
            if keys[pygame.K_UP]:
                self.player.jump()
            
            # Update fighters
            self.player.update()
            self.ai.update()
            
            # Update AI
            self.update_ai()
            
            # Update slaps
            for slap in self.slaps[:]:
                slap.update()
                if slap.is_expired():
                    # Clear active slap flag for owner when slap expires
                    if slap.owner:
                        slap.owner.has_active_slap = False
                    self.slaps.remove(slap)
            
            # Handle collisions
            self.handle_collisions()
            
            # Check game over
            self.check_game_over()
    
    def draw(self):
        """Draw current state"""
        if self.state == STATE_HOME:
            self.draw_home()
        elif self.state == STATE_PLAYING:
            self.draw_game()
        elif self.state == STATE_GAME_OVER:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


def main():
    """Entry point"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()

