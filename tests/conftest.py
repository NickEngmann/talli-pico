"""Auto-generated conftest.py -- mocks CircuitPython hardware modules.

Provides:
- 50+ CircuitPython modules pre-mocked before any test imports
- microcontroller.nvm as a real bytearray(256) for NVM read/write testing
- source_module fixture: loads repo .py files with while-True loops stripped via AST
  (all other module-level code runs: imports, assignments, function defs, class defs,
  hardware init calls -- all safe because hardware modules are mocked)
- nvm fixture: direct NVM access, auto-reset between tests
"""
import sys
import os
import ast
import types
import glob as _glob
from unittest.mock import MagicMock
import pytest

# --- Protect built-in 'code' module from code.py shadow ---
_saved_path = list(sys.path)
sys.path = [p for p in sys.path if not p.startswith('/workspace')]
try:
    if 'code' in sys.modules:
        _builtin_code = sys.modules['code']
    else:
        import code as _builtin_code
except Exception:
    _builtin_code = None
finally:
    sys.path = _saved_path

# --- Mock ALL CircuitPython built-in modules ---
_CP_MODULES = [
    'board', 'digitalio', 'analogio', 'busio', 'displayio', 'framebufferio',
    'microcontroller', 'alarm', 'neopixel', 'time', 'storage', 'supervisor',
    'usb_hid', 'usb_cdc', 'wifi', 'socketpool', 'ssl', 'rtc', 'watchdog',
    'countio', 'rotaryio', 'keypad', 'pwmio', 'touchio', 'audiobusio',
    'audiocore', 'audiomixer', 'audiopwmio', 'sharpdisplay', 'terminalio',
    'vectorio', 'rainbowio', 'paralleldisplaybus', 'fourwire',
    'adafruit_seesaw', 'adafruit_seesaw.seesaw', 'adafruit_seesaw.rotaryio',
    'adafruit_seesaw.neopixel', 'adafruit_seesaw.digitalio',
    'adafruit_display_text', 'adafruit_display_text.label',
    'adafruit_display_text.scrolling_label', 'adafruit_display_text.bitmap_label',
    'adafruit_bitmap_font', 'adafruit_bitmap_font.bitmap_font',
    'adafruit_displayio_ssd1306', 'adafruit_displayio_ssd1681',
    'adafruit_displayio_sh1107', 'adafruit_displayio_ili9341',
    'adafruit_motor', 'adafruit_motor.motor', 'adafruit_motor.servo',
    'adafruit_motor.stepper', 'adafruit_neopixel',
    'adafruit_hid', 'adafruit_hid.keyboard', 'adafruit_hid.keycode',
    'adafruit_hid.mouse', 'adafruit_hid.consumer_control',
    'adafruit_bus_device', 'adafruit_bus_device.i2c_device',
    'adafruit_bus_device.spi_device',
    'adafruit_register', 'adafruit_register.i2c_struct',
    'adafruit_requests', 'adafruit_minimqtt', 'adafruit_minimqtt.adafruit_minimqtt',
    'adafruit_io', 'adafruit_io.adafruit_io',
    'adafruit_dht', 'adafruit_bme280', 'adafruit_bmp280',
    'adafruit_lis3dh', 'adafruit_lsm6ds', 'adafruit_mpu6050',
    'adafruit_ads1x15', 'adafruit_ads1x15.ads1115', 'adafruit_ads1x15.analog_in',
    'adafruit_pca9685', 'adafruit_servokit', 'nvm',
]

for _mod in _CP_MODULES:
    sys.modules[_mod] = MagicMock()

# Import hook: auto-mock ANY unknown module during source file loading
# Catches custom libraries not in _CP_MODULES (e.g., project-specific adafruit variants)
# Uses find_spec (Python 3.4+) since find_module is deprecated and ignored in Python 3.12
import importlib.abc
import importlib.machinery

