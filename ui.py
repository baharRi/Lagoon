import pygame
from global_settings import BAR_BORDER_COLOR 

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 28)
        self.big_font = pygame.font.Font(None, 72)
        self.screen_overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        self.screen_overlay.fill((20, 20, 30, 200))

    def wrap_text(self, text, max_width):
        lines, current = [], ""
        for word in text.split(" "):
            test = (current + " " + word).strip()
            if self.font.size(test)[0] <= max_width:
                current = test
            else:
                lines.append(current)
                current = word
        lines.append(current)
        return lines

    def draw_dialogue(self, npc, index): #TODO: make this prettier
        surface = self.screen
        box = pygame.Rect(20, surface.get_height() - 150, surface.get_width() - 40, 130)
        box_surface = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(box_surface, (20, 20, 30, 200), box, border_radius=8)
        pygame.draw.rect(box_surface, BAR_BORDER_COLOR, box, 3, border_radius=8)
        surface.blit(box_surface, (0, 0))
        name = self.font.render(npc.name, True, BAR_BORDER_COLOR)
        surface.blit(name, (box.x + 16, box.y + 10))

        y = box.y + 40
        for line in self.wrap_text(npc.lines[index], box.width - 32):
            surface.blit(self.font.render(line, True, (255, 255, 255)), (box.x + 16, y))
            y += 24

        hint = self.font.render("Press F", True, (150, 150, 150))
        surface.blit(hint, hint.get_rect(bottomright=(box.right - 12, box.bottom - 8)))

    def draw_game_over(self):
        self.screen.blit(self.screen_overlay, (0, 0)) #TODO: prettier died screen
        title = self.big_font.render("You died", True, (255, 255, 255))
        hint = self.font.render("Press R to restart or Esc to quit", True, (200, 200, 200))
        center = self.screen.get_rect().center
        self.screen.blit(title, title.get_rect(center=(center[0], center[1] - 20)))
        self.screen.blit(hint, hint.get_rect(center=(center[0], center[1] + 30)))