"""Write a quiet two-note reminder using only the standard library."""
import math
import struct
import sys
import wave

with wave.open(sys.argv[1], "wb") as wav:
    wav.setparams((1, 2, 24000, 0, "NONE", "NONE"))
    for hz in (660, 880):
        samples = (9000 * math.sin(math.pi * i / 6000) ** 2 *
                   math.sin(2 * math.pi * hz * i / 24000) for i in range(6000))
        wav.writeframes(b"".join(struct.pack("<h", round(x)) for x in samples))
