#!/usr/bin/env python3
import struct, zlib, math

def make_png(size):
    bg = (15, 23, 42)
    accent = (59, 130, 246)
    white = (241, 245, 249)

    pixels = []
    cx, cy = size // 2, size // 2
    r = size * 0.42
    inner_r = size * 0.28

    for y in range(size):
        row = []
        for x in range(size):
            dx, dy = x - cx, y - cy
            dist = math.sqrt(dx*dx + dy*dy)

            if dist <= r:
                if dist >= r - size*0.06:
                    t = (dist - (r - size*0.06)) / (size*0.06)
                    row.extend([int(bg[0]*(1-t)+accent[0]*t), int(bg[1]*(1-t)+accent[1]*t), int(bg[2]*(1-t)+accent[2]*t), 255])
                else:
                    leaf_size = size * 0.12
                    in_leaf = False
                    for angle, lx, ly in [(0, 0, -1), (2.094, 0.866, 0.5), (4.189, -0.866, 0.5)]:
                        lx2 = cx + lx * inner_r * 0.7
                        ly2 = cy + ly * inner_r * 0.7
                        ldx, ldy = x - lx2, y - ly2
                        if math.sqrt(ldx*ldx + ldy*ldy) < leaf_size:
                            in_leaf = True
                            break
                    stem_half = size * 0.025
                    in_stem = abs(dx) < stem_half and dy > -inner_r * 0.1 and dy < inner_r * 0.4
                    if in_leaf or in_stem:
                        row.extend([accent[0], accent[1], accent[2], 255])
                    else:
                        row.extend([bg[0], bg[1], bg[2], 255])
            else:
                row.extend([0, 0, 0, 0])
        pixels.append(row)

    def write_chunk(chunk_type, data):
        c = zlib.crc32(chunk_type + data) & 0xffffffff
        return struct.pack('>I', len(data)) + chunk_type + data + struct.pack('>I', c)

    raw = b''
    for row in pixels:
        raw += b'\x00' + bytes(row)

    compressed = zlib.compress(raw, 9)
    png = b'\x89PNG\r\n\x1a\n'
    png += write_chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0))
    png += write_chunk(b'IDAT', compressed)
    png += write_chunk(b'IEND', b'')
    return png

for size, name in [(192, 'icon-192.png'), (512, 'icon-512.png')]:
    data = make_png(size)
    with open(name, 'wb') as f:
        f.write(data)
    print(f"Created {name} ({size}x{size})")
