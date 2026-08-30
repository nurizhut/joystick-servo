import time

try:
    import board  # CircuitPython device API
    import digitalio
    import pwmio

    BOARD_MODE = True
except ImportError:
    BOARD_MODE = False

    try:
        from machine import Pin, PWM, UART
    except ImportError as exc:
        raise RuntimeError(
            "This script requires the CircuitPython 'board' module or MicroPython's 'machine' module."
        ) from exc




def is_pressed(pin):
    if BOARD_MODE:
        return pin.value == 0
    return pin.value() == 0


def write_serial(message):
    if BOARD_MODE:
        print(message)
    else:
        uart.write((str(message) + "\n").encode())


def set_servo_angle(pwm, angle):
    angle = max(-90, min(90, angle))
    pulse_us = 500 + int((angle + 90) * (2000 / 180))
    duty = int((pulse_us / 20000) * 65535)
    if BOARD_MODE:
        pwm.duty_cycle = duty
    else:
        pwm.duty_u16(duty)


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


def get_joystick_axes(up, down, left, right):
    #x_dir = 0
    #y_dir = 0

    if is_pressed(right):
        x_dir = 1
    elif is_pressed(left):
        x_dir = -1

    if is_pressed(up):
        y_dir = 1
    elif is_pressed(down):
        y_dir = -1

    return x_dir, y_dir


def shoot(servo, trigger_angle=45, rest_angle=0, move_delay=0.15):
    """Move the gun servo to a firing position and return."""
    set_servo_angle(servo, trigger_angle)
    time.sleep(move_delay)
    set_servo_angle(servo, rest_angle)
    time.sleep(move_delay)


def burst(servo, trigger_angle=45, rest_angle=0, shots=3, move_delay=0.12, pause=0.18):
    """Fire several quick shots in a row."""
    for _ in range(shots):
        shoot(servo, trigger_angle, rest_angle, move_delay)
        time.sleep(pause)

def main():
    if BOARD_MODE:

        y_axis_changed = False
        x_axis_changed = False

        # Servo pins
        servo_x = pwmio.PWMOut(board.GP0, frequency=50, duty_cycle=0)
        servo_y = pwmio.PWMOut(board.GP1, frequency=50, duty_cycle=0)
        gun_servo = pwmio.PWMOut(board.GP6, frequency=50, duty_cycle=0)


        gun_trigger = digitalio.DigitalInOut(board.GP7)
        gun_trigger.direction = digitalio.Direction.INPUT
        gun_trigger.pull = digitalio.Pull.UP

        # Joystick pins
        up = digitalio.DigitalInOut(board.GP5)
        up.direction = digitalio.Direction.INPUT
        up.pull = digitalio.Pull.UP

        down = digitalio.DigitalInOut(board.GP4)
        down.direction = digitalio.Direction.INPUT
        down.pull = digitalio.Pull.UP

        right = digitalio.DigitalInOut(board.GP3)
        right.direction = digitalio.Direction.INPUT
        right.pull = digitalio.Pull.UP

        left = digitalio.DigitalInOut(board.GP2)
        left.direction = digitalio.Direction.INPUT
        left.pull = digitalio.Pull.UP


    write_serial("\nversion 1")

    target_x = 0
    target_y = -60
    current_x = 0
    current_y = -60
    step_size = 1

    set_servo_angle(servo_x, current_x)
    set_servo_angle(servo_y, current_y)
    set_servo_angle(gun_servo, 0)

    x_dir = 0
    y_dir = 0

    while True:
        #x_dir, y_dir = get_joystick_axes(up, down, left, right)

        if is_pressed(gun_trigger):
            burst(gun_servo, trigger_angle=45, rest_angle=0, shots=3, move_delay=0.12, pause=0.18)
            time.sleep(1)  # Debounce delay for the trigger

        if is_pressed(right):
            x_dir = 1
            x_axis_changed = True
        elif is_pressed(left):
            x_dir = -1
            x_axis_changed = True
        elif is_pressed(up):
            y_dir = 1
            y_axis_changed = True
        elif is_pressed(down):
            y_dir = -1
            y_axis_changed = True
        else:
            x_dir = 0
            y_dir = 0
            continue

        target_x = x_dir * 90
        target_y = y_dir * 90


        write_serial(f"Current X: {current_x}, Current Y: {current_y}")
        
        direction = get_active_direction(x_dir, y_dir)
        if direction != "CENTER":
            write_serial(direction)

            if x_axis_changed:
                if current_x < target_x:
                    current_x = min(target_x, current_x + step_size)
                elif current_x > target_x:
                    current_x = max(target_x, current_x - step_size)
                set_servo_angle(servo_x, current_x)
                x_axis_changed = False

            if y_axis_changed:
                if current_y < target_y:
                    current_y = min(target_y, current_y + step_size)
                elif current_y > target_y:
                    current_y = max(target_y, current_y - step_size)
                set_servo_angle(servo_y, current_y)
                y_axis_changed = False

        if BOARD_MODE:
            time.sleep(0.02)
        else:
            time.sleep_ms(20)


if __name__ == "__main__":
    main()
