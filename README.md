# Joystick Servo Controller for RP2040 Zero

This project controls two servos using a 4-direction joystick on an RP2040 Zero.

The joystick has separate inputs for:
- Up
- Down
- Left
- Right
- GND

The code maps joystick direction to servo movement:
- Left/Right controls the X-axis servo
- Up/Down controls the Y-axis servo

## Hardware

- RP2040 Zero
- 2 x Servo motors
- 1 x 4-direction joystick module
- Wires
- External 5V power supply for the servos

Important:
- Servo power should not be taken directly from the RP2040 3.3V pin.
- Use a proper 5V supply for the servos and connect the grounds together.

## Wiring

### GPIO mapping

- Servo X signal → GPIO 0
- Servo Y signal → GPIO 1
- Joystick Up → GPIO 2
- Joystick Down → GPIO 3
- Joystick Left → GPIO 4
- Joystick Right → GPIO 5
- Joystick GND → RP2040 GND

### Wiring diagram

```text
RP2040 Zero                Servos / Joystick
----------------------------------------------------
GPIO 0  ------------------> Servo X signal
GPIO 1  ------------------> Servo Y signal
GPIO 2  ------------------> Joystick Up
GPIO 3  ------------------> Joystick Down
GPIO 4  ------------------> Joystick Left
GPIO 5  ------------------> Joystick Right
GND     ------------------> Servo GND
GND     ------------------> Joystick GND
5V      ------------------> Servo VCC (external 5V)
```

If your joystick module uses a shared GND for all direction pins, connect that GND to the RP2040 GND.

## Installation on the device

1. Connect the RP2040 Zero to your computer.
2. Copy the file `code.py` to the RP2040 Zero as the main program.
3. The device should appear as a USB mass storage drive such as `RPI-RP2`.
4. Drag and drop `code.py` to the drive.
5. The RP2040 will run it automatically after reset or when powered on.

## Run / Usage

1. Power the RP2040 and servos.
2. Press the joystick direction buttons.
3. The X servo moves left/right.
4. The Y servo moves up/down.
5. Releasing all directions returns both servos to center position.

## Files

- `code.py` – main MicroPython program

## Troubleshooting

### Servos do not move
- Check that the signal wire is connected to the correct GPIO pin.
- Ensure the servo ground is connected to the RP2040 ground.
- Make sure the servo is powered from 5V and not 3.3V.

### Movement is reversed
- In `code.py`, change the sign of the angle values.
- For example, change:

```python
x_angle = x_dir * 90
y_angle = y_dir * 90
```

to:

```python
x_angle = -x_dir * 90
y_angle = -y_dir * 90
```

### Joystick inputs do not work
- Verify that each direction pin is wired correctly.
- Confirm the joystick ground is connected.
- Make sure the internal pull-ups are enabled in the code.

## License

This project is provided as-is for educational and hobby use.
