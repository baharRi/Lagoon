import pygame

from global_settings import SOUND_DIR
_cache = {}

def play(name, volume=1.0):
    if name not in _cache: 
        _cache[name] = None
        for ext in (".wav", ".ogg"):
            path = SOUND_DIR / (name + ext)
            if path.exists():
                _cache[name] = pygame.mixer.Sound(path)
                break
            if _cache[name] is None:
                print(f"Warning: missing sound file for {name} (looked in {SOUND_DIR.resolve()})")

    sound = _cache[name]
    if sound is not None:
        sound.set_volume(volume)
        sound.play()