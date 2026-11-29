#!/usr/bin/env python3
"""
Assembles the final 1024x1024 PNG from pre-rendered tiles.
Uses ONLY Python stdlib (os, struct, zlib).
Deterministic PNG encoder: no timestamps, no randomness, no network.
Running main.py twice must produce byte-identical files.
"""

import os
import struct
import zlib
from pathlib import Path

# Tile positions (x, y) on the 1024x1024 canvas
TILE_POSITIONS = {
    "masthead": (20, 10),           # 984x100
    "regions_bar": (20, 112),       # 984x22
    "utc_strip": (20, 134),         # 984x20
    "lead_1": (20, 156),            # 324x200
    "lead_2": (352, 156),           # 324x200
    "lead_3": (684, 156),           # 324x200
    "mid_1": (20, 356),             # 190x172
    "mid_2": (218, 356),            # 190x172
    "mid_3": (416, 356),            # 190x172
    "mid_4": (614, 356),            # 190x172
    "mid_5": (812, 356),            # 190x172
    "low_1": (20, 528),             # 190x172
    "low_2": (218, 528),            # 190x172
    "low_3": (416, 528),            # 190x172
    "low_4": (614, 528),            # 190x172
    "low_5": (812, 528),            # 190x172
    "numbers_strip": (20, 700),     # 984x38
    "map": (20, 742),               # 320x156
    "also_on": (352, 742),          # 652x156
    "crypto_band": (20, 902),       # 984x28
    "date_check": (20, 934),        # 984x58
    "footer": (20, 996),            # 984x14
}

# Tile dimensions (width, height)
TILE_SIZES = {
    "masthead": (984, 100),
    "regions_bar": (984, 22),
    "utc_strip": (984, 20),
    "lead_1": (324, 200),
    "lead_2": (324, 200),
    "lead_3": (324, 200),
    "mid_1": (190, 172),
    "mid_2": (190, 172),
    "mid_3": (190, 172),
    "mid_4": (190, 172),
    "mid_5": (190, 172),
    "low_1": (190, 172),
    "low_2": (190, 172),
    "low_3": (190, 172),
    "low_4": (190, 172),
    "low_5": (190, 172),
    "numbers_strip": (984, 38),
    "map": (320, 156),
    "also_on": (652, 156),
    "crypto_band": (984, 28),
    "date_check": (984, 58),
    "footer": (984, 14),
}

# Paper color (background)
PAPER_RGBA = (241, 236, 224, 255)

ASSETS_DIR = Path("/home/hatch/workspace/makefun/news-image-20261128/assets")
OUT_DIR = Path("/home/hatch/workspace/makefun/news-image-20261128/out")
OUT_FILE = OUT_DIR / "entry.png"


def paeth_predictor(a, b, c):
    """Paeth predictor for PNG filter type 4."""
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    elif pb <= pc:
        return b
    else:
        return c


def encode_png(width, height, pixels):
    """
    Encode RGBA pixels to PNG bytes using only stdlib.
    pixels: flat list of RGBA tuples, row-major order, length = width * height
    Returns PNG bytes.
    """
    # PNG signature
    png = b'\x89PNG\r\n\x1a\n'

    # IHDR chunk
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff
    png += struct.pack('>I', len(ihdr_data)) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)

    # IDAT chunk - compress scanlines with filter type 0 (None) for determinism
    # Each scanline: filter byte (0) + RGBA data for that row
    scanlines = bytearray()
    for y in range(height):
        scanlines.append(0)  # filter type 0 (None)
        row_start = y * width * 4
        row_end = row_start + width * 4
        for i in range(row_start, row_end, 4):
            r, g, b, a = pixels[i // 4]
            scanlines.extend(struct.pack('BBBB', r, g, b, a))

    # Compress with fixed compression level for determinism
    compressor = zlib.compressobj(level=6, wbits=zlib.MAX_WBITS)
    compressed = compressor.compress(scanlines) + compressor.flush()

    idat_crc = zlib.crc32(b'IDAT' + compressed) & 0xffffffff
    png += struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', idat_crc)

    # IEND chunk
    iend_crc = zlib.crc32(b'IEND') & 0xffffffff
    png += struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)

    return png


