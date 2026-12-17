import pygame

pygame.init()

import math
import inspect
from pathlib import Path

class Mouse:
    LEFT = pygame.BUTTON_LEFT
    MIDDLE = pygame.BUTTON_MIDDLE
    RIGHT = pygame.BUTTON_RIGHT
    WHEELUP = pygame.BUTTON_WHEELUP
    WHEELDOWN = pygame.BUTTON_WHEELDOWN

class Keys:
    pass


for name in dir(pygame):
    if name.startswith("K_"):
        clean_name = name.replace("K_", "")
        setattr(Keys, clean_name, getattr(pygame, name))

class WindowFlags:
    pass

for name in ["SCALED", "FULLSCREEN", "RESIZABLE", "NOFRAME", "SHOWN", "HIDDEN", "DOUBLEBUF"]:
    setattr(WindowFlags, name, getattr(pygame, name))

class RotationMode:
    FREE = "free"
    FLIP  = "flip"
    LOCK = "lock"

class Game:
    def __init__(self, use_delta=True):
        self.__use_delta = use_delta
        self.EVENTS = []
        self.OBJECTS = []
        self.TEXTS = []
        self.clock = pygame.time.Clock()
        self.__fps = 60 #default
        self.window = None
        self.__actual_fps = 60
        self.__delta_time = 0
        self.running = True
        self.__global_variables = {}
        self.__global_lists = {}
        self.__gravity = 0.5 #default
        self.__gravity_limit = 10 #default
        self.__config_attributes = ["fps", "gravity", "gravity_limit"]
    
    def set_config(self, **kwargs):
        for arg, value in kwargs.items():
            if arg in self.__config_attributes:
                arg = "_Game__" + arg
                setattr(self, arg, value)
    
    def set_fps(self, fps_value):
        self.set_config(fps=fps_value)
    
    def set_gravity(self, gravity_value):
        self.set_config(gravity=gravity_value)
    
    def set_gravity_limit(self, gravity_limit_value):
        self.set_config(gravity_limit=gravity_limit_value)
    
    def get_fps(self):
        return self.__fps
    
    @property
    def actual_fps(self):
        return self.__actual_fps
    
    @property
    def delta_time(self):
        return self.__delta_time
    
    def get_gravity(self):
        return self.__gravity
    
    def get_gravity_limit(self):
        return self.__gravity_limit
    
    def mouse_down(self):
        return any(pygame.mouse.get_pressed())
    
    def event_key_pressed(self, key="any"):
        for ev in self.EVENTS:
            if ev.type == pygame.KEYDOWN:
                if key == "any" or ev.key == key:
                    return True
        return False
    
    def event_key_released(self, key="any"):
        for ev in self.EVENTS:
            if ev.type == pygame.KEYUP:
                if key == "any" or ev.key == key:
                    return True
        return False
    
    def key_down(self, key="any"):
        keys = pygame.key.get_pressed()
        return any(keys) if key == "any" else keys[key]
    
    def mouse_moving(self):
        return any(ev.type == pygame.MOUSEMOTION for ev in self.EVENTS)
    
    def mouse_pos(self):
        return pygame.mouse.get_pos()
    
    def event_mouse_pressed(self, button="any"):
        for ev in self.EVENTS:
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if button == "any" or button == ev.button:
                    return True
        return False
    
    def event_mouse_released(self, button="any"):
        for ev in self.EVENTS:
            if ev.type == pygame.MOUSEBUTTONUP:
                if button == "any" or button == ev.button:
                    return True
        return False
    
    def create_window(self, width=800, height=600, flags=0):
        self.window = pygame.display.set_mode((width, height), flags)
    
    def set_global_var(self, var, value):
        self.__global_variables[var] = value
    
    def change_global_var_by(self, var, value):
        if var in list(self.__global_variables.keys()):
            self.__global_variables[var] += value
        else:
            raise KeyError(f"Global variable {var} doesn't exist. Available global variables: {list(self.__global_variables.keys())}")
    
    def get_global_var(self, var):
        try:
            return self.__global_variables[var]
        except KeyError:
            raise KeyError(f"Global variable {var} doesn't exist. Available variables: {list(self.__global_variables.keys())}")
    
    def create_global_list(self, list_name):
        self.__global_lists[list_name] = []
    
    def add_to_global_list(self, list_name, data):
        if list_name in self.__global_lists:
            self.__global_lists[list_name].append(data)  
        else:
            raise KeyError(f"Global list '{list_name}' doesn't exist. Available global lists: {list(self.__global_lists.keys())}")
    
    def remove_from_global_list(self, list_name, value):
        if list_name in self.__global_lists:
            if value in self.__global_lists[list_name]:
                self.__global_lists[list_name].remove(value)
            else:
                raise KeyError(f"Value on '{list_name}' not found. Available values: {self.__global_lists[list_name]}")
        else:
            raise KeyError(f"Global list '{list_name}' doesn't exist. Available global lists: {list(self.__global_lists.keys())}")
            
    
    def get_global_list(self, list_name):
        if list_name in self.__global_lists:
            return self.__global_lists[list_name]
        else:
            raise KeyError(f"Global list '{list_name}' doesn't exist. Available global lists: {list(self.__global_lists.keys())}")
    
    def delete_global_list(self, list_name):
        if list_name in self.__global_lists:
            del self.__global_lists[list_name]
        else:
            raise KeyError(f"Global list '{list_name}' doesn't exist. Available global lists {list(self.__global_lists.keys())}")
    
    def loop(self,color_fill=(0,0,0)):
        self.running = True
        if self.window is None:
            self.create_window()
        while self.running:
            self.EVENTS = pygame.event.get()    
            if any(ev.type == pygame.QUIT for ev in self.EVENTS): 
                self.running = False
            self.window.fill(color_fill)
            for obj in self.OBJECTS:
                key = None
                if obj._Object__costumes is not None:
                    key = obj._Object__sprites[obj._Object__costume] if isinstance(obj._Object__costume, int) else obj._Object__costume
                if obj._Object__hascollision:
                    if obj._Object__customhitbox is not None:
                        width, height = obj._Object__customhitbox
                        obj._Object__collision = pygame.Rect(obj.x - width//2, obj.y - height//2, width, height)
                    else:
                        if key is not None:
                            obj._Object__collision = obj._Object__costumes[key].get_rect(center=(obj.x, obj.y))
                        else:
                            raise RuntimeError("Unable to generate an automatic hitbox. A Sprite is required to define the collision bounds.Did you forget to add a custom hitbox?")
                obj.update_physics(self, self.__gravity, self.__gravity_limit)
                for i in range(len(obj.ACTIVE_SCRIPTS.copy()) - 1, -1, -1): 
                    
                    base_script, generator_script, once = obj.ACTIVE_SCRIPTS[i] 
                    try:
                        next(generator_script)
                    except StopIteration:
                       if once:
                           del obj.ACTIVE_SCRIPTS[i]
                       else:
                           obj.ACTIVE_SCRIPTS[i] = (base_script, base_script(obj), once)
                for i in range(len(obj.SCRIPTS.copy()) -1, -1, -1): 
                    script = obj.SCRIPTS[i]
                    func, once = script
                    func(obj)
                    if once:
                        
                        obj.SCRIPTS.pop(i)
                if obj._Object__visible and obj._Object__costumes is not None:
                    
                    if obj.angle == 0 or obj.rotate_mode == "lock":
                        
                        costume = obj._Object__costumes[key]
                    else:
                        if obj.rotate_mode == "free":
                            costume = pygame.transform.rotate(obj._Object__costumes[key], -obj.angle)
                        elif obj.rotate_mode == "flip":
                            if 90 < obj.angle < 270:
                                costume = pygame.transform.flip(obj._Object__costumes[key], True, False)
                            else:
                                costume = obj._Object__costumes[key]
                    
                    width, height = costume.get_size()
                    self.window.blit(costume, (obj.x - (width // 2), obj.y - (height // 2)))
            for text in self.TEXTS:
                text.draw(self.window)
            pygame.display.flip()
            elapsed = self.clock.tick(self.__fps)
            self.__actual_fps = self.clock.get_fps()
            if self.__use_delta:
                self.__delta_time = elapsed / 1000
            else:
                self.__delta_time = 1
        pygame.quit()
    

class Object:
    def __init__(self, game, sprite=None, rotate_mode="free", has_hitbox=True, custom_hitbox=None, has_physics=False, is_ui=False, friction=0):
        self.__x = 0
        self.__y = 0
        self.__vx = 0
        self.__vy = 0
        self.__on_floor = False
        self.__previous_rect = None
        self.__angle = 0
        self.rotate_mode = rotate_mode
        self.__costumes = {}
        self.__sprites = None
        self.__is_ui = is_ui
        self.friction = friction
        
        
        if sprite is not None:
            self.__sprites = sprite if isinstance(sprite, list) else [sprite]
            
            for costume in self.__sprites:
                img = pygame.image.load(costume)
                
                img = img.convert_alpha() if costume.lower().endswith(".png") else img.convert()
                self.__costumes[costume] = img
        else:
            self.__costumes = None
        
        self.__costume = 0
        self.__hascollision = has_hitbox
        self.__customhitbox = custom_hitbox
        if has_hitbox:
            if self.__customhitbox is not None:
                width, height = custom_hitbox
                self.__collision = pygame.Rect(self.x - width // 2, self.y - height // 2, width, height)
            else:
                if self.__costumes is not None:
                    key = self.__sprites[self.__costume] if isinstance(self.__costume, int) else self.__costume
                    self.__collision = self.__costumes[key].get_rect(center=(self.x, self.y))
                else:
                    raise RuntimeError(
                        "Unable to generate an automatic hitbox. A Sprite is required to define the collision bounds."
                        " Please assign a Sprite to this object or use a custom hitbox instead."
                    )
        game.OBJECTS.append(self)
        self.__visible = True
        self.ACTIVE_SCRIPTS = []
        self.SCRIPTS = []
        self.__variables = {}
        self.__lists = {}
        self.__has_physics = has_physics
    
    def update_hitbox(self):
        if self.__hascollision:
            if self.__customhitbox is not None:
                width, height = self.__customhitbox
                self.__collision = pygame.Rect(self.x - width // 2, self.y - height // 2, width, height)
            else:
                if self.__costumes is not None:
                    key = self.__sprites[self.__costume] if isinstance(self.__costume, int) else self.__costume
                    self.__collision = self.__costumes[key].get_rect(center=(self.x, self.y))
                else:
                    raise RuntimeError("Unable to generate an automatic hitbox. A Sprite is required to define the collision bounds.Did you forget to add a custom hitbox?")
    
    
    
    def add_scripts(self, *args, once=False):
        
        for script in args:
            if isinstance(script, (list, tuple)):
                for i in script:
                    if inspect.isgeneratorfunction(i):
                        self.ACTIVE_SCRIPTS.append((i, i(self), once))
                    else:
                        self.SCRIPTS.append((i, once))
            else:
                if inspect.isgeneratorfunction(script):
                    self.ACTIVE_SCRIPTS.append((script, script(self), once))
                else:
                    self.SCRIPTS.append((script, once))
    
    def wait(self, seconds):
        inicio = pygame.time.get_ticks()
        while pygame.time.get_ticks() - inicio < seconds * 1000:
            yield
    
    def go_to(self, x,y):
        self.__x = x
        self.__y = y
        self.update_hitbox()
    
    @property
    def x(self):
        return self.__x
    
    @x.setter
    def x(self, value):
        if not isinstance(value, (int, float)):
            raise TypeError(f"'x' must be integer or float\nx: '{value}'")
        self.__x = value
        self.update_hitbox()
    
    @property
    def y(self):
        return self.__y
    
    @y.setter
    def y(self, value):
        if not isinstance(value, (int, float)):
            raise TypeError(f"'y' must be integer or float\ny: '{value}'")
        self.__y = value
        self.update_hitbox()
    
    @property
    def vx(self):
        return self.__vx
    
    @vx.setter
    def vx(self, value):
        if not isinstance(value, (int, float)):
            raise TypeError("'vx' must be integer or float")
        self.__vx = value
        
    
    @property
    def vy(self):
        return self.__vy
    
    @vy.setter
    def vy(self, value):
        if not isinstance(value, (int, float)):
            raise TypeError("'vy' must be integer or float")
        self.__vy = value
        
    
    @property
    def angle(self):
        return self.__angle
    
    @angle.setter
    def angle(self, value):
        if not isinstance(value, (int, float)):
            raise TypeError("'angle' must be integer or float")
        self.__angle = value
    
    def move_steps(self, steps):
        self.x += math.cos(math.radians(self.angle)) * steps
        self.y += math.sin(math.radians(self.angle)) * steps
        self.update_hitbox()
    
    def set_angle_to(self, angle):
        self.angle = angle
    
    def change_angle_by(self, x):
        self.angle += x
    
    def point_towards(self, x, y):
        self.angle = math.degrees(math.atan2(y - self.y, x - self.x))
    
    def show(self):
        self.__visible = True
    
    def hide(self):
        self.__visible = False
    
    def next_costume(self):
        if self.__costume < len(self.__costumes) - 1:
            self.__costume += 1
        else:
            self.__costume = 0
    
    def set_costume_to(self, costume):
        if isinstance(costume, bool) or not isinstance(costume, (str, int)):
            raise ValueError(f"'costume' must be integer or string, costume: {costume}")
        if isinstance(costume, str):
            if costume in self.__sprites:
                self.__costume = costume
            else:
                raise ValueError(f"costume '{costume}' not in {self.__sprites}")
        else:
            if costume == -1:
                self.__costume = len(self.__sprites) - 1
            elif 0 <= costume < len(self.__sprites):
                self.__costume = costume
            else:
                raise ValueError(f"invalid index: '{costume}'")
    
    def set_var(self, var, value):
        self.__variables[var] = value
    
    def change_var_by(self, var, value):
        if var in list(self.__variables.keys()):
            self.__variables[var] += value
        else:
            raise KeyError(f"Variable {var} doesn't exist. Available variables: {list(self.__variables.keys())}")
    
    def get_var(self, var):
        try:
            return self.__variables[var]
        except KeyError:
            raise KeyError(f"Variable {var} doesn't exist. Available variables: {list(self.__variables.keys())}")
    
    def create_list(self, list_name):
        self.__lists[list_name] = []
    
    def add_to_list(self, list_name, data):
        if list_name in self.__lists:
            self.__lists[list_name].append(data)  
        else:
            raise KeyError(f"List '{list_name}' doesn't exist. Available lists: {list(self.__lists.keys())}")
    
    def remove_from_list(self, list_name, value):
        if list_name in self.__lists:
            if value in self.__lists[list_name]:
                self.__lists[list_name].remove(value)
            else:
                raise KeyError(f"Value on '{list_name}' not found. Available values: {self.__lists[list_name]}")
        else:
            raise KeyError(f"List '{list_name}' doesn't exist. Available lists: {list(self.__lists.keys())}")
            
    
    def get_list(self, list_name):
        if list_name in self.__lists:
            return self.__lists[list_name]
        else:
            raise KeyError(f"List '{list_name}' doesn't exist. Available lists: {list(self.__lists.keys())}")
    
    def delete_list(self, list_name):
        if list_name in self.__lists:
            del self.__lists[list_name]
        else:
            raise KeyError(f"List '{list_name}' doesn't exist. Available lists {list(self.__lists.keys())}")
    
    def is_colliding_with(self, other):
        if not other._Object__hascollision or not self.__hascollision:
            return False
        return self.__collision.colliderect(other._Object__collision)
    
    def is_colliding_in_point(self, x, y):
        if not self.__hascollision:
            return False
        return self.__collision.collidepoint(x,y)
    
    def get_collision(self):
        return self.__collision
    
    def update_physics(self, game, gravity, limit):
        if not self.__has_physics:
            return
        
        
        self.vy += gravity * game.delta_time
        if self.vy > limit:
            self.vy = limit
        
        self.vx *= (1 - self.friction) ** game.delta_time
        if -0.001 < self.vx < 0.001:
            self.vx = 0
        
        self.vx *= 1
        self.vy *= 1
        #print(f"vy: {self.vy}")
        
        self.__previous_rect = self.__collision.copy()
        self.x += self.vx * game.delta_time
        self.update_hitbox()
        self.check_collision(game.OBJECTS, "horizontal")
        
        self.__previous_rect = self.__collision.copy()
        self.y += self.vy * game.delta_time
        #print(f"y: {self.y}, vy: {self.vy}")
        self.update_hitbox()
        self.check_collision(game.OBJECTS, "vertical")
        
        
        
        
        self.__on_floor = False
        if self.vy >= 0:
            foot = pygame.Rect(
                self.__collision.x + 2,
                self.__collision.bottom - 1,
                self.__collision.width - 4,
                3
            )
            for obj in game.OBJECTS:
                if obj is self:
                    continue
                if obj._Object__is_ui:
                    continue
                if obj._Object__hascollision:
                    if foot.colliderect(obj._Object__collision) and obj.y > self.y:
                        self.__on_floor = True
                        break
    
    def check_collision(self, objects, axis):
        for obj in objects:
            if obj is self:
                continue
            if not obj._Object__hascollision:
                continue
            if obj._Object__is_ui:
                continue
            dist_left = self.__collision.right - obj._Object__collision.left
            dist_right = obj._Object__collision.right - self.__collision.left
            dist_top = self.__collision.bottom - obj._Object__collision.top
            dist_bottom = obj._Object__collision.bottom - self.__collision.top
            x_distance = min(dist_left, dist_right)
            y_distance = min(dist_top, dist_bottom)
            
            collisioning = self.__previous_rect.colliderect(obj.get_collision()) or self.__collision.colliderect(obj.get_collision())
            if axis == "horizontal":
                if collisioning:
                        
                        print(f"dist_left: {dist_left}\ndist_right")
                        if dist_left == x_distance:
                            self.__collision.right = obj._Object__collision.left
                            self.vx = 0
                        elif dist_right == x_distance:
                            self.__collision.left = obj._Object__collision.right
                            
                            self.vx = 0
                        self.x = self.__collision.centerx
            else:
                if collisioning:
                        
                        
                        if dist_top == y_distance:
                            self.__collision.bottom = obj._Object__collision.top
                            self.vy = 0
                        elif dist_bottom == y_distance:
                            self.__collision.top = obj._Object__collision.bottom
                            self.vy = 0
                        self.y = self.__collision.centery
                    
    def is_on_floor(self):
        return self.__on_floor
        
    
    


class Fonts:
    def add_font(name, font_name=None, size=50):
        if isinstance(font_name, str):
            if font_name.lower().endswith((".ttf", ".otf", ".ttc", ".woff")):
                setattr(Fonts, name, pygame.font.Font(font_name, size))
            else:
                setattr(Fonts, name, pygame.font.SysFont(font_name, size))
        elif font_name is None:
            setattr(Fonts, name, pygame.font.SysFont(font_name, size))
        else:
            raise ValueError(f"'font_name' must be str or None, got: {type(font_name).__name__}")

class Text:
    def __init__(self, game: Game, text: str, font: Fonts, x: int, y: int, visible: bool=True, antialiasing: bool=True, color: tuple[int,int,int]=(255,255,255), background: tuple[int,int,int] | None = None):
        game.TEXTS.append(self)
        self.x = x
        self.y = y
        self.__antialiasing = antialiasing
        self.__text = text
        self.__visible = visible
        self.__color = color
        self.__background = background
        self.__dirty = False
        self.__font = font
        self.__surface = self.__font.render(self.__text, antialiasing, self.__color, self.__background)
    
    def go_to(self, x: int, y: int):
        if not isinstance(x, int) or not isinstance(y, int):
            raise TypeError("values x and y must be integers")
        self.x = x
        self.y = y
    
    def set_text_to(self, text: str) -> None:
        text = str(text)
        if text != self.__text:
            self.__text = text
            self.__dirty = True
    
    def set_color_to(self, color: tuple[int, int, int]):
        try:
            r, g, b = color
            
            try:
                for value in [r, g, b]:
                    if not 0 <= value <= 255:
                        raise ValueError("The 'color' values must be between 0 and 255")
            except TypeError:
                raise TypeError("the 'color' values must be integers")
        except ValueError:
            raise ValueError("expected 3 values to 'color'")
        
        self.__color = color
        self.__dirty = True
    
    def show(self):
        self.__visible = True
    
    def hide(self):
        self.__visible = False
    
    def draw(self, surface) -> None:
        if self.__dirty:
            self.__surface = self.__font.render(self.__text, self.__antialiasing, self.__color, self.__background)
            self.__dirty = False
        if self.__visible:
            surface.blit(self.__surface, (self.x, self.y))