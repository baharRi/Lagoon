import pygame
import json
from pathlib import Path
import sounds

from enemy import Enemy
from player import Player
from nature import Tree
from npc import NPC
from global_settings import (
    FPS,
    TILE_SIZE, 
    FLOOR_COLOR, WARP_COLOR,
)
from items import ITEM_TYPES

#setting up
pygame.init()

VIEW_WIDTH = 25 * TILE_SIZE
VIEW_HEIGHT = 18 * TILE_SIZE
FULLSCREEN = False
SHOW_WARPS = True

flags = pygame.SCALED | (pygame.FULLSCREEN if FULLSCREEN else 0)

screen = pygame.display.set_mode((VIEW_WIDTH, VIEW_HEIGHT), flags)
pygame.display.set_caption("Lagoon")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 28)
big_font = pygame.font.Font(None, 72)
overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
overlay.fill((0, 0, 0, 160))

wall_image = pygame.image.load("assets/environment/wall.png").convert()

#reading a json map and building the layout
def load_map(path):
    data = json.loads(path.read_text())
    tiles = data["tiles"]

    walls = []
    for row, line in enumerate(tiles): #TODO: update these fors 
        for col, char in enumerate(line):
            if char == "#": 
                walls.append(pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    trees = []
    for tree in data.get("trees", []):
        tree = Tree(tree["x"], tree["y"])
        trees.append(tree)
        walls.append(tree.rect)

    warps = []
    for warp in data.get("warps", []):
        rect = pygame.Rect(warp["x"] * TILE_SIZE, warp["y"] * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        warps.append((rect, warp))

    enemies = []
    for enemy in data.get("enemies", []):
        enemies.append(Enemy(enemy["x"], enemy["y"]))

    items = []
    for entry in data.get("items", []):
        item_class = ITEM_TYPES.get(entry["type"])
        if item_class is None:
            print(f"Unknown item type")
        else:
            items.append(item_class(entry["x"], entry["y"]))

    npcs = [NPC(e["x"], e["y"], e["sprite"], e["name"], e["lines"]) for e in data.get("npcs", [])]

    #draw the map
    background = pygame.Surface((len(tiles[0]) * TILE_SIZE, len(tiles) * TILE_SIZE))
    background.fill(FLOOR_COLOR)

    for wall in walls: 
        background.blit(wall_image, wall)

    if SHOW_WARPS:
        for rect, _ in warps:
            pygame.draw.rect(background, WARP_COLOR, rect, 3)

    return {"walls": walls, "trees": trees, "warps": warps, "start": data["start"], "background": background, "enemies": enemies, "items": items, "npcs": npcs}

#camera following the player
def get_camera(player, map_size):
    map_w, map_h = map_size
    x = player.rect.centerx - VIEW_WIDTH // 2
    y = player.rect.centery - VIEW_HEIGHT // 2
    x = max(0, min(x, map_w - VIEW_WIDTH))
    y = max(0, min(y, map_h - VIEW_HEIGHT))
    return pygame.Rect(x, y, VIEW_WIDTH, VIEW_HEIGHT)

#load the json files
def load_all_maps():
    return {path.stem: load_map(path) for path in sorted(Path("maps").glob("*.json"))}

MAPS = load_all_maps()
for name, map_data in MAPS.items():
    for _, warp in map_data["warps"]:
        if warp["to"] not in MAPS:
            print(f"Warning: Warp in {name} points to unknown map {warp['to']}")

#opens a map and spawns player
def start_map(name, col=None, row=None):
    map_data = MAPS[name]
    if col is None: 
        col, row = map_data["start"]
    player.place_at(col, row)
    return map_data

def new_game():
    global player, MAPS
    MAPS = load_all_maps()
    player = Player()
    return start_map("map1")

current_map = new_game()
state = "playing"
dialogue_npc = None
dialogue_index = 0
game_over_timer = 0

WORLD_W = max(m["background"].get_width() for m in MAPS.values())
WORLD_H = max(m["background"].get_height() for m in MAPS.values())
world = pygame.Surface((WORLD_W, WORLD_H))

def wrap_text(text, font, max_width):
    lines, current = [], ""
    for word in text.split(" "):
        test = (current + " " + word).strip()
        if font.size(test)[0] <= max_width:
            current = test
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines

def draw_dialogue(surface, npc, index): #TODO: make this prettier
    box = pygame.Rect(20, surface.get_height() - 150, surface.get_width() - 40, 130)
    pygame.draw.rect(surface, (20, 20, 30), box)
    pygame.draw.rect(surface, (220, 180, 60), box, 3)

    name = font.render(npc.name, True, (220, 180, 60))
    surface.blit(name, (box.x + 16, box.y + 10))

    y = box.y + 40
    for line in wrap_text(npc.lines[index], font, box.width - 32):
        surface.blit(font.render(line, True, (255, 255, 255)), (box.x + 16, y))
        y += 24

    hint = font.render("Press F", True, (150, 150, 150))
    surface.blit(hint, hint.get_rect(bottomright=(box.right - 12, box.bottom - 8)))

#game loop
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
                elif event.key == pygame.k_ESCAPE:
                    running = False
        
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button ==  1:
            player.attack(current_map["enemies"])

    if state != "dialogue":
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

        #warps
        for rect, warp in current_map["warps"]:
            if player.rect.colliderect(rect) and warp["to"] in MAPS:
                current_map = start_map(warp["to"], warp.get("to_x"), warp.get("to_y"))
                break

        #updating so enemy follows player
        for enemy in current_map["enemies"]:
            enemy.update(player, current_map["walls"])

        player.update()
    
    #drawing everything
    camera = get_camera(player, current_map["background"].get_size())
    world.blit(current_map["background"], camera.topleft, camera)

    drawables = current_map["trees"] + current_map["enemies"] + current_map["items"] + current_map["npcs"] + [player]
    for thing in sorted(drawables, key=lambda t:t.rect.bottom):
        if thing.rect.colliderect(camera):
            thing.draw(world)
    
    if state == "playing":
        for npc in current_map["npcs"]:
            if npc.in_talk_range(player):
                npc.draw_prompt(world)

    screen.blit(world, (0, 0), camera)
    player.draw_health_bar(screen)
    player.inventory.draw(screen)

    if state == "dialogue":
        draw_dialogue(screen, dialogue_npc, dialogue_index)

    if state == "game_over":
        screen.blit(overlay, (0, 0)) #TODO: prettier died screen
        title = big_font.render("You died", True, (255, 255, 255))
        hint = font.render("Press R to restart or Esc to quit", True, (200, 200, 200))
        center = screen.get_rect().center
        screen.blit(title, title.get_rect(center=(center[0], center[1] - 20)))
        screen.blit(hint, hint.get_rect(center=(center[0], center[1] + 30)))


    pygame.display.flip()
    clock.tick(FPS)

pygame.quit() #TODO: main is getting long, split into multiple files