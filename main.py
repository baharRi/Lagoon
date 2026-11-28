import pygame
import json
from pathlib import Path

from enemy import Enemy
from player import Player
from nature import Tree
from global_settings import (
    FPS,
    TILE_SIZE, 
    FLOOR_COLOR, WARP_COLOR,
)
from items import ITEM_TYPES

#setting up
pygame.init()

screen = pygame.display.set_mode((25 * TILE_SIZE, 18 * TILE_SIZE))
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
    for row, line in enumerate(tiles):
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

    #draw the map
    background = pygame.Surface((len(tiles[0]) * TILE_SIZE, len(tiles) * TILE_SIZE))
    background.fill(FLOOR_COLOR)

    for wall in walls: 
        background.blit(wall_image, wall)
    for rect, _ in warps:
        pygame.draw.rect(background, WARP_COLOR, rect, 3)

    return {"walls": walls, "trees": trees, "warps": warps, "start": data["start"], "background": background, "enemies": enemies, "items": items}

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
game_over_timer = 0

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

            elif state == "game_over":
                if event.key == pygame.K_r:
                    current_map = new_game()
                    state = "playing"
                    game_over_timer = 0
                elif event.key == pygame.k_ESCAPE:
                    running = False
        
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button ==  1:
            player.attack(current_map["enemies"])

    current_map["enemies"] = [e for e in current_map["enemies"] if e.alive]

    if player.alive:
        dx, dy = player.read_input()
        player.move(dx, dy, current_map["walls"])

        for item in current_map["items"][:]:
            if player.rect.colliderect(item.rect) and player.inventory.add(item):
                current_map["items"].remove(item)

    else:                                                   # NEW
        game_over_timer += 1                                # NEW
        if game_over_timer >= FPS:                          # NEW
            state = "game_over"                             # NEW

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
    screen.blit(current_map["background"], (0, 0))

    drawables = current_map["trees"] + current_map["enemies"] + current_map["items"] + [player]
    for thing in sorted(drawables, key=lambda t:t.rect.bottom):
        thing.draw(screen)
    player.draw_health_bar(screen)
    player.inventory.draw(screen)

    if state == "game_over":
        screen.blit(overlay, (0, 0))
        title = big_font.render("You died", True, (255, 255, 255))
        hint = font.render("Press R to restart or Esc to quit", True, (200, 200, 200))
        center = screen.get_rect().center
        screen.blit(title, title.get_rect(center=(center[0], center[1] - 20)))
        screen.blit(hint, hint.get_rect(center=(center[0], center[1] + 30)))


    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()