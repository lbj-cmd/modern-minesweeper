from random import randint, uniform, choice
from time import time, ctime
from math import cos, sin, radians
from os.path import join
from os import name
from sys import exit
import pygame
import threading
import queue
import gc
import psutil
import pickle
import os
import logging

# Configure logging
logging.basicConfig(filename='minesweeper.log', level=logging.INFO, 
                    format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s')

if name == 'nt':
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(2) # avoid windows auto rescaling to make visible the entire window on low resolutions screens

# Constants -------------------------------------------------------------------

TILE_SIZE = 40

COLOR = (228, 218, 167) # color for all ui elements

BKG1 = (25, 27, 45) # background colors
BKG2 = (23, 25, 40)

BKGR1 = (57, 59, 80) # background colors for revealed tiles
BKGR2 = (53, 55, 75)

PURPLE = (160, 32, 240, 255) # particles colors with alpha values
RED = (255, 0, 0, 255)

TILE_HOVERED_COLOR = (248, 238, 187)

ADJACENTS = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))

# Levels and Themes configurations --------------------------------------------

levels = {
    'map'  : {1: 10, 2: 15, 3: 25, 4: 40},
    'win'  : {1: 400, 2: 600, 3: 750, 4: 800},
    'tile' : {1: 40, 2: 40, 3: 30, 4: 20},
    'mines': {1: 12, 2: 35, 3: 100, 4: 250}
}

themes = {
    0: {
        'colors': {1: 'blue', 2: 'green', 3: 'red', 4: 'darkblue', 5: 'darkred', 6: 'purple', 7: 'black', 8:'darkgray'},
        'size': {40: 25, 30: 20, 20: 12},
        'flag': 'flag.png',
        'name': 'theme',
        'font': 'JetBrainsMono-SemiBold.ttf'
        },
    1: {
        'colors': {1: 'yellow', 2: 'orange', 3: 'orangered', 4: 'red3', 5: 'darkred', 6: 'lightgray', 7: 'darkgray', 8: 'black'},
        'size': {40: 18, 30: 15, 20: 9},
        'flag': 'flag2.png',
        'letters': {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5:'V', 6:'VI', 7:'VII', 8: 'VI\nII'},
        'name': 'main theme'
        },
    2: {
        'name': 'classic theme'
        },
    3: {
        'flag': 'flag2.png',
        'colors': {1: 'LightBlue', 2: 'DeepSkyBlue', 3: 'DodgerBlue', 4: 'SteelBlue', 5: 'MediumSlateBlue', 6: 'DarkSlateBlue', 7: 'MediumPurple', 8: 'DarkSlateGray'}
        },
    4: {
        'colors': {1: 'blue4', 2: 'green4', 3: 'red3', 4: 'darkblue', 5: 'darkred', 6: 'purple3', 7: 'black', 8: 'darkgray'}
        },
    5: {
        'colors': {1: 'yellow', 2: 'orange', 3: 'orangered', 4: 'red3', 5: 'darkred', 6: 'lightgray', 7: 'darkgray', 8: 'black'},
        'flag': 'flag2.png'
        },
    6: {
        'size': {40: 18, 30: 15, 20: 9},
        'flag': 'flag2.png',
        'letters': {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5:'V', 6:'VI', 7:'VII', 8: 'VI\nII'}
        }
    }

# Thread Communication Queues
logic_request_queue = queue.Queue()  # Main -> Logic
logic_response_queue = queue.Queue() # Logic -> Main
resource_queue = queue.Queue()       # Resource requests
performance_queue = queue.Queue()    # Performance data

# Global Game State
class GameState:
    def __init__(self):
        self.Map = None
        self.rows = 0
        self.cols = 0
        self.current_mines = 0
        self.first_click = True
        self.game_over = False
        self.safe_tile = None
        self.start_time = 0
        self.final_time = 0
        self.particles = []
        self.screen_shake = False
        self.screen_shake_timer = 0
        self.show_starting_tile = True
        self.sound = True
        self.key_timer = 0
        self.current_difficulty = 'medium'
        self.WIN_SIZE = [600, 635]
        self.TILE_SIZE = 40

