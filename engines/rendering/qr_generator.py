"""
Creator Engine — Deterministic Pure-Python QR Code Generator (ISO/IEC 18004 Versions 1–6, ECC M)
Produces genuine scannable QR matrices for vector SVG and OpenCV raster rendering without paid APIs.
"""

from __future__ import annotations

from typing import List, Tuple

# Galois Field GF(256) with primitive polynomial x^8 + x^4 + x^3 + x^2 + 1 (0x11D)
_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator_poly(deg: int) -> List[int]:
    poly = [1]
    for i in range(deg):
        next_poly = [0] * (len(poly) + 1)
        root = _GF_EXP[i]
        for j, coef in enumerate(poly):
            next_poly[j] ^= coef
            next_poly[j + 1] ^= _gf_mul(coef, root)
        poly = next_poly
    return poly


def _rs_remainder(data: List[int], ec_count: int) -> List[int]:
    gen = _rs_generator_poly(ec_count)
    buf = list(data) + [0] * ec_count
    for i in range(len(data)):
        factor = buf[i]
        if factor != 0:
            for j in range(1, len(gen)):
                buf[i + j] ^= _gf_mul(gen[j], factor)
    return buf[len(data) :]


# Version specs for Error Correction Level M:
# (version, size, total_data_bytes, num_blocks, data_per_block, ec_per_block)
_VERSIONS_ECC_M: Tuple[Tuple[int, int, int, int, int, int], ...] = (
    (1, 21, 16, 1, 16, 10),
    (2, 25, 28, 1, 28, 16),
    (3, 29, 44, 1, 44, 26),
    (4, 33, 64, 2, 32, 18),
    (5, 37, 86, 2, 43, 24),
    (6, 41, 108, 4, 27, 16),
    (7, 45, 124, 4, 31, 18),
    (8, 49, 152, 4, 38, 22),
)


def _select_version(payload_len: int) -> Tuple[int, int, int, int, int, int]:
    # Need 4 bits mode + 8 bits len (for v<=8) + payload_len*8 + 4 bits terminator <= total_data_bytes*8
    for spec in _VERSIONS_ECC_M:
        if payload_len + 2 <= spec[2]:
            return spec
    return _VERSIONS_ECC_M[-1]


def _encode_codewords(payload: str) -> Tuple[int, int, List[int]]:
    raw = payload.encode("utf-8")
    ver, size, total_data_bytes, num_blocks, data_per_block, ec_per_block = _select_version(len(raw))
    max_payload = total_data_bytes - 2
    raw = raw[:max_payload]

    bits: List[int] = []
    # Mode indicator 0100 (Byte mode)
    bits.extend([0, 1, 0, 0])
    # 8-bit character count indicator
    for b in range(7, -1, -1):
        bits.append((len(raw) >> b) & 1)
    for byte in raw:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)
    # Up to 4-bit terminator
    rem = total_data_bytes * 8 - len(bits)
    bits.extend([0] * min(4, max(0, rem)))
    while len(bits) % 8 != 0:
        bits.append(0)

    data_cw: List[int] = []
    for i in range(0, len(bits), 8):
        val = 0
        for b in bits[i : i + 8]:
            val = (val << 1) | b
        data_cw.append(val)

    pad_bytes = (0xEC, 0x11)
    p_idx = 0
    while len(data_cw) < total_data_bytes:
        data_cw.append(pad_bytes[p_idx % 2])
        p_idx += 1

    blocks: List[List[int]] = []
    ecs: List[List[int]] = []
    for b in range(num_blocks):
        chunk = data_cw[b * data_per_block : (b + 1) * data_per_block]
        blocks.append(chunk)
        ecs.append(_rs_remainder(chunk, ec_per_block))

    final_cw: List[int] = []
    for i in range(data_per_block):
        for blk in blocks:
            final_cw.append(blk[i])
    for i in range(ec_per_block):
        for ec in ecs:
            final_cw.append(ec[i])

    return ver, size, final_cw


