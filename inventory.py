import pygame
import sounds
from global_settings import INV_BG_COLOR, INV_BORDER_COLOR, INV_SELECTED_COLOR

class Inventory:
    MAX_CAPACITY = 8
    SLOT_SIZE = 40

    def __init__(self):
        self.items = []
        self.selected = 0
        self.font = pygame.font.Font(None, 22)

    @property
    def selected_item(self):
        if self.selected < len(self.items):
            return self.items[self.selected]
        return None

    def add(self, item):
        #if stackable, merge
        if item.STACK > 1:
            for slot_item in self.items:
                if type(slot_item) is type(item) and slot_item.count < slot_item.STACK:
                    slot_item.count +=1
                    sounds.play("pickup")
                    return True
        if len(self.items) >= self.MAX_CAPACITY:
            return False
        self.items.append(item)
        sounds.play("pickup")
        return True

    def remove(self, item):
        self.items.remove(item)

    def consume(self, item): #for stacks
        item.count -=1 
        if item.count <= 0:
            self.remove(item)

    def select(self, index):
        if 0 <= index < self.MAX_CAPACITY:
            self.selected = index

    def draw(self, surface):
        x0 = 10
        y = surface.get_height() - self.SLOT_SIZE - 10
        for i in range(self.MAX_CAPACITY):
            slot = pygame.Rect(x0 + i * (self.SLOT_SIZE + 6), y, self.SLOT_SIZE, self.SLOT_SIZE)
            pygame.draw.rect(surface, INV_BG_COLOR, slot)
            if i < len(self.items):
                icon = self.items[i].icon
                surface.blit(icon, icon.get_rect(center=slot.center))
                item = self.items[i]
                if item.count > 1:
                    label = self.font.render(str(item.count), True, (255, 255, 255))
                    surface.blit(label, label.get_rect(bottomright=(slot.right - 4, slot.bottom - 2)))
            border = INV_SELECTED_COLOR if i == self.selected else INV_BORDER_COLOR
            pygame.draw.rect(surface, border, slot, 3)