# PyScratch

**PyScratch** is a simplification of Pygame inspired by Scratch, designed to ease the transition from visual block-based programming to writing Python code.

## Features

- Simplifies event handling, game loops, and object management into just a few lines of code.
- Object system inspired by Unity's `GameObject` and Scratch sprites.
- Built-in AABB physics and collision detection without needing to code them from scratch.
- Supports both global variables/lists and local object variables/lists.
- Supports custom fonts and text rendering.

## Limitations (Currently Not Supported)

### Audio
- Sound or music playback (`pygame.mixer` is not used)
- Volume control, loops, or channels
- Loading `.wav` / `.ogg` files

### Graphics
- Sprite animations (frame-based)
- Object scaling (`set_size` / `change_size`)
- Controllable opacity / transparency
- Explicit layers / z-order
- Backgrounds / stage switching (backdrops)
- Drawing primitives (lines, circles, pen)
- Camera / world scrolling
- Vertical flip (only horizontal flip in `FLIP` mode)

### Objects
- Clones (`create_clone`, `delete_clone`)
- `glide` / movement interpolation
- Color-based collisions
- `distance_to`, `touching_edge`, `bounce_on_edge`
- Stage boundaries (objects can move outside the window)
- Rotated hitboxes (the `Rect` hitbox does not rotate with the sprite in `FREE` mode)

### Input
- Text input (`TEXTINPUT`, `ask and wait`)
- Gamepad / joystick support

### Physics
- Advanced physics (bouncing, mass, one-way platforms)
- Collision events (`on_collision_enter` / `exit`)

### Logic / Programming
- Broadcasts / messages (`broadcast`, `when I receive`)
- `stop_all`, `stop_this_script`, `restart`
- `wait_until` and `repeat_until` helpers
- Global timer (`reset_timer`)
- Random helpers (`pick_random`, `random_int`)
- Scratch operators (`join`, `letter_of`, `length_of`, `round`, `abs`, `sqrt`, etc.)

### Window / System
- Runtime fullscreen toggle
- Dynamic resizing
- Pause / `time_scale`
- Screenshots / saving
- Scene / state management (menu, gameplay, game over)

## Dependencies

- **External:** `pygame`
- **Standard Library:** `math`, `inspect`, `pathlib`

## Status

Stable

## Installation

Install PyScratch via pip:

```bash
pip install pyscratch-engine
```

Requires `pygame` to be installed:

```bash
pip install pygame
```

## Usage Example

```python
from PyScratch import Game, Object, Keys, Fonts, Text, RotationMode

# Initialize the game
game = Game(use_delta=True)
game.create_window(800, 600)
game.set_config(fps=60, gravity=500, gravity_limit=800)

# Create a player object
player = Object(
    game,
    sprite="player.png",
    rotate_mode=RotationMode.FLIP,
    has_hitbox=True,
    has_physics=True,
    friction=0.8
)
player.go_to(400, 300)

# Add a regular script (runs every frame)
def movement(obj):
    if game.key_down(Keys.RIGHT):
        obj.vx = 200
        obj.set_angle_to(0)
    elif game.key_down(Keys.LEFT):
        obj.vx = -200
        obj.set_angle_to(180)
    
    if game.event_key_pressed(Keys.SPACE) and obj.is_on_floor():
        obj.vy = -350

# Add a generator script (supports non-blocking waits)
def blinker(obj):
    obj.hide()
    yield from obj.wait(0.5)
    obj.show()
    yield from obj.wait(0.5)

player.add_scripts(movement, blinker)

# Add fonts and text
Fonts.add_font("main", size=36)
score_text = Text(game, "Score: 0", Fonts.main, x=20, y=20, color=(255, 255, 255))

# Start the game loop
game.loop(color_fill=(30, 30, 40))
```

## API Reference