class _AutoMockFinder(importlib.abc.MetaPathFinder):
    """Meta-path finder that auto-mocks missing modules instead of raising ImportError."""
    _BUILTIN_SKIP = {
        'os', 'sys', 'json', 'time', 'datetime', 'math', 're', 'pathlib',
        'subprocess', 'shutil', 'collections', 'functools', 'itertools',
        'logging', 'typing', 'dataclasses', 'enum', 'copy', 'io',
        'threading', 'multiprocessing', 'socket', 'http', 'urllib',
        'hashlib', 'base64', 'struct', 'array', 'configparser', 'argparse',
        'unittest', 'pytest', 'glob', 'fnmatch', 'csv', 'string', 'code',
    }
    _active = False

    def find_spec(self, name, path, target=None):
        if not self._active:
            return None
        top = name.split('.')[0]
        if top in self._BUILTIN_SKIP:
            return None
        if name in sys.modules:
            return None
        # Create a mock module and register it
        mock = MagicMock()
        mock.__name__ = name
        mock.__spec__ = importlib.machinery.ModuleSpec(name, None)
        sys.modules[name] = mock
        return mock.__spec__

_auto_mocker = _AutoMockFinder()
sys.meta_path.insert(0, _auto_mocker)

# Restore built-in code module after mocking
if _builtin_code:
    sys.modules['code'] = _builtin_code

# Board pin attributes
_board = sys.modules['board']
for _pin in ['GP0','GP1','GP2','GP3','GP4','GP5','GP6','GP7','GP8','GP9',
             'GP10','GP11','GP12','GP13','GP14','GP15','GP16','GP17','GP18','GP19',
             'GP20','GP21','GP22','GP25','GP26','GP27','GP28',
             'SCL','SDA','SCK','MOSI','MISO','TX','RX',
             'A0','A1','A2','A3','D0','D1','D2','D3','D4','D5','D6','D7',
             'LED','NEOPIXEL','BUTTON']:
    setattr(_board, _pin, MagicMock(name=f"board.{_pin}"))

# Real bytearray for microcontroller.nvm (NOT a mock -- byte read/write works)
_nvm = bytearray(256)
sys.modules['microcontroller'].nvm = _nvm

# Storage mock
_storage = sys.modules['storage']
_mount = MagicMock()
_mount.__truediv__ = lambda self, other: f"/mock_fs/{other}"
_storage.getmount.return_value = _mount


def _is_while_true(node):
    """Check if an AST node is a while-True/while-1 loop."""
    if not isinstance(node, ast.While):
        return False
    test = node.test
    if isinstance(test, ast.Constant) and test.value in (True, 1):
        return True
    if isinstance(test, ast.NameConstant) and test.value is True:
        return True  # Python 3.7 compat
    return False


def _strip_while_true_from_body(body):
    """Recursively strip while-True loops from a list of AST nodes.

    Removes while-True/while-1 at any nesting level — module top-level,
    inside functions, inside if/try blocks, etc. These infinite loops
    would hang forever in a test container.
    """
    new_body = []
    for node in body:
        if _is_while_true(node):
            continue  # Skip infinite loop
        # Recurse into function/class/if/try/for/with bodies
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            node.body = _strip_while_true_from_body(node.body)
        elif isinstance(node, ast.ClassDef):
            node.body = _strip_while_true_from_body(node.body)
        elif isinstance(node, ast.If):
            node.body = _strip_while_true_from_body(node.body)
            if node.orelse:
                node.orelse = _strip_while_true_from_body(node.orelse)
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
            node.body = _strip_while_true_from_body(node.body)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            node.body = _strip_while_true_from_body(node.body)
        elif isinstance(node, ast.Try):
            node.body = _strip_while_true_from_body(node.body)
            for handler in node.handlers:
                handler.body = _strip_while_true_from_body(handler.body)
            if node.orelse:
                node.orelse = _strip_while_true_from_body(node.orelse)
            if node.finalbody:
                node.finalbody = _strip_while_true_from_body(node.finalbody)
        new_body.append(node)
    return new_body


