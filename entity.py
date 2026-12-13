
import pygame
from pathlib import Path

from global_settings import TILE_SIZE
import sounds

class Entity: 
    SIZE = TILE_SIZE - 4
    SPEED = 2
    MAX_HEALTH = 50
    INVINCIBLE_FRAMES = 30
    SPRITE_PREFIX = None
    KNOCKBACK_SPEED = 4
    KNOCKBACK_FRAMES = 10
    WALK_FRAME_TIME = 8

    def __init__(self):
        self.rect = pygame.Rect(0, 0, self.SIZE - 8, self.SIZE // 2)
        self.pos = pygame.Vector2(self.rect.topleft) #exact fractal pos of entity
        self.health = self.MAX_HEALTH
        self.invincible_frames = 0
        self.facing = "front"
        self.images = {}
        self.hit_images = {}
        self.knockback = pygame.Vector2(0, 0)
        self.knockback_frames = 0

        self.walk_images = {}
        self.walk_hit_images = {}
        self.moving = False
        self.anim_timer = 0

        self.load_sprites()

    @property
    def sprite_rect(self):
        #where the sprite is drawn: bottom-center on the feet hitbox
        return self.images[self.facing].get_rect(midbottom=self.rect.midbottom)

    def load_sprites(self):
        if self.SPRITE_PREFIX is None:
            return
        for direction in {"front", "back", "left", "right"}:
            pattern = "assets/{0}/{0}_{1}_walk{2}.png"
            path = f"assets/{self.SPRITE_PREFIX}/{self.SPRITE_PREFIX}_{direction}.png"
            frames, hit_frames = [], []
            while Path(pattern.format(self.SPRITE_PREFIX, direction, len(frames))).exists():
                frame = pygame.image.load(pattern.format(self.SPRITE_PREFIX, direction, len(frames))).convert_alpha()
                frame = pygame.transform.scale(frame, (self.SIZE, self.SIZE))
                frames.append(frame)
                hit_frames.append(pygame.mask.from_surface(frame).to_surface(
                    setcolor=(255, 255, 255, 110), unsetcolor=(0, 0, 0, 0)
                ))
                self.walk_images[direction] = frames
                self.walk_hit_images[direction] = hit_frames
            image = pygame.image.load(path).convert_alpha()
            image = pygame.transform.scale(image, (self.SIZE, self.SIZE))
            self.images[direction] = image
            self.hit_images[direction] = pygame.mask.from_surface(self.images[direction]).to_surface(
                setcolor=(255, 255, 255, 110), unsetcolor=(0, 0, 0, 0)
            )

    @property
    def alive(self): 
        return self.health > 0
    
    def place_at(self, col, row):
        self.rect.midbottom = (col * TILE_SIZE + 4, row * TILE_SIZE + 4)
        self.pos.update(self.rect.topleft)
    
    def take_damage(self, amount, source_pos=None):
        if self.invincible_frames > 0 or not self.alive:
            return
        self.health = max(0, self.health - amount)
        self.invincible_frames = self.INVINCIBLE_FRAMES
        sounds.play(f"{self.SPRITE_PREFIX}hurt")
        if source_pos is not None:
            away = pygame.Vector2(self.rect.center) - pygame.Vector2(source_pos)
            if away.length_squared() > 0:
                self.knockback = away
                self.knockback_frames = self.KNOCKBACK_FRAMES

    def heal(self, amount):
        if self.alive:
            self.health = min(self.MAX_HEALTH, self.health + amount)

    def update(self):
        if self.invincible_frames > 0:
            self.invincible_frames -= 1

        if self.moving:
            self.anim_timer +=1
        else:
            self.anim_timer = 0
        self.moving = False

    def draw(self, surface):
        walk = self.walk_images.get(self.facing)
        flashing = self.alive and self.invincible_frames > 0 and (self.invincible_frames // 5) % 2 == 0

        if walk and self.anim_timer > 0:
            i = (self.anim_timer // self.WALK_FRAME_TIME) % len(walk)
            image = self.walk_hit_images[self.facing][i] if flashing else walk[i]
        else:
            image = self.hit_images[self.facing] if flashing else self.images[self.facing]
        surface.blit(image, self.sprite_rect)
        #image = self.images[self.facing]
        #if self.alive and self.invincible_frames > 0 and (self.invincible_frames // 5) % 2 == 0:
        #    image = self.hit_images[self.facing]
        #surface.blit(image, self.rect)

    def move(self, dx, dy, walls, speed=None):
        direction = pygame.Vector2(dx, dy)
        if direction.length_squared() > 0:
            self.moving = True
            direction = direction.normalize() * self.SPEED

        #x axis, horizontal
        self.pos.x += direction.x
        self.rect.x = round(self.pos.x)
        if direction.x > 0:
            self.facing = "right"
        elif direction.x < 0:
            self.facing = "left"
        for wall in walls:
            if self.rect.colliderect(wall):
                if direction.x > 0:
                    self.rect.right = wall.left
                elif direction.x < 0:
                    self.rect.left = wall.right
                self.pos.x = self.rect.x
        
        #y axis, vertical
        self.pos.y += direction.y
        self.rect.y = round(self.pos.y)
        if direction.y > 0:
            self.facing = "front"
        elif direction.y < 0:
            self.facing = "back"
        for wall in walls:
            if self.rect.colliderect(wall):
                if direction.y > 0:
                    self.rect.bottom = wall.top
                elif direction.y < 0:
                    self.rect.top = wall.bottom
                self.pos.y = self.rect.y