> **Note:** Attributes starting with a double underscore (`__`) are internal and should not be accessed directly when working with PyScratch. See the [Notes](#notes) section for more details.

### `class Mouse`
Contains constants associated with mouse buttons, based on Pygame values. Accessed directly via `Mouse.ATTRIBUTE`.

- `LEFT`
- `MIDDLE`
- `RIGHT`
- `WHEELUP`
- `WHEELDOWN`

### `class Keys`
Contains constants associated with keyboard keys, dynamically loaded from Pygame's `K_*` constants. Accessed via `Keys.KEY`.

**Examples:**
- `Keys.a`, `Keys.b`, `Keys.SPACE`, `Keys.RETURN`, `Keys.ESCAPE`
- `Keys.UP`, `Keys.DOWN`, `Keys.LEFT`, `Keys.RIGHT`
- `Keys.LSHIFT`, `Keys.RCTRL`, `Keys.K_0` (as `Keys.0` is invalid syntax in Python, numeric keys use their Pygame suffix)

### `class WindowFlags`
Contains constants to configure the behavior and properties of the game window. Accessed via `WindowFlags.FLAG`.

- `SCALED`
- `FULLSCREEN`
- `RESIZABLE`
- `NOFRAME`
- `SHOWN`
- `HIDDEN`
- `DOUBLEBUF`

### `class RotationMode`
Defines the available rotation modes for objects:

- `FREE` (`"free"`): Free rotation based on the object's angle.
- `FLIP` (`"flip"`): Flips horizontally when the angle is between `90` and `270` degrees.
- `LOCK` (`"lock"`): Does not rotate or flip.

---

### `class Game`
Controls the global state of the game, manages events, physics updates, and runs the main game loop.

#### Attributes
- **Internal (Do not modify directly):**
  - `EVENTS`: List of Pygame events for the current frame.
  - `OBJECTS`: List of `Object` instances in the game.
  - `TEXTS`: List of `Text` instances in the game.
  - `clock`: Pygame clock instance.
  - `window`: Pygame display surface.
  - `__global_variables`: Dictionary of global variables.
  - `__global_lists`: Dictionary of global lists.
- **Public (Read-only properties):**
  - `actual_fps`: Returns the actual frames per second the program is running at.
  - `delta_time`: Returns the elapsed time since the previous frame in seconds (or `1` if `use_delta=False`).
- **Configurable:**
  - `fps`: Target frames per second (default: `60`).
  - `gravity`: Gravity force applied to objects with physics enabled (default: `0.5`).
  - `gravity_limit`: Maximum downward velocity due to gravity (default: `10`).

#### Methods
- `__init__(use_delta=True)`: Creates a `Game` instance. `use_delta` determines whether delta time is calculated and applied.
- `set_config(**kwargs)`: Sets values for configurable attributes (`fps`, `gravity`, `gravity_limit`).
  - Example: `game.set_config(fps=60, gravity=1, gravity_limit=20)`
- `set_fps(fps_value)`: Sets the target FPS.
- `set_gravity(gravity_value)`: Sets the gravity force.
- `set_gravity_limit(gravity_limit_value)`: Sets the maximum gravity velocity limit.
- `get_fps()`: Returns the configured target FPS.
- `get_gravity()`: Returns the configured gravity force.
- `get_gravity_limit()`: Returns the configured gravity limit.
- `create_window(width=800, height=600, flags=0)`: Creates the game window with the specified dimensions and `WindowFlags`.
- `loop(color_fill=(0, 0, 0))`: Starts the main game loop. Handles events, hitboxes, physics, scripts, and rendering. `color_fill` sets the RGB background color.

**Input Methods:**
- `event_key_pressed(key="any")`: Returns `True` on the single frame a specific key (or any key) is pressed down.
- `event_key_released(key="any")`: Returns `True` on the single frame a specific key (or any key) is released.
- `key_down(key="any")`: Returns `True` while a specific key (or any key) is being held down.
- `mouse_moving()`: Returns `True` if the mouse is currently moving.
- `mouse_pos()`: Returns a tuple `(x, y)` with the current mouse cursor position.
- `mouse_down()`: Returns `True` if any mouse button is currently held down.
- `event_mouse_pressed(button="any")`: Returns `True` on the single frame a specific mouse button (or any button) is pressed down.
- `event_mouse_released(button="any")`: Returns `True` on the single frame a specific mouse button (or any button) is released.

**Global Variables & Lists:**
- `set_global_var(var, value)`: Creates a new global variable or updates an existing one.
- `change_global_var_by(var, value)`: Adds `value` to an existing global variable.
- `get_global_var(var)`: Returns the value of a global variable.
- `create_global_list(list_name)`: Creates a new empty global list.
- `add_to_global_list(list_name, data)`: Appends `data` to the end of the specified global list.
- `remove_from_global_list(list_name, value)`: Removes the first occurrence of `value` from the specified global list.
- `get_global_list(list_name)`: Returns the specified global list.
- `delete_global_list(list_name)`: Deletes the specified global list.

---

### `class Object`
Creates a game object similar to a Unity `GameObject` or a Scratch sprite.

#### Constructor
```python
Object(
    game,
    sprite=None,
    rotate_mode="free",
    has_hitbox=True,
    custom_hitbox=None,
    has_physics=False,
    is_ui=False,
    friction=0
)
```
- `game`: The `Game` instance this object belongs to.
- `sprite`: Path to an image file (`str`) or a list of image paths (`list[str]`) acting as costumes.
- `rotate_mode`: Rotation behavior (`RotationMode.FREE`, `RotationMode.FLIP`, or `RotationMode.LOCK`).
- `has_hitbox`: Enables or disables collision detection for this object.
- `custom_hitbox`: Optional tuple `(width, height)` to define a manual hitbox size. Required if `sprite` is `None` and `has_hitbox` is `True`.
- `has_physics`: Enables gravity, velocity, friction, and solid collision resolution.
- `is_ui`: If `True`, other physics objects will ignore this object during collision checks.
- `friction`: Horizontal friction factor applied when `has_physics=True`.

#### Attributes (Properties)
- `x`: X coordinate of the object's center (`int` or `float`). Updating it updates the hitbox.
- `y`: Y coordinate of the object's center (`int` or `float`). Updating it updates the hitbox.
- `vx`: Horizontal velocity (`int` or `float`).
- `vy`: Vertical velocity (`int` or `float`).
- `angle`: Rotation angle in degrees (`int` or `float`).
- `rotate_mode`: Current rotation mode (`"free"`, `"flip"`, or `"lock"`).
- `friction`: Current horizontal friction value.

#### Methods

**Scripts & Timing:**
- `add_scripts(*args, once=False)`: Attaches one or more functions (or lists/tuples of functions) to run automatically in the game loop. Generator functions (using `yield`) run asynchronously over multiple frames. If `once=True`, the script is removed after completing once.
- `wait(seconds)`: Generator helper to pause a generator script for a given number of seconds. Use with `yield from obj.wait(seconds)`.

**Motion & Position:**
- `go_to(x, y)`: Moves the object directly to `(x, y)` and updates its hitbox.
- `move_steps(steps)`: Moves the object forward in the direction of its current `angle`.
- `set_angle_to(angle)`: Sets the object's angle in degrees.
- `change_angle_by(x)`: Adds `x` degrees to the object's current angle.
- `point_towards(x, y)`: Rotates the object to face the point `(x, y)`.

**Appearance & Costumes:**
- `show()`: Makes the object visible.
- `hide()`: Hides the object.
- `next_costume()`: Switches to the next costume in the list, looping back to the first.
- `set_costume_to(costume)`: Switches to a specific costume by index (`int`, `-1` for the last) or by image path (`str`).

**Local Variables & Lists:**
- `set_var(var, value)`: Creates or updates a local variable on the object.
- `change_var_by(var, value)`: Adds `value` to an existing local variable.
- `get_var(var)`: Returns the value of a local variable.
- `create_list(list_name)`: Creates a new empty local list on the object.
- `add_to_list(list_name, data)`: Appends `data` to the local list.
- `remove_from_list(list_name, value)`: Removes `value` from the local list.
- `get_list(list_name)`: Returns the local list.
- `delete_list(list_name)`: Deletes the local list.

**Collisions & Physics:**
- `update_hitbox()`: Recalculates the object's `pygame.Rect` hitbox based on its current position and sprite/custom dimensions.
- `is_colliding_with(other)`: Returns `True` if this object's hitbox overlaps with another `Object`'s hitbox.
- `is_colliding_in_point(x, y)`: Returns `True` if the point `(x, y)` is inside this object's hitbox.
- `get_collision()`: Returns the internal `pygame.Rect` hitbox.
- `is_on_floor()`: Returns `True` if the object is currently resting on top of another collidable, non-UI object.
- `update_physics(game, gravity, limit)`: Internal method called by `Game.loop()` to apply gravity, friction, velocity, and collision resolution.
- `check_collision(objects, axis)`: Internal method used to resolve horizontal or vertical AABB collisions.

---

### `class Fonts`
Helper class to load and store fonts as class attributes for use with `Text` objects.

#### Methods
- `add_font(name, font_name=None, size=50)`: Loads a font and attaches it as `Fonts.<name>`.
  - `name`: Attribute name to store the font under (e.g., `"title"` -> `Fonts.title`).
  - `font_name`: Path to a font file (`.ttf`, `.otf`, `.ttc`, `.woff`), a system font name (`str`), or `None` for Pygame's default font.
  - `size`: Font size in pixels (default: `50`).

---

### `class Text`
Creates and renders text on the game window.

#### Constructor
```python
Text(
    game,
    text,
    font,
    x,
    y,
    visible=True,
    antialiasing=True,
    color=(255, 255, 255),
    background=None
)
```
- `game`: The `Game` instance this text belongs to.
- `text`: The string to display.
- `font`: A font object created via `Fonts.add_font()`.
- `x`, `y`: Top-left screen coordinates where the text will be drawn.
- `visible`: Initial visibility state.
- `antialiasing`: Enables smooth edges on rendered text.
- `color`: RGB tuple for the text color (values `0`–`255`).
- `background`: Optional RGB tuple for the text background color.

#### Methods
- `go_to(x, y)`: Moves the text to `(x, y)`. Coordinates must be integers.
- `set_text_to(text)`: Updates the displayed text (converts input to `str` and re-renders only when changed).
- `set_color_to(color)`: Updates the RGB color tuple (`0`–`255` integers).
- `show()`: Makes the text visible.
- `hide()`: Hides the text.
- `draw(surface)`: Renders the text onto the given Pygame surface (called automatically by `Game.loop()`).

---

## Notes

### Coordinates
PyScratch uses Pygame's standard 2D coordinate system:
- The origin `(0, 0)` is at the **top-left** corner of the window.
- `x` increases to the **right**.
- `y` increases **downward**.
- For `Object` instances, `(x, y)` represents the **center** of the sprite/hitbox.
- For `Text` instances, `(x, y)` represents the **top-left** corner of the rendered text surface.

### Delta Time
When `Game(use_delta=True)` is used, `game.delta_time` stores the time elapsed since the last frame **in seconds** (`elapsed_ms / 1000`). Multiplying movement, gravity, and physics values by `delta_time` ensures consistent behavior across different frame rates. If `use_delta=False`, `delta_time` is fixed at `1`.

### Internal Attributes (`__`)
Attributes prefixed with a double underscore (such as `__fps`, `__gravity`, `__costumes`, and `__collision`) are name-mangled by Python to protect internal framework state. Always use the provided public methods and properties to interact with them.

### Import / SDL Initialization Error
If you get an error like the following (observed on mobile environments such as Pydroid 3; desktop/WinPython behavior has not been verified yet):

```text
pygame.error: Application didn't initialize properly, did you include SDL_main.h in the file containing your main() function?
```
You can work around this by explicitly writing import pygame before importing pyscratch or creating Game().
synchronously over multiple frames. If `once=True`, the script is removed after completing once.
- `wait(seconds)`: Generator helper to pause a generator script for a given number of seconds. Use with `yield from obj.wait(seconds)`.

**Motion & Position:**
- `go_to(x, y)`: Moves the object directly to `(x, y)` and updates its hitbox.
- `move_steps(steps)`: Moves the object forward in the direction of its current `angle`.
- `set_angle_to(angle)`: Sets the object's angle in degrees.
- `change_angle_by(x)`: Adds `x` degrees to the object's current angle.
- `point_towards(x, y)`: Rotates the object to face the point `(x, y)`.

**Appearance & Costumes:**
- `show()`: Makes the object visible.
- `hide()`: Hides the object.
- `next_costume()`: Switches to the next costume in the list, looping back to the first.
- `set_costume_to(costume)`: Switches to a specific costume by index (`int`, `-1` for the last) or by image path (`str`).

**Local Variables & Lists:**
- `set_var(var, value)`: Creates or updates a local variable on the object.
- `change_var_by(var, value)`: Adds `value` to an existing local variable.
- `get_var(var)`: Returns the value of a local variable.
- `create_list(list_name)`: Creates a new empty local list on the object.
- `add_to_list(list_name, data)`: Appends `data` to the local list.
- `remove_from_list(list_name, value)`: Removes `value` from the local list.
- `get_list(list_name)`: Returns the local list.
- `delete_list(list_name)`: Deletes the local list.

**Collisions & Physics:**
- `update_hitbox()`: Recalculates the object's `pygame.Rect` hitbox based on its current position and sprite/custom dimensions.
- `is_colliding_with(other)`: Returns `True` if this object's hitbox overlaps with another `Object`'s hitbox.
- `is_colliding_in_point(x, y)`: Returns `True` if the point `(x, y)` is inside this object's hitbox.
- `get_collision()`: Returns the internal `pygame.Rect` hitbox.
- `is_on_floor()`: Returns `True` if the object is currently resting on top of another collidable, non-UI object.
- `update_physics(game, gravity, limit)`: Internal method called by `Game.loop()` to apply gravity, friction, velocity, and collision resolution.
- `check_collision(objects, axis)`: Internal method used to resolve horizontal or vertical AABB collisions.

---

### `class Fonts`
Helper class to load and store fonts as class attributes for use with `Text` objects.

#### Methods
- `add_font(name, font_name=None, size=50)`: Loads a font and attaches it as `Fonts.<name>`.
  - `name`: Attribute name to store the font under (e.g., `"title"` -> `Fonts.title`).
  - `font_name`: Path to a font file (`.ttf`, `.otf`, `.ttc`, `.woff`), a system font name (`str`), or `None` for Pygame's default font.
  - `size`: Font size in pixels (default: `50`).

---

### `class Text`
Creates and renders text on the game window.

#### Constructor
```python
Text(
    game,
    text,
    font,
    x,
    y,
    visible=True,
    antialiasing=True,
    color=(255, 255, 255),
    background=None
)
```
- `game`: The `Game` instance this text belongs to.
- `text`: The string to display.
- `font`: A font object created via `Fonts.add_font()`.
- `x`, `y`: Top-left screen coordinates where the text will be drawn.
- `visible`: Initial visibility state.
- `antialiasing`: Enables smooth edges on rendered text.
- `color`: RGB tuple for the text color (values `0`–`255`).
- `background`: Optional RGB tuple for the text background color.

#### Methods
- `go_to(x, y)`: Moves the text to `(x, y)`. Coordinates must be integers.
- `set_text_to(text)`: Updates the displayed text (converts input to `str` and re-renders only when changed).
- `set_color_to(color)`: Updates the RGB color tuple (`0`–`255` integers).
- `show()`: Makes the text visible.
- `hide()`: Hides the text.
- `draw(surface)`: Renders the text onto the given Pygame surface (called automatically by `Game.loop()`).

---

## Notes

### Coordinates
PyScratch uses Pygame's standard 2D coordinate system:
- The origin `(0, 0)` is at the **top-left** corner of the window.
- `x` increases to the **right**.
- `y` increases **downward**.
- For `Object` instances, `(x, y)` represents the **center** of the sprite/hitbox.
- For `Text` instances, `(x, y)` represents the **top-left** corner of the rendered text surface.

### Delta Time
When `Game(use_delta=True)` is used, `game.delta_time` stores the time elapsed since the last frame **in seconds** (`elapsed_ms / 1000`). Multiplying movement, gravity, and physics values by `delta_time` ensures consistent behavior across different frame rates. If `use_delta=False`, `delta_time` is fixed at `1`.

### Internal Attributes (`__`)
Attributes prefixed with a double underscore (such as `__fps`, `__gravity`, `__costumes`, and `__collision`) are name-mangled by Python to protect internal framework state. Always use the provided public methods and properties to interact with them.

### Import / SDL Initialization Error
If you get an error like the following (observed on mobile environments such as Pydroid 3; desktop/WinPython behavior has not been verified yet):

```text
pygame.error: Application didn't initialize properly, did you include SDL_main.h in the file containing your main() function?
```
You can work around this by explicitly writing import pygame before importing pyscratch or creating Game().
