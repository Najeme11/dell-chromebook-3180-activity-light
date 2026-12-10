# Builds a Windows resource object (.syso) holding the app icon, so `go build` embeds it in the exe.
import struct, io, sys
from PIL import Image

SRC = sys.argv[1]              # large PNG with transparency
sizes_dib = [16, 32, 48, 64]   # classic BMP-format icon images
sizes_png = [256]              # PNG-format image (what Windows expects for 256x256)
base = Image.open(SRC).convert('RGBA')

def dib(size):
    im = base.resize((size, size), Image.LANCZOS)
    px = im.load()
    xor = bytearray(); 
    for y in range(size - 1, -1, -1):          # bottom-up BGRA
        for x in range(size):
            r, g, b, a = px[x, y]
            xor += bytes((b, g, r, a))
    row = ((size + 31) // 32) * 4              # AND mask, 1bpp, all zero (alpha does the work)
    andmask = bytes(row * size)
    hdr = struct.pack('<IiiHHIIiiII', 40, size, size * 2, 1, 32, 0, len(xor) + len(andmask), 0, 0, 0, 0)
    return hdr + bytes(xor) + andmask

def png(size):
    buf = io.BytesIO(); base.resize((size, size), Image.LANCZOS).save(buf, 'PNG', optimize=True); return buf.getvalue()

images = [(s, dib(s)) for s in sizes_dib] + [(s, png(s)) for s in sizes_png]

# GRPICONDIR
grp = struct.pack('<HHH', 0, 1, len(images))
for i, (s, data) in enumerate(images, 1):
    grp += struct.pack('<BBBBHHIH', 0 if s >= 256 else s, 0 if s >= 256 else s, 0, 0, 1, 32, len(data), i)

blobs = [data for _, data in images] + [grp]          # RT_ICON ids 1..N, then RT_GROUP_ICON id 1
n = len(images)

def build(machine, reloc_type):
    def d(named, ids): return struct.pack('<IIHHHH', 0, 0, 0, 0, named, ids)
    def e(name, off, sub): return struct.pack('<II', name, off | (0x80000000 if sub else 0))
    root = 16 + 2 * 8
    icon_dir = 16 + n * 8
    grp_dir = 16 + 8
    off_icon = root
    off_grp = off_icon + icon_dir
    lang_base = off_grp + grp_dir               # one language dir (24 bytes) per resource
    entries_base = lang_base + 24 * (n + 1)     # data entries (16 bytes each)
    data_base = entries_base + 16 * (n + 1)
    # layout of blobs
    offs, cur = [], data_base
    for b in blobs:
        offs.append(cur); cur += (len(b) + 3) & ~3
    sec = bytearray()
    sec += d(0, 2) + e(3, off_icon, True) + e(14, off_grp, True)
    sec += d(0, n) + b''.join(e(i + 1, lang_base + 24 * i, True) for i in range(n))
    sec += d(0, 1) + e(1, lang_base + 24 * n, True)
    for i in range(n + 1):
        sec += d(0, 1) + e(0x0409, entries_base + 16 * i, False)
    relocs = []
    for i, b in enumerate(blobs):
        relocs.append(len(sec))                  # OffsetToData field position
        sec += struct.pack('<IIII', offs[i], len(b), 0, 0)
    for i, b in enumerate(blobs):
        assert len(sec) == offs[i], (len(sec), offs[i])
        sec += b + bytes((-len(b)) % 4)
    rel = b''.join(struct.pack('<IIH', r, 0, reloc_type) for r in relocs)
    ptr_raw = 20 + 40
    ptr_rel = ptr_raw + len(sec)
    ptr_sym = ptr_rel + len(rel)
    hdr = struct.pack('<HHIIIHH', machine, 1, 0, ptr_sym, 1, 0, 0)
    sh = struct.pack('<8sIIIIIIHHI', b'.rsrc', 0, 0, len(sec), ptr_raw, ptr_rel, 0, len(relocs), 0, 0x40000040)
    sym = struct.pack('<8sIhHBB', b'.rsrc', 0, 1, 0, 3, 0)
    return hdr + sh + bytes(sec) + rel + sym + struct.pack('<I', 4)

open('rsrc_windows_amd64.syso', 'wb').write(build(0x8664, 3))   # IMAGE_REL_AMD64_ADDR32NB
open('rsrc_windows_386.syso', 'wb').write(build(0x014c, 7))     # IMAGE_REL_I386_DIR32NB
print('ok', [s for s, _ in images])
