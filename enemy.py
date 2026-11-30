import pygame
import random

from entity import Entity
from global_settings import (
    TILE_SIZE, FPS,
    BAR_BG_COLOR, BAR_FILL_COLOR
    )
from items import ITEM_TYPES

class Enemy(Entity):
    SPRITE_PREFIX = "enemy"
    TOUCH_DAMAGE = 10
    SPEED = 1.5
    VIEW_RANGE = 6 * TILE_SIZE
    ALERT_SECS = 3 #how long till entity loses sight
    DROPS = {"potion": 0.4}

    #hp bar
    BAR_WIDTH = 32
    BAR_HEIGHT = 4

    def __init__(self, col, row):
        super().__init__()
        self.place_at(col, row)
        self.target = None #last seen location of player
        self.alert_frames = 0

    def can_see(self, player, walls):
        start, end = self.rect.center, player.rect.center
        if pygame.Vector2(start).distance_to(end) > self.VIEW_RANGE:
            return False
        return not any(wall.clipline(start, end) for wall in walls)

    def update(self, player, walls):
        super().update()
        if not self.alive:
            return

        #knockback
        if self.knockback_frames > 0:
            self.knockback_frames -=1
            facing = self.facing
            self.move(self.knockback.x, self.knockback.y, walls, speed=self.KNOCKBACK_SPEED)
            self.facing = facing
            return
        
        #looking for player
        if self.can_see(player, walls):
            self.target = player.rect.center
            self.alert_frames = self.ALERT_SECS * FPS
        elif self.target is not None:
            self.alert_frames -=1 
            if self.alert_frames <= 0:
                self.target = None #loses chase

        #move towards last known pos
        if self.target is not None: 
            offset = pygame.Vector2(self.target) - pygame.Vector2(self.rect.center)
            if offset.length() <= self.SPEED:
                self.target = None #nothing there
            else:
                self.move(offset.x, offset.y, walls)

        if self.rect.colliderect(player.rect):
            player.take_damage(self.TOUCH_DAMAGE)

    def roll_drops(self):
        drops = []
        for item_type, chance in self.DROPS.items():
            if random.random() < chance:
                item = ITEM_TYPES[item_type](0,0)
                item.rect.center = self.rect.center
                item.dropped = True
                drops.append(item)
        return drops

    def draw(self, surface):
        super().draw(surface)

        if self.alive and self.health < self.MAX_HEALTH:
            x = self.rect.centerx - self.BAR_WIDTH // 2
            y = self.rect.top - 8
            fraction = self.health / self.MAX_HEALTH
            pygame.draw.rect(surface, BAR_BG_COLOR, (x, y, self.BAR_WIDTH, self.BAR_HEIGHT))
            pygame.draw.rect(surface, BAR_FILL_COLOR, (x, y, int(self.BAR_WIDTH * fraction), self.BAR_HEIGHT))
    