def read_png_rgba(filepath):
    """
    Read a PNG file and return (width, height, pixels) where pixels is a flat list
    of RGBA tuples in row-major order.
    Only supports 8-bit RGBA (color type 6), no interlacing.
    Handles all filter types (0-4).
    """
    with open(filepath, 'rb') as f:
        data = f.read()

    # Verify PNG signature
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f"Not a valid PNG: {filepath}")

    # Parse chunks
    pos = 8
    width = height = None
    idat_data = bytearray()

    while pos < len(data):
        length = struct.unpack('>I', data[pos:pos+4])[0]
        pos += 4
        chunk_type = data[pos:pos+4]
        pos += 4
        chunk_data = data[pos:pos+length]
        pos += length
        crc = struct.unpack('>I', data[pos:pos+4])[0]
        pos += 4

        if chunk_type == b'IHDR':
            width, height, bit_depth, color_type, compression, filter_method, interlace = \
                struct.unpack('>IIBBBBB', chunk_data[:13])
            if color_type != 6:
                raise ValueError(f"Only RGBA (color type 6) supported, got {color_type}")
            if bit_depth != 8:
                raise ValueError(f"Only 8-bit depth supported, got {bit_depth}")
            if interlace != 0:
                raise ValueError("Interlaced PNG not supported")
        elif chunk_type == b'IDAT':
            idat_data.extend(chunk_data)
        elif chunk_type == b'IEND':
            break

    if width is None or height is None:
        raise ValueError("No IHDR chunk found")

    # Decompress IDAT data
    decompressed = zlib.decompress(bytes(idat_data))

    # Unfilter scanlines - handle all filter types 0-4
    pixels = [PAPER_RGBA] * (width * height)
    row_bytes = width * 4 + 1  # +1 for filter byte
    prev_row = None

    for y in range(height):
        row_start = y * row_bytes
        filter_type = decompressed[row_start]
        filtered = decompressed[row_start + 1:row_start + row_bytes]

        # Reconstruct row based on filter type
        row = bytearray(width * 4)
        for x in range(width * 4):
            f = filtered[x]
            if filter_type == 0:  # None
                recon = f
            elif filter_type == 1:  # Sub
                left = row[x - 4] if x >= 4 else 0
                recon = (f + left) & 0xff
            elif filter_type == 2:  # Up
                up = prev_row[x] if prev_row else 0
                recon = (f + up) & 0xff
            elif filter_type == 3:  # Average
                left = row[x - 4] if x >= 4 else 0
                up = prev_row[x] if prev_row else 0
                recon = (f + ((left + up) // 2)) & 0xff
            elif filter_type == 4:  # Paeth
                left = row[x - 4] if x >= 4 else 0
                up = prev_row[x] if prev_row else 0
                up_left = prev_row[x - 4] if prev_row and x >= 4 else 0
                p = left + up - up_left
                pa = abs(p - left)
                pb = abs(p - up)
                pc = abs(p - up_left)
                if pa <= pb and pa <= pc:
                    pred = left
                elif pb <= pc:
                    pred = up
                else:
                    pred = up_left
                recon = (f + pred) & 0xff
            else:
                recon = f  # fallback
            row[x] = recon

        # Store reconstructed row
        for x in range(width):
            i = x * 4
            r, g, b, a = row[i], row[i+1], row[i+2], row[i+3]
            pixels[y * width + x] = (r, g, b, a)

        prev_row = row

    return width, height, pixels


def composite_tile(canvas_pixels, canvas_width, canvas_height, tile_pixels, tile_width, tile_height, dx, dy):
    """Composite a tile onto the canvas at position (dx, dy) with alpha blending."""
    for ty in range(tile_height):
        cy = dy + ty
        if cy < 0 or cy >= canvas_height:
            continue
        for tx in range(tile_width):
            cx = dx + tx
            if cx < 0 or cx >= canvas_width:
                continue

            src_idx = ty * tile_width + tx
            dst_idx = cy * canvas_width + cx

            sr, sg, sb, sa = tile_pixels[src_idx]
            dr, dg, db, da = canvas_pixels[dst_idx]

            # Alpha blending: src over dst
            if sa == 255:
                canvas_pixels[dst_idx] = (sr, sg, sb, 255)
            elif sa > 0:
                sa_norm = sa / 255.0
                da_norm = da / 255.0
                out_a = sa_norm + da_norm * (1 - sa_norm)
                if out_a > 0:
                    out_r = int((sr * sa_norm + dr * da_norm * (1 - sa_norm)) / out_a)
                    out_g = int((sg * sa_norm + dg * da_norm * (1 - sa_norm)) / out_a)
                    out_b = int((sb * sa_norm + db * da_norm * (1 - sa_norm)) / out_a)
                    out_a = int(out_a * 255)
                    canvas_pixels[dst_idx] = (out_r, out_g, out_b, out_a)
                else:
                    canvas_pixels[dst_idx] = (0, 0, 0, 0)


def main():
    print("Assembling final image...")

    # Create canvas filled with paper color
    canvas_width, canvas_height = 1024, 1024
    canvas_pixels = [PAPER_RGBA] * (canvas_width * canvas_height)

    # Composite each tile in order
    for tile_name, (dx, dy) in TILE_POSITIONS.items():
        tile_path = ASSETS_DIR / f"{tile_name}.png"
        if not tile_path.exists():
            print(f"  WARNING: Missing tile {tile_name}.png")
            continue

        tile_width, tile_height, tile_pixels = read_png_rgba(tile_path)
        expected_w, expected_h = TILE_SIZES[tile_name]
        if tile_width != expected_w or tile_height != expected_h:
            print(f"  WARNING: {tile_name} size mismatch: got {tile_width}x{tile_height}, expected {expected_w}x{expected_h}")

        composite_tile(canvas_pixels, canvas_width, canvas_height,
                       tile_pixels, tile_width, tile_height, dx, dy)
        print(f"  Composited {tile_name} at ({dx}, {dy})")

    # Encode to PNG
    png_bytes = encode_png(canvas_width, canvas_height, canvas_pixels)

    # Write output
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_FILE, 'wb') as f:
        f.write(png_bytes)

    file_size = len(png_bytes)
    print(f"\nWritten {OUT_FILE} ({file_size} bytes, {file_size/1024:.1f} KiB)")

    # Verify size constraint
    if file_size > 1024 * 1024:
        print(f"  WARNING: File size {file_size} bytes exceeds 1 MiB limit!")
    else:
        print(f"  OK: File size within 1 MiB limit")

    return png_bytes


if __name__ == "__main__":
    main()