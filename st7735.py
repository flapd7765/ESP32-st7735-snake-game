import machine
import time
import ustruct

def color565(r, g, b):
    return (r & 0xf8) << 8 | (g & 0xfc) << 3 | b >> 3

class ST7735:
    def __init__(self, spi, cs, dc, rst, width=128, height=128):
        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.rst = rst
        self.width = width
        self.height = height
        self.cs.init(self.cs.OUT, value=1)
        self.dc.init(self.dc.OUT, value=0)
        self.rst.init(self.rst.OUT, value=1)
        self.init()

    def _write(self, cmd, data=None):
        self.cs.off()
        self.dc.off()
        self.spi.write(cmd)
        if data:
            self.dc.on()
            self.spi.write(data)
        self.cs.on()

    def init(self):
        self.rst.on()
        time.sleep_ms(5)
        self.rst.off()
        time.sleep_ms(20)
        self.rst.on()
        time.sleep_ms(150)
        self._write(b"\x01") # SWRESET
        time.sleep_ms(150)
        self._write(b"\x11") # SLPOUT
        time.sleep_ms(255)
        self._write(b"\x3A", b"\x05") # COLMOD 16bit
        self._write(b"\x36", b"\x00") # MADCTL
        self._write(b"\x29") # DISPON
        self.fill(0)

    def set_window(self, x0, y0, x1, y1):
        self._write(b"\x2A", ustruct.pack(">HH", x0, x1))
        self._write(b"\x2B", ustruct.pack(">HH", y0, y1))
        self._write(b"\x2C")

    def fill_rect(self, x, y, w, h, color):
        if x >= self.width or y >= self.height: return
        self.set_window(x, y, min(x+w-1, self.width-1), min(y+h-1, self.height-1))
        pixel = ustruct.pack(">H", color)
        self.dc.on()
        self.cs.off()
        for _ in range(w * h):
            self.spi.write(pixel)
        self.cs.on()

    def fill(self, color):
        self.fill_rect(0, 0, self.width, self.height, color)
