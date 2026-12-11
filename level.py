from pathlib import Path

import pygame
import pytmx

from enemy import Enemy
from global_settings import TILE_SIZE, WARP_COLOR, SHOW_WARPS
from items import ITEM_TYPES
from npc import NPC


def load_map(path):
    tmx = pytmx.load_pygame(str(path))
    size = (tmx.width * TILE_SIZE, tmx.height * TILE_SIZE)

    background = pygame.Surface(size) #ground layers drawn under entities
    foreground = pygame.Surface(size, pygame.SRCALPHA) #layers drawn over entities
    walls, warps, enemies, items, npcs = [], [], [], [], []
    start = (1, 1)

    for layer in tmx.layers:
        if isinstance(layer, pytmx.TiledTileLayer):
            if not layer.visible:
                continue
            target = foreground if layer.name.startswith("above") else background
            for col, row, image in layer.tiles():
                target.blit(image, (col * TILE_SIZE, row * TILE_SIZE))

        elif isinstance(layer, pytmx.TiledObjectGroup):
            for obj in layer:
                col, row = int(obj.x // TILE_SIZE), int(obj.y // TILE_SIZE)
                props = obj.properties

                if layer.name == "collision":
                    walls.append(pygame.Rect(obj.x, obj.y, obj.width, obj.height))

                elif layer.name == "warps":
                    rect = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
                    warps.append((rect, dict(props))) #should hold "to", "to_x", "to_y"

                elif layer.name == "enemies":
                    enemies.append(Enemy(col, row))

                elif layer.name == "items":
                    item_class = ITEM_TYPES.get(props.get("item"))
                    if item_class is None:
                        print(f"Warning: unknown item '{props.get('type')}' in {path.stem}")
                    else:
                        items.append(item_class(col, row))

                elif layer.name == "npcs":
                    lines = [l.strip() for l in props["lines"].split("\n") if l.strip()]
                    npcs.append(NPC(col, row, props["sprite"], props["name"], lines))

                elif layer.name == "start":
                    start = (col, row)

    if SHOW_WARPS:
        for rect, _ in warps:
            pygame.draw.rect(background, WARP_COLOR, rect, 3)

    return {
        "walls": walls, "warps": warps, "start": start,
        "background": background, "foreground": foreground,
        "enemies": enemies, "items": items, "npcs": npcs,
    }


def load_all_maps():
    maps = {path.stem: load_map(path) for path in sorted(Path("maps").glob("*.tmx"))}
    for name, map_data in maps.items():
        for _, warp in map_data["warps"]:
            if warp.get("to") not in maps:
                print(f"Warning: warp in {name} points to unknown map '{warp.get('to')}'")
    return maps