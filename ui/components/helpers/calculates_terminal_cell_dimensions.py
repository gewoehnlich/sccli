import fcntl
import struct
import termios


class CalculatesTerminalCellDimensions:
    def terminal_cell_dimensions(self) -> tuple[int, int]:
        size = fcntl.ioctl(1, termios.TIOCGWINSZ, b"\0" * 8)

        rows, columns, width_px, height_px = struct.unpack("HHHH", size)

        cell_height: int = height_px // rows

        cell_width: int = width_px // columns

        return (cell_height, cell_width)
