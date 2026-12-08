#reading a json map and building the layout
import json
from pathlib import Path
import pygame

from enemy import Enemy
from global_settings import TILE_SIZE, FLOOR_COLOR, WARP_COLOR, SHOW_WARPS
from items import ITEM_TYPES
from nature import Tree
from npc import NPC

_wall_image = None

def wall_image():
    global _wall_image
    if _wall_image is None:
        _wall_image = pygame.image.load("assets/environment/wall.png").convert()
    return _wall_image


def load_map(path):
    data = json.loads(path.read_text())
    tiles = data["tiles"]

    walls = []
    for row, line in enumerate(tiles): #TODO: update these fors
        for col, char in enumerate(line):
            if char == "#": 
                walls.append(pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    
    trees = [Tree(t["x"], t["y"]) for t in data.get("trees", [])]
    walls += [tree.rect for tree in trees]

    warps = [
        (pygame.Rect(w["x"] * TILE_SIZE, w["y"] * TILE_SIZE, TILE_SIZE, TILE_SIZE), w)
        for w in data.get("warps", [])
    ]

    enemies = [Enemy(e["x"], e["y"]) for e in data.get("enemies", [])]

    items = []
    for entry in data.get("items", []):
        item_class = ITEM_TYPES.get(entry["type"])
        if item_class is None:
            print(f"Warning: unknown item type '{entry['type']}' in {path.stem}")
        else:
            items.append(item_class(entry["x"], entry["y"]))

    npcs = [NPC(e["x"], e["y"], e["sprite"], e["name"], e["lines"]) for e in data.get("npcs", [])]

    #draw the map
    background = pygame.Surface((len(tiles[0]) * TILE_SIZE, len(tiles) * TILE_SIZE))
    background.fill(FLOOR_COLOR)

    for wall in walls: 
        background.blit(wall_image(), wall)

    if SHOW_WARPS:
        for rect, _ in warps:
            pygame.draw.rect(background, WARP_COLOR, rect, 3)

    return {"walls": walls, "trees": trees, "warps": warps, "start": data["start"], "background": background, "enemies": enemies, "items": items, "npcs": npcs}

#load the json files
def load_all_maps():
    maps = {path.stem: load_map(path) for path in sorted(Path("maps").glob("*.json"))}

    for name, map_data in maps.items():
        for _, warp in map_data["warps"]:
            if warp["to"] not in maps:
                print(f"Warning: Warp in {name} points to unknown map {warp['to']}")
    return maps