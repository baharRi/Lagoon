import pygame
import sounds

from player import Player
from global_settings import (
    FPS,
    TILE_SIZE
)
from level import load_all_maps
from ui import UI


VIEW_WIDTH = 25 * TILE_SIZE
VIEW_HEIGHT = 18 * TILE_SIZE
FULLSCREEN = False

#setting up
########################

pygame.init()
flags = pygame.SCALED | (pygame.FULLSCREEN if FULLSCREEN else 0)
screen = pygame.display.set_mode((VIEW_WIDTH, VIEW_HEIGHT), flags)
pygame.display.set_caption("Lagoon")
clock = pygame.time.Clock()
ui = UI(screen)

#camera following the player
def get_camera(player, map_size):
    map_w, map_h = map_size
    x = player.rect.centerx - VIEW_WIDTH // 2
    y = player.rect.centery - VIEW_HEIGHT // 2
    x = max(0, min(x, map_w - VIEW_WIDTH))
    y = max(0, min(y, map_h - VIEW_HEIGHT))
    return pygame.Rect(x, y, VIEW_WIDTH, VIEW_HEIGHT)

#opens a map and spawns player
def start_map(maps, player, name, col=None, row=None):
    map_data = maps[name]
    if col is None: 
        col, row = map_data["start"]
    player.place_at(col, row)
    return map_data

def new_game():
    global player, MAPS
    MAPS = load_all_maps()
    player = Player()
    return start_map(MAPS, player, "map1")

def find_talkable_npc(player, current_map):
    for npc in current_map["npcs"]:
        if npc.in_talk_range(player):
            return npc
    return None

def pick_up_items(player, current_map):
    for item in current_map["items"][:]:
        if player.rect.colliderect(item.rect) and player.inventory.add(item):
            current_map["items"].remove(item)

#return the map the player is in after this frame (the same one unless they hit a warp)
def check_warps(maps, player, current_map):
    for rect, warp in current_map["warps"]:
        if player.rect.colliderect(rect) and warp["to"] in maps:
            return start_map(maps, player, warp["to"], warp.get("to_x"), warp.get("to_y"))
    return current_map

#game state
########################

current_map = new_game()
state = "playing"
dialogue_npc = None
dialogue_index = 0
game_over_timer = 0

WORLD_W = max(m["background"].get_width() for m in MAPS.values())
WORLD_H = max(m["background"].get_height() for m in MAPS.values())
world = pygame.Surface((WORLD_W, WORLD_H))

#game loop
########################

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if state == "playing":

                if event.key == pygame.K_j:
                    player.take_damage(10)
                elif event.key == pygame.K_k:
                    player.heal(10)
                elif pygame.K_1 <= event.key <= pygame.K_8:
                    player.inventory.select(event.key - pygame.K_1)
                elif event.key == pygame.K_e:
                    player.use_item()
                elif event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif event.key == pygame.K_f:
                    for npc in current_map["npcs"]:
                        if npc.in_talk_range(player):
                            npc.face(player)
                            dialogue_npc = npc
                            dialogue_index = 0
                            state = "dialogue"
                            break
            
            elif state == "dialogue":
                if event.key in (pygame.K_f, pygame.K_RETURN, pygame.K_SPACE):
                    dialogue_index += 1
                    if dialogue_index >= len(dialogue_npc.lines):
                        state = "playing"
                        dialogue_npc = None

            elif state == "game_over":
                if event.key == pygame.K_r:
                    current_map = new_game()
                    state = "playing"
                    game_over_timer = 0
                elif event.key == pygame.K_ESCAPE:
                    running = False
        
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button ==  1:
            player.attack(current_map["enemies"])

    if state != "dialogue": #paused during dialogue
        for e in current_map["enemies"]:
            if not e.alive:
                current_map["items"].extend(e.roll_drops())
                sounds.play("death")
        current_map["enemies"] = [e for e in current_map["enemies"] if e.alive]

        if player.alive:
            dx, dy = player.read_input()
            player.move(dx, dy, current_map["walls"])

            for item in current_map["items"][:]:
                if player.rect.colliderect(item.rect) and player.inventory.add(item):
                    current_map["items"].remove(item)

        else:
            game_over_timer += 1
            if game_over_timer >= FPS:
                state = "game_over"

        current_map = check_warps(MAPS, player, current_map)

        #updating so enemy follows player
        for enemy in current_map["enemies"]:
            enemy.update(player, current_map["walls"])
        player.update()
    
    #drawing everything
    ########################

    camera = get_camera(player, current_map["background"].get_size())
    world.blit(current_map["background"], camera.topleft, camera)

    drawables = current_map["enemies"] + current_map["items"] + current_map["npcs"] + [player]
    for thing in sorted(drawables, key=lambda t:t.rect.bottom):
        if thing.rect.colliderect(camera):
            thing.draw(world)
    world.blit(current_map["foreground"], camera.topleft, camera)
    
    if state == "playing":
        for npc in current_map["npcs"]:
            if npc.in_talk_range(player):
                npc.draw_prompt(world)

    screen.blit(world, (0, 0), camera)
    player.draw_health_bar(screen)
    player.inventory.draw(screen)

    if state == "dialogue":
        ui.draw_dialogue(dialogue_npc, dialogue_index)
    elif state == "game_over":
        ui.draw_game_over()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()