# Utils functions -------------------------------------------------------------

def blit_center(dst, src, center, *args, **kwargs):
    dst.blit(src, (center[0] - src.get_width()/2, center[1] - src.get_height()/2), *args, **kwargs)


def load_sound(name, volume=1):
    s = pygame.mixer.Sound(join('asset', 'sounds', name))
    s.set_volume(volume)
    return s


def get_color(x, y, color1, color2):
    if x % 2 == 0:
        if y % 2 == 0:
            return color1
        else:
            return color2
    else:
        if y % 2 == 0:
            return color2
        else:
            return color1


def create_numbers(theme):
    numbers = {}
    for tile_size in levels['tile'].values():
        numbers[tile_size] = {}
        font = pygame.font.Font(join('asset', 'font', theme['font']), theme['size'][tile_size])
        for nb in range(1, 9):
            numbers[tile_size][nb] = font.render(str(nb) if not 'letters' in theme else theme['letters'][nb], True, theme['colors'][nb])
    return numbers


def load_theme(theme):
    global flag_img, numbers
    flag_img = themes[theme]['flag_img']
    numbers = themes[theme]['numerals']


def create_theme_preview(theme):
    surface = pygame.Surface((120, 120))
    surface.blit(r.theme_preview_bkg, (0, 0))
    blit_center(surface, theme['numerals'][40][1], (20, 20))
    blit_center(surface, theme['numerals'][40][2], (60, 20))
    blit_center(surface, theme['numerals'][40][3], (60, 60))
    blit_center(surface, theme['flag_img'],       (100, 60))
    blit_center(surface, r.mine_img,             (100, 100))
    return surface

# load ressources -------------------------------------------------------------

class RessourceManager():
    def __init__(self):
        self.font = pygame.font.Font(join('asset', 'font', 'JetBrainsMono-SemiBold.ttf'), 25)
        self.font_small = pygame.font.Font(join('asset', 'font', 'JetBrainsMono-SemiBold.ttf'), 20)
        
        self.mine_img = pygame.image.load(join('asset', 'images', 'mine.png')).convert_alpha()
        
        self.reload_img = pygame.transform.scale(pygame.image.load(join('asset', 'icons', 'reload_icon.png')), (25, 25)).convert_alpha()
        self.settings_icon = pygame.transform.scale(pygame.image.load(join('asset', 'icons', 'settings_icon.png')), (22, 22)).convert_alpha()
        self.flag_icon = pygame.image.load(join('asset', 'icons', 'flag_icon.png')).convert_alpha()
        self.time_icon =  pygame.transform.scale(pygame.image.load(join('asset', 'icons', 'time_icon.png')), (20, 23)).convert_alpha()
        
        self.theme_preview_bkg = pygame.image.load(join('asset', 'logos', 'theme_preview_bkg.png')).convert()
        
        self.refresh_sound = load_sound('refresh.mp3', 0.2)
        self.click_sound = load_sound('click_sound.wav', 0.6)
        self.exp_sound = load_sound('explosion_sound.wav')
        self.flag_sound = load_sound('flag_sound.wav', 0.2)
        self.unflag_sound = load_sound('unflag_sound.wav', 0.5)
        self.win_sound = load_sound('win_sound.wav', 0.9)

r = RessourceManager()

# pre-load themes
for theme in themes:
    if theme != 0:
        for opt in themes[0]:
            if not opt in themes[theme]:
                themes[theme][opt] = themes[0][opt]
        name = 'theme '+str(theme) if themes[theme]['name'] == 'theme' else themes[theme]['name']
        themes[theme]['name_rendered'] = r.font_small.render(name, True, COLOR)
        themes[theme]['numerals'] = create_numbers(themes[theme])
        themes[theme]['flag_img'] = pygame.image.load(join('asset', 'images', themes[theme]['flag'])).convert_alpha()
        themes[theme]['img'] = create_theme_preview(themes[theme])

