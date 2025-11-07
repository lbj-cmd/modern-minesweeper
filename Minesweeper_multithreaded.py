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

if name == 'nt':
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(2) # avoid windows auto rescaling to make visible the entire window on low resolutions screens

# Global variables for thread communication
logic_queue = queue.Queue()  # Main thread -> Logic thread
render_queue = queue.Queue()  # Logic thread -> Render thread
input_queue = queue.Queue()   # Input thread -> Main thread
status_queue = queue.Queue()  # Status updates from all threads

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

# menu buttons rects
menu_rect = pygame.Rect(0, 0, levels['win'][4], 35)
reload_rect = r.reload_img.get_rect(center=(160, 17))
settings_rect = r.settings_icon.get_rect(center=(600-25, 17))

controls_text = """- Reveal a tile : left click or [RETURN]
- Flag / unflag a tile : right click or [f]
- Chord : middle click or both left and right click or [SPACE]
- Reset the level : Ctrl+r or F5
- Zoom in hard and extreme levels : mouse wheel up/down or +/- 
- Move when the board is zoomed : arrows UP/DOWN RIGHT/LEFT
- Switch sound : [m]
- Show the suggested safe starting tile : [t]
- Navigate between themes : scoll up/down or arrows [UP]/[DOWN]
- Open / close the settings menu : [s]
- Show this message again : [k]
- Quit the game : [ECHAP]"""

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
        global current_mines
        if value and not self._flaged:
            current_mines -= 1
        elif not value and self._flaged:
            current_mines += 1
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
            particles.append(Particle((self.x * TILE_SIZE + TILE_SIZE // 2, self.y * TILE_SIZE + TILE_SIZE // 2), self.particle_color))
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
        dc_diff_nb = 1  # Default value, will be updated from logic thread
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
        global Map, rows, cols, current_mines, first_click, game_over, safe_tile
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
        Map, rows, cols, current_mines, safe_tile = set_level(self.diff_nb_dict[diff])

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
    
    def update(self):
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
        self.image = pygame.Surface((350, 350))#, pygame.SRCALPHA)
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

# Load level functions --------------------------------------------------------

def set_level(difficulty):
    global WIN_SIZE, TILE_SIZE, win, display, settings_rect, first_click, game_over
    
    # load variables
    rows = cols = levels['map'][difficulty]
    WIN_SIZE = [levels['win'][difficulty], levels['win'][difficulty] + 35]
    TILE_SIZE = levels['tile'][difficulty]
    first_click = True
    game_over = False
    
    # create raw map
    Map = [[Tile(x, y) for x in range(cols)] for y in range(rows)]
    
    # place mines
    mines = 0
    max_mines = levels['mines'][difficulty]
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
    return Map, rows, cols, mines, safe_tile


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

# Game functions --------------------------------------------------------------

def toggle_sound(key=False, switched=True):
    global sound, key_timer
    sound = not sound
    if key:
        key_timer = 300
    if switched:
        sett.sound_button.toggle()


def set_screen_shake(duration):
    global screen_shake, screen_shake_timer
    screen_shake = True
    screen_shake_timer = duration


def calculate_screen_shake_timer(num_destroyed_tiles):
    scaling_factor = min(num_destroyed_tiles / 10, 1.0)
    scaled_shake_timer = 500 * scaling_factor
    scaled_shake_timer *= uniform(0.8, 1.2)
    return round(scaled_shake_timer)


def check_all_revealed(Map): # check if all tiles except mines are revealed
    for y, row in enumerate(Map):
        for x, tile in enumerate(row):
            if tile.type != -1:
                if not tile.revealed:
                    return False
    return True


def Win():
    global game_over, final_time
    final_time = time()-start_time
    game_over = True


def GameOver():
    global game_over, final_time
    final_time = time()-start_time
    game_over = True
    set_screen_shake(1000)


def reveal(tile, Map):
    global first_click, start_time
    if first_click:
        first_click = False
        start_time = time()
    particles = tile.reveal()
    if tile.type != 0:
        if tile.type == -1:
            GameOver()
            return particles, True
        elif check_all_revealed(Map):
            Win()
            return particles, True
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
            Win()
            return particles, True
    return particles, False


def flag(tile):
    global first_click, start_time
    if first_click:
        first_click = False
        start_time = time()
    tile.flaged = not tile.flaged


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
            GameOver()
            return particles, True
    return [], False


def reset():
    global Map, rows, cols, current_mines, first_click, game_over, safe_tile
    Map, rows, cols, current_mines, safe_tile = set_level(dc.diff_nb)

# Logic Thread ---------------------------------------------------------------

def logic_thread():
    global Map, rows, cols, current_mines, first_click, game_over, safe_tile, sound
    
    while True:
        try:
            # Process messages from main thread
            if not logic_queue.empty():
                message = logic_queue.get()
                if message['type'] == 'reveal':
                    tile = message['tile']
                    particles, game_over = reveal(tile, Map)
                    render_queue.put({'type': 'update_particles', 'particles': particles})
                    if game_over:
                        render_queue.put({'type': 'game_over'})
                elif message['type'] == 'flag':
                    tile = message['tile']
                    flag(tile)
                elif message['type'] == 'chord':
                    tile = message['tile']
                    particles, game_over = chord(tile, Map)
                    render_queue.put({'type': 'update_particles', 'particles': particles})
                    if game_over:
                        render_queue.put({'type': 'game_over'})
                elif message['type'] == 'reset':
                    reset()
                    render_queue.put({'type': 'reset'})
            
            # Update particles
            updated_particles = []
            if 'particles' in globals():
                for p in particles:
                    if not p.update(16):  # 60 FPS assumption
                        updated_particles.append(p)
                particles[:] = updated_particles
                render_queue.put({'type': 'update_particles', 'particles': particles})
            
            # Sleep for a short time to prevent high CPU usage
            pygame.time.delay(16)
            
        except Exception as e:
            status_queue.put({'type': 'error', 'message': f'Logic thread error: {str(e)}'})

# Render Thread --------------------------------------------------------------

def render_thread():
    global WIN_SIZE, TILE_SIZE, win, display, screen_shake, screen_shake_timer
    
    # Initialize pygame display in this thread
    pygame.init()
    WIN_SIZE = [600, 635]
    win = pygame.display.set_mode(WIN_SIZE)
    display = pygame.Surface((WIN_SIZE[0], WIN_SIZE[1] - 35))
    pygame.display.set_caption('Minesweeper')
    pygame.display.set_icon(pygame.image.load(join('asset', 'logos', 'logo2.png')))
    
    clock = pygame.time.Clock()
    
    while True:
        try:
            # Process messages from logic thread
            if not render_queue.empty():
                message = render_queue.get()
                if message['type'] == 'update_particles':
                    global particles
                    particles = message['particles']
                elif message['type'] == 'game_over':
                    global game_over
                    game_over = True
                elif message['type'] == 'reset':
                    global first_click
                    first_click = True
            
            # Render game
            display.fill(BKG1)
            
            # Draw tiles
            if 'Map' in globals():
                for y, row in enumerate(Map):
                    for x, tile in enumerate(row):
                        # Render tile background
                        pygame.draw.rect(display, tile.color, (x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE))
                        
                        # Render revealed tile image
                        if tile.revealed and tile.type != 0:
                            # Render mine image
                            if tile.type == -1:
                                img = r.mine_img if TILE_SIZE == 40 else pygame.transform.scale(r.mine_img, (TILE_SIZE, TILE_SIZE))
                                display.blit(img, (x*TILE_SIZE, y*TILE_SIZE))
                            # Render tile numeral
                            else:
                                blit_center(display, numbers[TILE_SIZE][tile.type], (x*TILE_SIZE + TILE_SIZE//2, y*TILE_SIZE + TILE_SIZE//2))
                        
                        # Render flag on tile
                        elif tile.flaged:
                            img = flag_img if TILE_SIZE == 40 else pygame.transform.scale(flag_img, (TILE_SIZE, TILE_SIZE))
                            display.blit(img, (x*TILE_SIZE, y*TILE_SIZE))
            
            # Render particles
            if 'particles' in globals():
                for p in particles:
                    p.render(display)
            
            # Calculate screen shake and determine global offset
            if screen_shake:
                screen_shake_timer -= 16  # 60 FPS assumption
                if screen_shake_timer <= 0:
                    screen_shake = False
                power = round(screen_shake_timer/12)
                offset = (randint(0, max(power, 1)) - power/2, 35 + randint(0, max(power, 1)) - power/2)
                win.fill('black')
            else:
                offset = (0, 35) # to draw the board under the menu bar
            
            # Render display to window
            win.blit(display, offset)
            
            # Update display
            pygame.display.flip()
            
            # Maintain 60 FPS
            clock.tick(60)
            
        except Exception as e:
            status_queue.put({'type': 'error', 'message': f'Render thread error: {str(e)}'})

# Input Thread ---------------------------------------------------------------

def input_thread():
    while True:
        try:
            # Process Pygame events
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    input_queue.put({'type': 'quit'})
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    input_queue.put({'type': 'mouse_down', 'button': e.button, 'pos': e.pos})
                elif e.type == pygame.MOUSEWHEEL:
                    input_queue.put({'type': 'mouse_wheel', 'y': e.y})
                elif e.type == pygame.KEYDOWN:
                    input_queue.put({'type': 'key_down', 'key': e.key})
            
            # Sleep for a short time to prevent high CPU usage
            pygame.time.delay(10)
            
        except Exception as e:
            status_queue.put({'type': 'error', 'message': f'Input thread error: {str(e)}'})

# Performance Monitoring Thread ----------------------------------------------

def performance_thread():
    while True:
        try:
            # Get performance metrics
            cpu_usage = psutil.cpu_percent()
            memory_usage = psutil.virtual_memory().percent
            
            # Log performance data
            status_queue.put({
                'type': 'performance',
                'cpu': cpu_usage,
                'memory': memory_usage,
                'timestamp': time()
            })
            
            # Check for memory leaks
            gc.collect()
            
            # Sleep for 1 second
            pygame.time.delay(1000)
            
        except Exception as e:
            status_queue.put({'type': 'error', 'message': f'Performance thread error: {str(e)}'})

# Main Thread ---------------------------------------------------------------

def main():
    global WIN_SIZE, TILE_SIZE, win, display, screen_shake, screen_shake_timer
    global show_starting_tile, sound, particles, key_timer
    global sett, cam, dc, Map, rows, cols, current_mines, first_click, game_over, safe_tile
    
    # Initialize global variables
    screen_shake = False
    screen_shake_timer = 0
    show_starting_tile = True
    sound = True
    particles = []
    key_timer = 0
    
    try:
        # Initialize components
        sett = Settings()
        cam = Camera()
        dc = DifficultyChooser()
        
        # Start threads
        logic_t = threading.Thread(target=logic_thread, daemon=True)
        render_t = threading.Thread(target=render_thread, daemon=True)
        input_t = threading.Thread(target=input_thread, daemon=True)
        performance_t = threading.Thread(target=performance_thread, daemon=True)
        
        logic_t.start()
        render_t.start()
        input_t.start()
        performance_t.start()
        
        clock = pygame.time.Clock()
        
        while True:
            dt = clock.tick(60)
            
            # Process input messages
            while not input_queue.empty():
                event = input_queue.get()
                if event['type'] == 'quit':
                    pygame.quit()
                    exit()
                elif event['type'] == 'mouse_down':
                    # Handle mouse click events
                    pass
                elif event['type'] == 'mouse_wheel':
                    # Handle mouse wheel events
                    pass
                elif event['type'] == 'key_down':
                    # Handle keyboard events
                    pass
            
            # Process status messages
            while not status_queue.empty():
                status = status_queue.get()
                if status['type'] == 'error':
                    print(f"Error: {status['message']}")
                elif status['type'] == 'performance':
                    print(f"Performance - CPU: {status['cpu']}%, Memory: {status['memory']}%")
            
    except Exception as crash:
        pygame.quit()
        raise crash

if __name__ == '__main__':
    main()