import time

try:
    import board  # type: ignore
    BOARD_MODE = True
except ImportError:
    BOARD_MODE = False

if BOARD_MODE:
    import digitalio
    import pwmio
else:
    try:
        from machine import Pin, PWM, UART
    except ImportError as exc:
        raise RuntimeError(
            "This script requires either CircuitPython's 'board' module or MicroPython's 'machine' module."
        ) from exc

# Onboard LED on RP2040 boards
if BOARD_MODE:
    if hasattr(board, "LED"):
        led = digitalio.DigitalInOut(board.LED)
        led.direction = digitalio.Direction.OUTPUT
    else:
        led = None
else:
    led = Pin("LED", Pin.OUT)

# Blink onboard LED at startup
if led is not None:
    for _ in range(10):
        led.value = True
        time.sleep(1)
        led.value = False
        time.sleep(2)

# USB serial output: writes to the REPL / serial monitor over USB CDC.
# This does not use GPIO TX/RX pins, so it does not conflict with the servo signals.
if BOARD_MODE:
    def write_serial(message):
        print(message)
else:
    uart = UART(0, 115200)

    def write_serial(message):
        uart.write((str(message) + "\n").encode())

write_serial("Hello, this is working great!")

# --- Servo pins ---
if BOARD_MODE:
    SERVO_X_PIN = board.GP0
    SERVO_Y_PIN = board.GP1
    JOY_UP = board.GP2
    JOY_DOWN = board.GP3
    JOY_LEFT = board.GP4
    JOY_RIGHT = board.GP5
else:
    SERVO_X_PIN = 0
    SERVO_Y_PIN = 1
    JOY_UP = 2
    JOY_DOWN = 3
    JOY_LEFT = 4
    JOY_RIGHT = 5

# --- Servo setup ---
if BOARD_MODE:
    servo_x = pwmio.PWMOut(board.GP0, frequency=50, duty_cycle=0)
    servo_y = pwmio.PWMOut(board.GP1, frequency=50, duty_cycle=0)
else:
    servo_x = PWM(Pin(SERVO_X_PIN))
    servo_y = PWM(Pin(SERVO_Y_PIN))
    servo_x.freq(50)
    servo_y.freq(50)

# --- Joystick setup ---
if BOARD_MODE:
    up = digitalio.DigitalInOut(board.GP2)
    up.direction = digitalio.Direction.INPUT
    up.pull = digitalio.Pull.UP

    down = digitalio.DigitalInOut(board.GP3)
    down.direction = digitalio.Direction.INPUT
    down.pull = digitalio.Pull.UP

    left = digitalio.DigitalInOut(board.GP4)
    left.direction = digitalio.Direction.INPUT
    left.pull = digitalio.Pull.UP

    right = digitalio.DigitalInOut(board.GP5)
    right.direction = digitalio.Direction.INPUT
    right.pull = digitalio.Pull.UP
else:
    up = Pin(JOY_UP, Pin.IN, Pin.PULL_UP)
    down = Pin(JOY_DOWN, Pin.IN, Pin.PULL_UP)
    left = Pin(JOY_LEFT, Pin.IN, Pin.PULL_UP)
    right = Pin(JOY_RIGHT, Pin.IN, Pin.PULL_UP)


def set_servo_angle(pwm, angle):
    angle = max(-90, min(90, angle))
    pulse_us = 500 + int((angle + 90) * (2000 / 180))
    duty = int((pulse_us / 20000) * 65535)
    if BOARD_MODE:
        pwm.duty_cycle = duty
    else:
        pwm.duty_u16(duty)


# Optional: neutral point at startup
set_servo_angle(servo_x, 0)
set_servo_angle(servo_y, 0)


def get_joystick_axes():
    x_dir = 0
    y_dir = 0

    # Active-low joystick: pressed = 0, released = 1
    if right.value == 0 if BOARD_MODE else right.value() == 0:
        x_dir = 1
    elif left.value == 0 if BOARD_MODE else left.value() == 0:
        x_dir = -1

    if up.value == 0 if BOARD_MODE else up.value() == 0:
        y_dir = 1
    elif down.value == 0 if BOARD_MODE else down.value() == 0:
        y_dir = -1

    return x_dir, y_dir


def get_active_direction(x_dir, y_dir):
    if x_dir == 1:
        return "RIGHT"
    if x_dir == -1:
        return "LEFT"
    if y_dir == 1:
        return "UP"
    if y_dir == -1:
        return "DOWN"
    return "CENTER"


while True:
    x_dir, y_dir = get_joystick_axes()

    write_serial(x_dir)
    write_serial(y_dir)

    # Convert direction to servo angle
    x_angle = x_dir * 90
    y_angle = y_dir * 90

    set_servo_angle(servo_x, x_angle)
    set_servo_angle(servo_y, y_angle)

    direction = get_active_direction(x_dir, y_dir)
    write_serial(direction)

    if BOARD_MODE:
        time.sleep(0.02)
    else:
        time.sleep_ms(20)
