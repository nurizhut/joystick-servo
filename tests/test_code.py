import importlib.util
import sys
import types


def load_module_from_path(path):
    spec = importlib.util.spec_from_file_location("joystick_servo_module", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_import_with_board_module(monkeypatch):
    fake_board = types.SimpleNamespace(
        LED="LED",
        GP0=0,
        GP1=1,
        GP2=2,
        GP3=3,
        GP4=4,
        GP5=5,
    )

    fake_digitalio = types.ModuleType("digitalio")

    class FakeDigitalInOut:
        def __init__(self, pin):
            self.pin = pin
            self.value = 1
            self.pull = None
            self.direction = None

    fake_digitalio.DigitalInOut = FakeDigitalInOut
    fake_digitalio.Direction = types.SimpleNamespace(INPUT="INPUT", OUTPUT="OUTPUT")
    fake_digitalio.Pull = types.SimpleNamespace(UP="UP")

    fake_pwmio = types.ModuleType("pwmio")

    class FakePWMOut:
        def __init__(self, pin, frequency=50, duty_cycle=0):
            self.pin = pin
            self.frequency = frequency
            self.duty_cycle = duty_cycle

    fake_pwmio.PWMOut = FakePWMOut

    monkeypatch.setitem(sys.modules, "board", fake_board)
    monkeypatch.setitem(sys.modules, "digitalio", fake_digitalio)
    monkeypatch.setitem(sys.modules, "pwmio", fake_pwmio)

    module = load_module_from_path("/home/nuri/Documents/projects/github/joystick-servo/code.py")

    assert module.get_active_direction(1, 0) == "RIGHT"
    assert module.get_active_direction(-1, 0) == "LEFT"
    assert module.get_active_direction(0, 1) == "UP"
    assert module.get_active_direction(0, 0) == "CENTER"

    up = FakeDigitalInOut("up")
    down = FakeDigitalInOut("down")
    left = FakeDigitalInOut("left")
    right = FakeDigitalInOut("right")
    right.value = 0
    assert module.get_joystick_axes(up, down, left, right) == (1, 0)
