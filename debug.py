import curses
import time

import serial
import serial.tools.list_ports

SERIAL_BAUD = 115200
VALID_DIRECTIONS = {"LEFT", "RIGHT", "UP", "DOWN", "CENTER"}


class DirectionMonitor:
    def __init__(self):
        self.serial_port = None
        self.connected = False
        self.status = "Disconnected"
        self.direction = "CENTER"
        self.ports = []
        self.selected_port = None
        self.selected_index = 0
        self.error_message = ""
        self.refresh_ports()

    def refresh_ports(self):
        ports = [p.device for p in serial.tools.list_ports.comports()]
        if not ports:
            ports = ["/dev/ttyACM0", "/dev/ttyACM1", "COM3", "COM4"]

        self.ports = ports
        if not self.ports:
            self.selected_port = None
            self.selected_index = 0
            return

        if self.selected_port not in self.ports:
            self.selected_index = 0
        self.selected_port = self.ports[self.selected_index]

    def cycle_port(self):
        if not self.ports:
            return
        self.selected_index = (self.selected_index + 1) % len(self.ports)
        self.selected_port = self.ports[self.selected_index]

    def connect_serial(self):
        if not self.selected_port:
            self.status = "Please choose a serial port"
            self.error_message = ""
            return

        try:
            if self.serial_port is not None and self.serial_port.is_open:
                self.serial_port.close()

            self.serial_port = serial.Serial(self.selected_port, SERIAL_BAUD, timeout=0.05)
            self.connected = True
            self.status = f"Connected to {self.selected_port}"
            self.error_message = ""
        except Exception as exc:
            self.connected = False
            self.status = "Connection failed"
            self.error_message = str(exc)

    def disconnect_serial(self):
        if self.serial_port is not None and self.serial_port.is_open:
            self.serial_port.close()
        self.serial_port = None
        self.connected = False
        self.status = "Disconnected"

    def read_serial(self):
        if not self.connected or self.serial_port is None:
            return

        try:
            while self.serial_port.in_waiting:
                data = self.serial_port.readline().decode("utf-8", errors="ignore").strip()
                if not data:
                    continue

                direction = data.upper()
                if direction in VALID_DIRECTIONS:
                    self.direction = direction
                else:
                    self.direction = "CENTER"
        except Exception:
            self.connected = False
            self.status = "Serial read error"
            self.direction = "CENTER"

    def render(self, stdscr):
        stdscr.erase()
        stdscr.addstr(0, 0, "Joystick Direction Monitor (curses)")
        stdscr.addstr(2, 0, "Keys: q=quit, r=refresh ports, c=connect, n=next port")
        stdscr.addstr(4, 0, f"Status: {self.status}")

        if self.error_message:
            stdscr.addstr(5, 0, f"Error: {self.error_message}")

        if self.ports:
            stdscr.addstr(7, 0, "Ports:")
            for idx, port in enumerate(self.ports):
                marker = ">" if idx == self.selected_index else " "
                prefix = "*" if port == self.selected_port else " "
                stdscr.addstr(8 + idx, 0, f"{marker} {prefix} {port}")

        box_y = 12
        stdscr.addstr(box_y, 0, "+------------------------+")
        stdscr.addstr(box_y + 1, 0, "|                        |")
        stdscr.addstr(box_y + 2, 0, "|      CURRENT          |")
        stdscr.addstr(box_y + 3, 0, f"|   {self.direction:<8}     |")
        stdscr.addstr(box_y + 4, 0, "|                        |")
        stdscr.addstr(box_y + 5, 0, "+------------------------+")

        stdscr.refresh()

    def handle_key(self, key):
        if key in (ord('q'), ord('Q')):
            return False
        if key in (ord('r'), ord('R')):
            self.refresh_ports()
            self.status = "Ports refreshed"
        elif key in (ord('c'), ord('C')):
            if self.connected:
                self.disconnect_serial()
            else:
                self.connect_serial()
        elif key in (ord('n'), ord('N')):
            self.cycle_port()
            self.status = f"Selected port: {self.selected_port}"
        return True


def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(100)

    monitor = DirectionMonitor()

    while True:
        key = stdscr.getch()
        if key != -1:
            if not monitor.handle_key(key):
                break

        monitor.read_serial()
        monitor.render(stdscr)
        time.sleep(0.05)


if __name__ == "__main__":
    curses.wrapper(main)