load_theme(1) # load the main theme

# Tile class ------------------------------------------------------------------

class Tile():
    __slots__ = ('x', 'y', 'type', 'revealed', '_flaged', 'color', 'particle_nb', 'particle_color', 'neighbours')
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.type = None
        self.revealed = False
        self._flaged = False
        self.color = get_color(x, y, BKG1, BKG2)
        self.particle_nb = 0
        self.particle_color = PURPLE
        self.neighbours = []
    
    @property
    def flaged(self):
        return self._flaged
    
    @flaged.setter
    def flaged(self, value: bool):
        global game_state
        if value and not self._flaged:
            game_state.current_mines -= 1
        elif not value and self._flaged:
            game_state.current_mines += 1
        self._flaged = value
        
    def set_type(self, type):
        self.type = type
        self.particle_color = RED if self.type == -1 else PURPLE
    
    def set_difficulty(self, diff):
        self.particle_nb = self.get_particles_nb(diff)
    
    def reveal(self):
        self.revealed = True
        if self.flaged:
            self.flaged = False
        self.color = get_color(self.x, self.y, BKGR1, BKGR2)
        particles = []
        for i in range(self.particle_nb):
            particles.append(Particle((self.x * game_state.TILE_SIZE + game_state.TILE_SIZE // 2, 
                                      self.y * game_state.TILE_SIZE + game_state.TILE_SIZE // 2), 
                                     self.particle_color))
        return particles
    
    def get_particles_nb(self, diff):
        if self.type != -1:
            return 30 if diff != 4 else 20
        elif diff < 3:
            return 100
        elif diff == 3:
            return 40
        else:
            return 20
    
    def get_neighbours(self, Map, cols, rows):
        neighbours = []
        for (x, y) in ADJACENTS:
            if 0 <= self.x + x <= cols-1 and 0 <= self.y + y <= rows-1:
                neighbours.append(Map[self.y + y][self.x + x])
        return neighbours

# Particle class --------------------------------------------------------------

class Particle():
    __slots__ = ('rect', 'speed', 'color', 'image', 'cos', 'sin', 'alpha')
    def __init__(self, center, color):
        # This will be updated based on actual difficulty in logic thread
        dc_diff_nb = 1
        if dc_diff_nb == 3:
            m = 0.8
        elif dc_diff_nb == 4:
            m = 0.7
        else:
            m = 1
        
        width = randint(4, 10) * m
        self.speed = randint(8, 12) * m
        
        self.rect = pygame.Rect(*center, width, width)
        self.color = color
        self.image = pygame.Surface((width, width))
        self.image.fill(self.color)
        angle = radians(randint(-180, 180))
        self.cos = cos(angle)
        self.sin = sin(angle)
        self.alpha = 255
        
    def update(self, dt):
        self.rect.x += self.cos * self.speed
        self.rect.y += self.sin * self.speed
        self.speed -= 0.7
        self.alpha -= 15
        if self.speed <= 0 or self.alpha <= 0:
            return True
        return False
        
    def render(self, surf):
        self.image.set_alpha(self.alpha)
        surf.blit(self.image, self.rect)

# Difficulty drop-down menu ---------------------------------------------------

class DifficultyChooser():
    current_diff = 'medium'
    def  __init__(self):
        c = COLOR
        self.images = {
            'easy':  r.font.render('easy', True, c),
            'medium': r.font.render('medium', True, c),
            'hard': r.font.render('hard', True, c),
            'extreme': r.font.render('extreme', True, c)
            }
        self.image = pygame.Surface((600, 35), pygame.SRCALPHA)
        self.rect = self.images['extreme'].get_rect()
        self.rect.inflate_ip(32, -2)
        self.rect.centery = 17
        self.rect.left = 3
        self.expanded = False
        self.triangle_points = tuple([(self.rect.right-10, self.rect.top+11), (self.rect.right-18, self.rect.top+11), (self.rect.right-14, self.rect.top+17)])
        self.diff_nb_dict = {'easy': 1, 'medium': 2, 'hard': 3, 'extreme': 4}
        self.opt_size = self.images['extreme'].get_rect().height
        self.options_name = ['easy', 'medium', 'hard', 'extreme']
        self.options = {}
        self.set_difficulty(self.current_diff)
        self.hovered_color = list(pygame.colordict.THECOLORS['navyblue'])
        self.hovered_color[3] = 200
        self.hovered = False
    
    @property
    def diff_nb(self):
        return self.diff_nb_dict[self.current_diff]
    
    def set_difficulty(self, diff):
        self.current_diff = diff
        self.options = {}
        index = 0
        for opt in self.options_name:
            if opt != diff:
                self.options[index] = {
                    'name': opt,
                    'rect': pygame.Rect(self.rect.left, self.rect.bottom + self.opt_size*index, self.rect.width, self.opt_size),
                    'index': index
                    }
                index += 1
        # Request level generation from logic thread
        logging.info(f"Setting difficulty to {diff}")
        logic_request_queue.put({
            'type': 'set_level',
            'difficulty': self.diff_nb_dict[diff],
            'diff_name': diff
        })

# UI toggle button element ----------------------------------------------------

class SwitchButton():
    def __init__(self, text, center, activated=True):
        self.text_img = r.font_small.render(text, True, COLOR)
        self.img_rect = self.text_img.get_rect()
        self.rect = pygame.Rect(0, 0, 50, 25)
        self.state = activated
        self.move(center)
    
    def move(self, center):
        self.img_rect.midright = (center[0] - 5, center[1])
        self.rect.midleft = (center[0] + 5, center[1])
    
    def toggle(self):
        self.state = not self.state
    
    def update(self, mouse_pos, left_click):
        if self.rect.collidepoint(mouse_pos):
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            if left_click:
                self.toggle()
                return True
        return None
    
    def render(self, surf):
        surf.blit(self.text_img, self.img_rect)
        if self.state:
            pygame.draw.circle(surf, 'green', (self.rect.right - self.rect.width/3 + 4, self.rect.centery), self.rect.height/2-2)
        else:
            pygame.draw.circle(surf, 'red', (self.rect.left + self.rect.width/3 - 3, self.rect.centery), self.rect.height/2-2)
        pygame.draw.rect(surf, COLOR, self.rect, 2, border_radius=75)

# Settings menu class ---------------------------------------------------------

class Settings():
    def __init__(self):
        self.image = pygame.Surface((350, 350))
        self.rect = self.image.get_rect(center=(600/2, 635/2))
        self.setup_ui()
        self.themes_rects = tuple([pygame.Rect(i*160 + 35, 172, 122, 122) for i in range(len(themes)-1)])
        self.sound_button = SwitchButton('sound', (self.rect.left + 240, self.rect.top + 30))
        self.safe_tile_button = SwitchButton('safe starting tile', (self.rect.left + 240, self.rect.top + 65))
        self.active = False
        self.themes_nb = len(themes)
    
    def setup_ui(self):
        self.image.fill((0, 0, 0, 140))
        self.image.blit(r.font.render('Themes :', True, COLOR), (20, 90))
        close_button_img = r.font.render('x', True, COLOR)
        self.close_rect = close_button_img.get_rect(topleft=(self.image.get_width() - 32, 10))
        self.image.blit(close_button_img, self.close_rect)
        controls_img = r.font_small.render('Controls', True, COLOR)
        self.controls_rect = controls_img.get_rect(topleft=(self.rect.left + 20, self.rect.bottom - 45))
        self.image.blit(controls_img, (20, self.rect.height - 45))
        self.image2 = pygame.Surface((350, 350), pygame.SRCALPHA)

# Camera class ----------------------------------------------------------------

class Camera():
    __slots__ = ('area', 'zoom', 'offset', 'vel')
    def __init__(self):
        self.area = pygame.Rect(0, 0, 600, 600)
        self.zoom = 1
        self.offset = [0, 0]
        self.vel = 10
    
    def reset(self):
        self.zoom = 1
        self.area = pygame.Rect(0, 0, 600, 600)

# Game Logic Functions (to be run in logic thread) ---------------------------

def set_level(difficulty, diff_name):
    global game_state
    
    # load variables
    rows = cols = levels['map'][difficulty]
    WIN_SIZE = [levels['win'][difficulty], levels['win'][difficulty] + 35]
    TILE_SIZE = levels['tile'][difficulty]
    
    # create raw map
    Map = [[Tile(x, y) for x in range(cols)] for y in range(rows)]
    
    # place mines
    mines = 0
    max_mines = levels['mines'][difficulty]
    logging.info(f"Placing {max_mines} mines for difficulty {diff_name}")
    
    if 0: # debug : display all the numbers without mines
        for i  in range(1, 9):
            Map[1][i].set_type(i)
            Map[1][i].set_difficulty(difficulty)
    else:
        while mines != max_mines:
            x = randint(0, cols-1)
            y = randint(0, rows-1)
            if Map[y][x].type is None and x != 0 and y != 0:
                Map[y][x].set_type(-1)
                Map[y][x].set_difficulty(difficulty)
                mines += 1
    
    # determine tiles numbers
    logging.info("Calculating tile numbers")
    for y, row in enumerate(Map):
        for x, tile in enumerate(row):
            tile.neighbours = tile.get_neighbours(Map, cols, rows)
            if tile.type is None:
                neighbours_mines = 0
                for t in tile.neighbours:
                    if t.type == -1:
                        neighbours_mines += 1
                tile.set_type(neighbours_mines)
                tile.set_difficulty(difficulty)
    
    # determine safe tile
    logging.info("Finding safe starting tile")
    max_opening = ([], 0)
    visited = set()
    for y, row in enumerate(Map):
        for x, tile in enumerate(row):
            if not tile in visited and tile.type == 0:
                opening = explore_opening(tile, visited, Map, cols, rows)
                visited.update(opening[0])
                if opening[1] > max_opening[1]:
                    max_opening = opening
    safe_tile = choice(max_opening[0])
    safe_tile = pygame.Rect(safe_tile.x * TILE_SIZE, safe_tile.y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    
    logging.info(f"Level generated: {rows}x{cols} tiles, {max_mines} mines")
    return Map, rows, cols, mines, safe_tile, WIN_SIZE, TILE_SIZE


def explore_opening(tile, visited, Map, cols, rows): # DFS alg part to determine the safe starting tile
    currents = [tile]
    opening = [tile]
    while currents:
        for t in currents:
            for n in t.neighbours:
                if n.type == 0 and not n in currents and not n in visited and not n in opening:
                    currents.append(n)
                    opening.append(n)
            currents.remove(t)
    return (opening, len(opening))


def check_all_revealed(Map): # check if all tiles except mines are revealed
    for y, row in enumerate(Map):
        for x, tile in enumerate(row):
            if tile.type != -1:
                if not tile.revealed:
                    return False
    return True


def reveal(tile, Map):
    global game_state
    if game_state.first_click:
        game_state.first_click = False
        game_state.start_time = time()
        logging.info("First click detected, game started")
    
    particles = tile.reveal()
    game_over = False
    
    if tile.type != 0:
        if tile.type == -1:
            game_over = True
            game_state.game_over = True
            game_state.final_time = time() - game_state.start_time
            set_screen_shake(1000)
            logging.info("Game over - mine clicked")
            # Reveal all mines
            for y, row in enumerate(Map):
                for x, t in enumerate(row):
                    if t.type == -1 and not t.revealed:
                        particles.extend(t.reveal())
        elif check_all_revealed(Map):
            game_over = True
            game_state.game_over = True
            game_state.final_time = time() - game_state.start_time
            logging.info("Game won - all non-mine tiles revealed")
    else:
        currents = [tile]
        revealed_tiles = 1
        while currents:
            for t in currents:
                for n in t.neighbours:
                    if not n in currents and n.type != -1 and not n.revealed:
                        if n.type == 0:
                            currents.append(n)
                        particles.extend(n.reveal())
                        revealed_tiles += 1
                currents.remove(t)
        if revealed_tiles > 4:
            set_screen_shake(calculate_screen_shake_timer(revealed_tiles))
        if check_all_revealed(Map):
            game_over = True
            game_state.game_over = True
            game_state.final_time = time() - game_state.start_time
            logging.info("Game won - all non-mine tiles revealed")
    
    return particles, game_over


def flag(tile):
    global game_state
    if game_state.first_click:
        game_state.first_click = False
        game_state.start_time = time()
        logging.info("First click detected, game started")
    tile.flaged = not tile.flaged
    logging.info(f"Tile ({tile.x}, {tile.y}) flagged: {tile.flaged}")


def chord(tile, Map):
    flaged_neighbours = 0
    for t in tile.neighbours:
        if t.flaged:
            flaged_neighbours += 1
    
    if flaged_neighbours == tile.type:
        mines = False
        particles = []
        for t in tile.neighbours:
            if t.type != -1:
                if not t.revealed:
                    new_particles, game_over = reveal(t, Map)
                    particles.extend(new_particles)
                    if game_over:
                        return particles, True
            elif not t.flaged:
                mines = True
        
        if mines:
            game_state.game_over = True
            game_state.final_time = time() - game_state.start_time
            set_screen_shake(1000)
            logging.info("Game over - chorded on mine")
            # Reveal all mines
            for y, row in enumerate(Map):
                for x, t in enumerate(row):
                    if t.type == -1 and not t.revealed:
                        particles.extend(t.reveal())
            return particles, True
    
    return [], False


def set_screen_shake(duration):
    global game_state
    game_state.screen_shake = True
    game_state.screen_shake_timer = duration


def calculate_screen_shake_timer(num_destroyed_tiles):
    scaling_factor = min(num_destroyed_tiles / 10, 1.0)
    scaled_shake_timer = 500 * scaling_factor
    scaled_shake_timer *= uniform(0.8, 1.2)
    return round(scaled_shake_timer)

# Logic Thread ---------------------------------------------------------------

def logic_thread():
    global game_state
    
    logging.info("Logic thread started")
    
    while True:
        try:
            # Process requests from main thread
            if not logic_request_queue.empty():
                request = logic_request_queue.get()
                response = {'type': request['type'], 'success': True}
                
                if request['type'] == 'set_level':
                    Map, rows, cols, current_mines, safe_tile, WIN_SIZE, TILE_SIZE = set_level(
                        request['difficulty'], request['diff_name']
                    )
                    game_state.Map = Map
                    game_state.rows = rows
                    game_state.cols = cols
                    game_state.current_mines = current_mines
                    game_state.safe_tile = safe_tile
                    game_state.first_click = True
                    game_state.game_over = False
                    game_state.particles = []
                    game_state.WIN_SIZE = WIN_SIZE
                    game_state.TILE_SIZE = TILE_SIZE
                    game_state.current_difficulty = request['diff_name']
                    response['data'] = {'Map': Map, 'rows': rows, 'cols': cols, 'current_mines': current_mines, 'safe_tile': safe_tile}
                
                elif request['type'] == 'reveal':
                    tile = request['tile']
                    particles, game_over = reveal(tile, game_state.Map)
                    game_state.particles.extend(particles)
                    response['data'] = {'particles': particles, 'game_over': game_over}
                
                elif request['type'] == 'flag':
                    tile = request['tile']
                    flag(tile)
                
                elif request['type'] == 'chord':
                    tile = request['tile']
                    particles, game_over = chord(tile, game_state.Map)
                    game_state.particles.extend(particles)
                    response['data'] = {'particles': particles, 'game_over': game_over}
                
                elif request['type'] == 'update_particles':
                    dt = request['dt']
                    updated_particles = []
                    for p in game_state.particles:
                        if not p.update(dt):
                            updated_particles.append(p)
                    game_state.particles[:] = updated_particles
                
                elif request['type'] == 'update_screen_shake':
                    dt = request['dt']
                    if game_state.screen_shake:
                        game_state.screen_shake_timer -= dt
                        if game_state.screen_shake_timer <= 0:
                            game_state.screen_shake = False
                
                # Send response back to main thread
                logic_response_queue.put(response)
            
            # Sleep to prevent high CPU usage
            pygame.time.delay(10)
            
        except Exception as e:
            logging.error(f'Logic thread error: {str(e)}')
            performance_queue.put({'type': 'error', 'message': f'Logic thread error: {str(e)}'})

# Resource Loading Thread ----------------------------------------------------

def resource_thread():
    logging.info("Resource thread started")
    
    while True:
        try:
            if not resource_queue.empty():
                request = resource_queue.get()
                # Handle resource requests here
                pass
            
            pygame.time.delay(100)
            
        except Exception as e:
            logging.error(f'Resource thread error: {str(e)}')
            performance_queue.put({'type': 'error', 'message': f'Resource thread error: {str(e)}'})

# Performance Monitoring Thread ----------------------------------------------

def performance_thread():
    logging.info("Performance thread started")
    
    while True:
        try:
            # Get performance metrics
            cpu_usage = psutil.cpu_percent()
            memory_usage = psutil.virtual_memory().percent
            
            # Log performance data
            performance_data = {
                'type': 'performance',
                'cpu': cpu_usage,
                'memory': memory_usage,
                'timestamp': time()
            }
            
            performance_queue.put(performance_data)
            logging.info(f"Performance - CPU: {cpu_usage}%, Memory: {memory_usage}%")
            
            # Check for memory leaks
            gc.collect()
            
            # Sleep for 1 second
            pygame.time.delay(1000)
            
        except Exception as e:
            logging.error(f'Performance thread error: {str(e)}')
            performance_queue.put({'type': 'error', 'message': f'Performance thread error: {str(e)}'})

# Game State Snapshot and Recovery -------------------------------------------

def save_game_state(filename='game_state.dat'):
    global game_state
    try:
        logging.info("Saving game state...")
        with open(filename, 'wb') as f:
            pickle.dump(game_state, f)
        logging.info(f"Game state saved to {filename}")
        return True
    except Exception as e:
        logging.error(f"Failed to save game state: {str(e)}")
        return False


def load_game_state(filename='game_state.dat'):
    global game_state
    try:
        if os.path.exists(filename):
            logging.info(f"Loading game state from {filename}...")
            with open(filename, 'rb') as f:
                game_state = pickle.load(f)
            logging.info(f"Game state loaded successfully")
            return True
        logging.info(f"No saved game state found at {filename}")
        return False
    except Exception as e:
        logging.error(f"Failed to load game state: {str(e)}")
        return False

# Main Thread ---------------------------------------------------------------

def main():
    global game_state, WIN_SIZE, TILE_SIZE, win, display, screen_shake, screen_shake_timer
    global show_starting_tile, sound, particles, key_timer
    global sett, cam, dc, Map, rows, cols, current_mines, first_click, game_over, safe_tile
    
    logging.info("Game started")
    
    # Initialize Pygame
    pygame.init()
    
    # Initialize game state
    game_state = GameState()
    
    # Initialize components
    sett = Settings()
    cam = Camera()
    dc = DifficultyChooser()
    
    # Start threads
    logic_t = threading.Thread(target=logic_thread, name="LogicThread", daemon=True)
    resource_t = threading.Thread(target=resource_thread, name="ResourceThread", daemon=True)
    performance_t = threading.Thread(target=performance_thread, name="PerformanceThread", daemon=True)
    
    logic_t.start()
    resource_t.start()
    performance_t.start()
    
    # Load initial level
    dc.set_difficulty('medium')
    
    clock = pygame.time.Clock()
    
    # Main game loop
    while True:
        dt = clock.tick(60)
        
        # Process events
        keys = pygame.key.get_pressed()
        left_click = right_click = middle_click = False
        scrolling = 0
        
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                # Save game state before quitting
                save_game_state()
                logging.info("Game quit, state saved")
                pygame.quit()
                exit()
            elif e.type == pygame.MOUSEBUTTONDOWN:
                if e.button == 1:
                    left_click = True
                elif e.button == 3:
                    right_click = True
                elif e.button == 2:
                    middle_click = True
            elif e.type == pygame.MOUSEWHEEL:
                if e.y < 0:
                    scrolling = -1
                elif e.y > 0:
                    scrolling = 1
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    # Save game state before quitting
                    save_game_state()
                    logging.info("Game quit via ESC, state saved")
                    pygame.quit()
                    exit()
        
        mouse_pos = pygame.mouse.get_pos()
        
        # Update key timer
        if game_state.key_timer > 0:
            game_state.key_timer -= dt
        
        # Process logic responses
        while not logic_response_queue.empty():
            response = logic_response_queue.get()
            if response['type'] == 'set_level':
                # Update window size if needed
                if game_state.WIN_SIZE != WIN_SIZE:
                    WIN_SIZE = game_state.WIN_SIZE
                    win = pygame.display.set_mode(WIN_SIZE)
                    display = pygame.Surface((WIN_SIZE[0], WIN_SIZE[1] - 35))
            elif response['type'] == 'reveal':
                # Particles are already in game_state
                pass
        
        # Process performance data
        while not performance_queue.empty():
            performance_data = performance_queue.get()
            if performance_data['type'] == 'error':
                logging.error(f"Error: {performance_data['message']}")
            elif performance_data['type'] == 'performance':
                # Optional: display performance metrics
                pass
        
        # Update game logic in separate thread
        logic_request_queue.put({'type': 'update_particles', 'dt': dt})
        logic_request_queue.put({'type': 'update_screen_shake', 'dt': dt})
        
        # Calculate screen shake and determine global offset
        if game_state.screen_shake:
            power = round(game_state.screen_shake_timer/12)
            offset = (randint(0, max(power, 1)) - power/2, 35 + randint(0, max(power, 1)) - power/2)
            win.fill('black')
        else:
            offset = (0, 35) # to draw the board under the menu bar
        
        # Render game
        display.fill(BKG1)
        
        # Draw tiles
        if game_state.Map is not None:
            for y, row in enumerate(game_state.Map):
                for x, tile in enumerate(row):
                    # Render tile background
                    pygame.draw.rect(display, tile.color, (x*game_state.TILE_SIZE, y*game_state.TILE_SIZE, game_state.TILE_SIZE, game_state.TILE_SIZE))
                    
                    # Render revealed tile image
                    if tile.revealed and tile.type != 0:
                        # Render mine image
                        if tile.type == -1:
                            img = r.mine_img if game_state.TILE_SIZE == 40 else pygame.transform.scale(r.mine_img, (game_state.TILE_SIZE, game_state.TILE_SIZE))
                            display.blit(img, (x*game_state.TILE_SIZE, y*game_state.TILE_SIZE))
                        # Render tile numeral
                        else:
                            blit_center(display, numbers[game_state.TILE_SIZE][tile.type], (x*game_state.TILE_SIZE + game_state.TILE_SIZE//2, y*game_state.TILE_SIZE + game_state.TILE_SIZE//2))
                    
                    # Render flag on tile
                    elif tile.flaged:
                        img = flag_img if game_state.TILE_SIZE == 40 else pygame.transform.scale(flag_img, (game_state.TILE_SIZE, game_state.TILE_SIZE))
                        display.blit(img, (x*game_state.TILE_SIZE, y*game_state.TILE_SIZE))
        
        # Render particles
        for p in game_state.particles:
            p.render(display)
        
        # Render to window
        win.blit(display, offset)
        
        # Update display
        pygame.display.flip()

if __name__ == '__main__':
    # Try to load saved game state
    if not load_game_state():
        logging.info("No saved game state found, starting new game")
    main()