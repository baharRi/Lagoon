from entity import Entity
from global_settings import TILE_SIZE
import pygame

class NPC(Entity):
    INTERACT_RANGE = TILE_SIZE

    def __init__(self, col, row, sprite, name, lines):
        self.SPRITE_PREFIX = sprite
        super().__init__()
        self.place_at(col, row)
        self.name = name
        self.lines = lines

        font = pygame.font.Font(None, 20)
        text = font.render("F to talk", True, (255, 255, 255))
        self.prompt = pygame.Surface((text.get_width() + 10, text.get_height() + 6), pygame.SRCALPHA)
        self.prompt.blit(text, (5, 3))

    def in_talk_range(self, player):
        reach = self.rect.inflate(2 * self.INTERACT_RANGE, 2 * self.INTERACT_RANGE)
        return reach.colliderect(player.rect)

    #facing the player
    def face(self, player):
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        if abs(dx) > abs(dy):
            self.facing = "right" if dx > 0 else "left"
        else:
            self.facing = "front" if dy > 0 else "back"

    def draw_prompt(self, surface):
        pos = self.prompt.get_rect(midbottom=(self.rect.centerx, self.rect.top - 6))
        surface.blit(self.prompt, pos)