def _strip_while_true(source_path):
    """Parse source file and recursively strip while-True loops.

    Keeps ALL other code: imports, assignments (including hardware init like
    `seesaw = seesaw.Seesaw(i2c)` which runs safely against mocks), function
    and class definitions, if/try blocks, etc.

    Removes `while True:` / `while 1:` at ALL nesting levels — module top-level
    and inside functions/classes/if/try blocks.
    """
    with open(source_path) as f:
        source = f.read()
    try:
        tree = ast.parse(source)
        tree.body = _strip_while_true_from_body(tree.body)
        ast.fix_missing_locations(tree)
        return compile(tree, source_path, 'exec')
    except SyntaxError:
        return compile(source, source_path, 'exec')


@pytest.fixture(autouse=True)
def _reset_nvm():
    """Reset NVM to zeros before each test for isolation."""
    _nvm[:] = bytearray(256)
    yield


@pytest.fixture
def nvm():
    """Direct access to the NVM bytearray."""
    return _nvm


class _SourceProxy:
    """Proxy that forwards attribute writes back to the originating module.

    When a test does source_module.locked = True, this actually sets mod.locked
    on the real module object, so functions like save_state() see the update
    in their __globals__ dict.
    """
    def __init__(self):
        object.__setattr__(self, '_modules', [])
        object.__setattr__(self, '_attr_to_mod', {})

    def _add_module(self, mod):
        self._modules.append(mod)
        for attr in dir(mod):
            if not attr.startswith('_'):
                self._attr_to_mod[attr] = mod

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        for mod in reversed(self._modules):
            try:
                return getattr(mod, name)
            except AttributeError:
                continue
        raise AttributeError(f"source_module has no attribute '{name}'")

    def __setattr__(self, name, value):
        if name.startswith('_'):
            object.__setattr__(self, name, value)
            return
        if name in self._attr_to_mod:
            setattr(self._attr_to_mod[name], name, value)
        elif self._modules:
            setattr(self._modules[0], name, value)

    def __delattr__(self, name):
        if name.startswith('_'):
            object.__delattr__(self, name)
            return
        if name in self._attr_to_mod:
            try:
                delattr(self._attr_to_mod[name], name)
            except AttributeError:
                pass
        elif self._modules:
            try:
                delattr(self._modules[0], name)
            except AttributeError:
                pass

    def __dir__(self):
        return sorted(self._attr_to_mod.keys())


@pytest.fixture
def source_module():
    """Load all .py source files from repo root with while-True loops stripped.

    All hardware modules are mocked, so module-level init code runs safely:
    - `import microcontroller` -> gets mock with real nvm bytearray
    - `seesaw = seesaw.Seesaw(i2c)` -> gets a MagicMock (safe)
    - `locked = load_state()` -> calls the real function -> reads mock nvm
    - `while True:` -> STRIPPED by AST (would hang forever)

    Returns a _SourceProxy that forwards attribute writes back to the actual
    module, so setting source_module.locked = True propagates to the function's
    globals dict and save_state() sees the updated value.
    """
    repo_root = '/workspace/repo'
    proxy = _SourceProxy()

    for py_file in sorted(_glob.glob(os.path.join(repo_root, '*.py'))):
        basename = os.path.basename(py_file)
        if basename.startswith('test_') or basename in ('conftest.py', 'setup.py'):
            continue

        mod_name = os.path.splitext(basename)[0]
        if mod_name == 'code':
            mod_name = 'code_mod'

        try:
            code_obj = _strip_while_true(py_file)
            mod = types.ModuleType(mod_name)
            mod.__file__ = py_file
            # Pre-populate module dict with mocked modules for bare imports
            for cm in _CP_MODULES:
                short = cm.split('.')[-1]
                mod.__dict__[short] = sys.modules[cm]
            _auto_mocker._active = True  # Enable catch-all mock for unknown imports
            try:
                exec(code_obj, mod.__dict__)
            finally:
                _auto_mocker._active = False
            sys.modules[mod_name] = mod  # Register so @patch('mod_name.x') works

            proxy._add_module(mod)
        except Exception as e:
            _auto_mocker._active = False
            print(f"[conftest] Warning loading {basename}: {e}")
            continue

    return proxy