def _draw_finder(modules: List[List[int]], reserved: List[List[bool]], top: int, left: int, size: int) -> None:
    for r in range(-1, 8):
        for c in range(-1, 8):
            rr, cc = top + r, left + c
            if 0 <= rr < size and 0 <= cc < size:
                is_black = (
                    (0 <= r <= 6 and (c in (0, 6)))
                    or (0 <= c <= 6 and (r in (0, 6)))
                    or (2 <= r <= 4 and 2 <= c <= 4)
                )
                modules[rr][cc] = 1 if is_black else 0
                reserved[rr][cc] = True


def _draw_alignment(modules: List[List[int]], reserved: List[List[bool]], center_r: int, center_c: int) -> None:
    for dr in range(-2, 3):
        for dc in range(-2, 3):
            r, c = center_r + dr, center_c + dc
            dist = max(abs(dr), abs(dc))
            modules[r][c] = 1 if dist in (0, 2) else 0
            reserved[r][c] = True


def _alignment_centers(ver: int, size: int) -> List[int]:
    if ver == 1:
        return []
    if ver <= 6:
        return [6, size - 7]
    # V7 (45): [6, 22, 38], V8 (49): [6, 24, 42]
    mid = (6 + (size - 7)) // 2
    return [6, mid, size - 7]


def _reserve_format_and_timing(ver: int, size: int, modules: List[List[int]], reserved: List[List[bool]]) -> None:
    _draw_finder(modules, reserved, 0, 0, size)
    _draw_finder(modules, reserved, 0, size - 7, size)
    _draw_finder(modules, reserved, size - 7, 0, size)

    # Alignment patterns
    centers = _alignment_centers(ver, size)
    for cr in centers:
        for cc in centers:
            if not reserved[cr][cc]:
                _draw_alignment(modules, reserved, cr, cc)

    # Timing patterns
    for i in range(8, size - 8):
        bit = 1 if i % 2 == 0 else 0
        if not reserved[6][i]:
            modules[6][i] = bit
            reserved[6][i] = True
        if not reserved[i][6]:
            modules[i][6] = bit
            reserved[i][6] = True

    # Dark module
    modules[size - 8][8] = 1
    reserved[size - 8][8] = True

    # Reserve format information areas (filled per mask during selection)
    for i in range(9):
        if not reserved[8][i]:
            reserved[8][i] = True
        if not reserved[i][8]:
            reserved[i][8] = True
    for i in range(size - 8, size):
        reserved[8][i] = True
    for i in range(size - 7, size):
        reserved[i][8] = True

    # Version info area for version >= 7
    if ver >= 7:
        # Compute 18-bit BCH(18,6) version info
        rem = ver << 12
        gen = 0x1F25
        for shift in range(5, -1, -1):
            if rem & (1 << (shift + 12)):
                rem ^= gen << shift
        vbits = (ver << 12) | rem
        for i in range(18):
            bit = (vbits >> i) & 1
            r = i // 3
            c = size - 11 + (i % 3)
            modules[r][c] = bit
            reserved[r][c] = True
            modules[c][r] = bit
            reserved[c][r] = True


def _format_bits_ecc_m(mask: int) -> int:
    # ECC M indicator is 00; format = (0b00 << 3) | mask = mask
    data = mask & 0x7
    rem = data << 10
    gen = 0x537
    for shift in range(4, -1, -1):
        if rem & (1 << (shift + 10)):
            rem ^= gen << shift
    return ((data << 10) | rem) ^ 0x5412


def _apply_format(modules: List[List[int]], size: int, mask: int) -> None:
    fmt = _format_bits_ecc_m(mask)
    for i in range(15):
        bit = (fmt >> i) & 1
        # Copy A: top-left around finder (LSB=bit 0 at (0,8) .. MSB=bit 14 at (8,0))
        if i < 6:
            modules[i][8] = bit
        elif i < 8:
            modules[i + 1][8] = bit
        elif i == 8:
            modules[8][7] = bit
        else:
            modules[8][14 - i] = bit

        # Copy B: top-right horizontal + bottom-left vertical
        if i < 8:
            modules[8][size - 1 - i] = bit
        else:
            modules[size - 15 + i][8] = bit


