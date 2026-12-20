import os
import sys
import pygame

def _assets_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, "assets")

    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

HEAVY_PATH = os.path.join(ASSETS_DIR, "SF-Pro-Rounded-Heavy.otf")
SEMIBOLD_PATH = os.path.join(ASSETS_DIR, "SF-Pro-Rounded-Semibold.otf")

def heavy(size):
    return pygame.font.Font(HEAVY_PATH, size)

def semibold(size):
    return pygame.font.Font(SEMIBOLD_PATH, size)