def _mask_condition(mask: int, r: int, c: int) -> bool:
    if mask == 0:
        return (r + c) % 2 == 0
    if mask == 1:
        return r % 2 == 0
    if mask == 2:
        return c % 3 == 0
    if mask == 3:
        return (r + c) % 3 == 0
    if mask == 4:
        return ((r // 2) + (c // 3)) % 2 == 0
    if mask == 5:
        return ((r * c) % 2 + (r * c) % 3) == 0
    if mask == 6:
        return (((r * c) % 2) + ((r * c) % 3)) % 2 == 0
    return (((r + c) % 2) + ((r * c) % 3)) % 2 == 0


def _penalty_score(mat: List[List[int]]) -> int:
    n = len(mat)
    penalty = 0
    # Rule 1: 5+ consecutive same color in row/col
    for r in range(n):
        run = 1
        for c in range(1, n):
            if mat[r][c] == mat[r][c - 1]:
                run += 1
            else:
                if run >= 5:
                    penalty += 3 + (run - 5)
                run = 1
        if run >= 5:
            penalty += 3 + (run - 5)
    for c in range(n):
        run = 1
        for r in range(1, n):
            if mat[r][c] == mat[r - 1][c]:
                run += 1
            else:
                if run >= 5:
                    penalty += 3 + (run - 5)
                run = 1
        if run >= 5:
            penalty += 3 + (run - 5)
    # Rule 2: 2x2 blocks
    for r in range(n - 1):
        for c in range(n - 1):
            v = mat[r][c]
            if v == mat[r][c + 1] == mat[r + 1][c] == mat[r + 1][c + 1]:
                penalty += 3
    return penalty


def encode_qr_matrix(payload: str) -> List[List[int]]:
    """Return a clean ISO/IEC 18004 QR matrix (0=light, 1=dark) for the input payload."""
    text = (payload or "https://creatorengine.local").strip() or "https://creatorengine.local"
    ver, size, codewords = _encode_codewords(text)
    base_modules = [[0] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]
    _reserve_format_and_timing(ver, size, base_modules, reserved)

    bit_stream: List[int] = []
    for cw in codewords:
        for b in range(7, -1, -1):
            bit_stream.append((cw >> b) & 1)

    # Zigzag placement
    bit_idx = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        row_range = range(size - 1, -1, -1) if upward else range(size)
        for row in row_range:
            for dc in (0, -1):
                cc = col + dc
                if not reserved[row][cc]:
                    val = bit_stream[bit_idx] if bit_idx < len(bit_stream) else 0
                    base_modules[row][cc] = val
                    bit_idx += 1
        upward = not upward
        col -= 2

    best_score = None
    best_mat = None
    for mask in range(8):
        cand = [row[:] for row in base_modules]
        for r in range(size):
            for c in range(size):
                if not reserved[r][c] and _mask_condition(mask, r, c):
                    cand[r][c] ^= 1
        _apply_format(cand, size, mask)
        score = _penalty_score(cand)
        if best_score is None or score < best_score:
            best_score = score
            best_mat = cand

    return best_mat or base_modules


def qr_matrix_to_svg_path(matrix: List[List[int]], x: float, y: float, w: float, h: float, quiet_modules: int = 4) -> str:
    """Build an SVG path string rendering all dark modules of a QR matrix cleanly."""
    n = len(matrix)
    total = n + 2 * quiet_modules
    cell_w = w / total
    cell_h = h / total
    cmds: List[str] = []
    for r in range(n):
        for c in range(n):
            if matrix[r][c]:
                rx = x + (c + quiet_modules) * cell_w
                ry = y + (r + quiet_modules) * cell_h
                cmds.append(f"M{rx:.2f} {ry:.2f}h{cell_w + 0.05:.2f}v{cell_h + 0.05:.2f}h-{cell_w + 0.05:.2f}z")
    return "".join(cmds)
