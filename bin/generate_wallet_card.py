#!/opt/homebrew/bin/python3
"""Generate a Google Wallet visiting card PNG and/or native Generic Pass JWT link.

Usage:
  1) Generate QR code (assets/img/card-qr.png) and ready-to-import Wallet card PNG
     (assets/img/wallet-card.png) for Google Wallet -> Add to Wallet -> Photo / Everything else:
       python3 bin/generate_wallet_card.py png

  2) Generate a native Google Wallet Generic Pass "Add to Google Wallet" URL
     (works in free Demo Mode for your own Google account, or publicly once Publishing Access
     is enabled in the Google Wallet Business Console):
       python3 bin/generate_wallet_card.py jwt \
         --issuer-id 3388000000012345678 \
         --key-file /path/to/gcp-service-account.json
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CARD_URL = "https://itayhadas.github.io/card/"
SITE_URL = "https://itayhadas.github.io"
PORTRAIT_PATH = REPO_ROOT / "assets" / "img" / "prof_pic.jpg"
QR_OUT_PATH = REPO_ROOT / "assets" / "img" / "card-qr.png"
WALLET_CARD_OUT_PATH = REPO_ROOT / "assets" / "img" / "wallet-card.png"

# Site dark palette (_sass/_themes.scss)
BG_TOP = (11, 12, 24)       # #0b0c18
BG_BOTTOM = (18, 19, 42)    # #12132a
GLOW_INDIGO = (26, 29, 74)  # #1a1d4a
ACCENT = (154, 166, 255)    # #9aa6ff
TEXT_PRIMARY = (234, 236, 252)
TEXT_MUTED = (149, 153, 184)
DIVIDER = (52, 56, 98, 255)


# ---------------------------------------------------------------------------
# Pure-Python ISO/IEC 18004 QR Code encoder (Versions 1-6, EC Level M, Byte)
# ---------------------------------------------------------------------------

# (version, total_codewords, data_codewords, ec_per_block, num_blocks, alignment_centers)
_QR_SPECS_M = [
    (1, 26, 16, 10, 1, []),
    (2, 44, 28, 16, 1, [6, 18]),
    (3, 70, 44, 26, 1, [6, 22]),
    (4, 100, 64, 18, 2, [6, 26]),
    (5, 134, 86, 24, 2, [6, 30]),
    (6, 172, 108, 16, 4, [6, 34]),
]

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


def _rs_generator(degree: int) -> list[int]:
    poly = [1]
    for i in range(degree):
        root = _GF_EXP[i]
        nxt = [0] * (len(poly) + 1)
        for j, coef in enumerate(poly):
            nxt[j] ^= coef
            nxt[j + 1] ^= _gf_mul(coef, root)
        poly = nxt
    return poly


def _rs_remainder(data: list[int], ec_len: int) -> list[int]:
    gen = _rs_generator(ec_len)
    rem = list(data) + [0] * ec_len
    for i in range(len(data)):
        coef = rem[i]
        if coef != 0:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], coef)
    return rem[len(data) :]


def _format_bits(ec_level_bits: int, mask_id: int) -> int:
    # ec_level_bits: M = 0b00, L = 0b01, H = 0b10, Q = 0b11
    data = (ec_level_bits << 3) | mask_id
    rem = data << 10
    for i in range(14, 9, -1):
        if rem & (1 << i):
            rem ^= 0x537 << (i - 10)
    return ((data << 10) | rem) ^ 0x5412


def _mask_fn(mask_id: int, r: int, c: int) -> bool:
    if mask_id == 0:
        return (r + c) % 2 == 0
    if mask_id == 1:
        return r % 2 == 0
    if mask_id == 2:
        return c % 3 == 0
    if mask_id == 3:
        return (r + c) % 3 == 0
    if mask_id == 4:
        return ((r // 2) + (c // 3)) % 2 == 0
    if mask_id == 5:
        return ((r * c) % 2 + (r * c) % 3) == 0
    if mask_id == 6:
        return (((r * c) % 2 + (r * c) % 3) % 2) == 0
    return (((r + c) % 2 + (r * c) % 3) % 2) == 0


def _penalty(grid: list[list[int]]) -> int:
    n = len(grid)
    score = 0
    # Rule 1: adjacent modules in row/col
    for line in grid + [[grid[r][c] for r in range(n)] for c in range(n)]:
        run = 1
        for i in range(1, n):
            if line[i] == line[i - 1]:
                run += 1
                if run == 5:
                    score += 3
                elif run > 5:
                    score += 1
            else:
                run = 1
    # Rule 2: 2x2 blocks
    for r in range(n - 1):
        for c in range(n - 1):
            v = grid[r][c]
            if v == grid[r][c + 1] == grid[r + 1][c] == grid[r + 1][c + 1]:
                score += 3
    # Rule 3: finder-like patterns
    pat1 = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0]
    pat2 = [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1]
    for line in grid + [[grid[r][c] for r in range(n)] for c in range(n)]:
        for i in range(n - 10):
            seg = line[i : i + 11]
            if seg == pat1 or seg == pat2:
                score += 40
    # Rule 4: dark ratio balance
    dark = sum(sum(row) for row in grid)
    k = abs(dark * 100 // (n * n) - 50) // 5
    score += k * 10
    return score


def encode_qr_matrix(text: str) -> list[list[int]]:
    """Encode UTF-8 text into a QR matrix (0=white, 1=black) at EC Level M."""
    payload = text.encode("utf-8")
    spec = None
    for s in _QR_SPECS_M:
        # Byte mode: 4-bit mode + 8-bit length + payload bytes
        if len(payload) + 2 <= s[2]:
            spec = s
            break
    if spec is None:
        raise ValueError(f"Text too long ({len(payload)} bytes) for QR Versions 1-6 EC-M")

    version, _total_cw, data_cw, ec_len, num_blocks, align_centers = spec
    n = 17 + 4 * version

    # Build bit stream: Byte mode (0100), 8-bit length, data, terminator, pad
    bits: list[int] = []
    for val, width in ((0b0100, 4), (len(payload), 8)):
        for shift in range(width - 1, -1, -1):
            bits.append((val >> shift) & 1)
    for byte in payload:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    bits.extend([0] * min(4, data_cw * 8 - len(bits)))
    while len(bits) % 8 != 0:
        bits.append(0)
    codewords = [
        sum(bits[i + b] << (7 - b) for b in range(8))
        for i in range(0, len(bits), 8)
    ]
    pad_cycle = (0xEC, 0x11)
    idx = 0
    while len(codewords) < data_cw:
        codewords.append(pad_cycle[idx % 2])
        idx += 1

    # Split into equal blocks (Versions 1-6 EC-M all have equal block sizes)
    block_size = data_cw // num_blocks
    data_blocks = [codewords[i * block_size : (i + 1) * block_size] for i in range(num_blocks)]
    ec_blocks = [_rs_remainder(b, ec_len) for b in data_blocks]

    # Interleave data then EC codewords
    final_cw: list[int] = []
    for i in range(block_size):
        for b in data_blocks:
            final_cw.append(b[i])
    for i in range(ec_len):
        for b in ec_blocks:
            final_cw.append(b[i])

    # Place function patterns
    grid = [[-1] * n for _ in range(n)]
    is_func = [[False] * n for _ in range(n)]

    def set_func(r: int, c: int, val: int) -> None:
        grid[r][c] = val
        is_func[r][c] = True

    def place_finder(top: int, left: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = top + dr, left + dc
                if 0 <= r < n and 0 <= c < n:
                    if 0 <= dr <= 6 and 0 <= dc <= 6:
                        on_border = dr in (0, 6) or dc in (0, 6)
                        in_center = 2 <= dr <= 4 and 2 <= dc <= 4
                        set_func(r, c, 1 if (on_border or in_center) else 0)
                    else:
                        set_func(r, c, 0)

    place_finder(0, 0)
    place_finder(0, n - 7)
    place_finder(n - 7, 0)

    # Alignment patterns
    for r0 in align_centers:
        for c0 in align_centers:
            if is_func[r0][c0]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    val = 1 if max(abs(dr), abs(dc)) in (0, 2) else 0
                    set_func(r0 + dr, c0 + dc, val)

    # Timing patterns
    for i in range(8, n - 8):
        if not is_func[6][i]:
            set_func(6, i, 1 - (i % 2))
        if not is_func[i][6]:
            set_func(i, 6, 1 - (i % 2))

    # Reserve format info & dark module
    for i in range(9):
        if not is_func[8][i]:
            set_func(8, i, 0)
        if not is_func[i][8]:
            set_func(i, 8, 0)
    for i in range(n - 8, n):
        set_func(8, i, 0)
    for i in range(n - 7, n):
        set_func(i, 8, 0)
    set_func(4 * version + 9, 8, 1)

    # Zigzag data bit placement
    stream = [(cw >> shift) & 1 for cw in final_cw for shift in range(7, -1, -1)]
    bit_i = 0
    col = n - 1
    upward = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(n - 1, -1, -1) if upward else range(n)
        for row in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_func[row][c]:
                    grid[row][c] = stream[bit_i] if bit_i < len(stream) else 0
                    bit_i += 1
        col -= 2
        upward = not upward

    # Evaluate all 8 masks and pick lowest penalty
    best_grid = None
    best_score = 10**9
    for mask_id in range(8):
        cand = [row[:] for row in grid]
        for r in range(n):
            for c in range(n):
                if not is_func[r][c] and _mask_fn(mask_id, r, c):
                    cand[r][c] ^= 1
        fmt = _format_bits(0b00, mask_id)  # EC Level M = 0b00
        # Format bits placed MSB (bit 14) -> LSB (bit 0)
        coords1 = [
            (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
            (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
        ]
        coords2 = [
            (n - 1, 8), (n - 2, 8), (n - 3, 8), (n - 4, 8), (n - 5, 8), (n - 6, 8), (n - 7, 8),
            (8, n - 8), (8, n - 7), (8, n - 6), (8, n - 5), (8, n - 4), (8, n - 3), (8, n - 2), (8, n - 1),
        ]
        for bit_pos, (r, c) in enumerate(coords1):
            cand[r][c] = (fmt >> (14 - bit_pos)) & 1
        for bit_pos, (r, c) in enumerate(coords2):
            cand[r][c] = (fmt >> (14 - bit_pos)) & 1
        score = _penalty(cand)
        if score < best_score:
            best_score = score
            best_grid = cand

    assert best_grid is not None
    return best_grid


def generate_qr_png(data: str, out_path: Path, size: int = 512, quiet_modules: int = 4) -> None:
    """Render a crisp QR PNG with standard 4-module quiet zone."""
    from PIL import Image

    matrix = encode_qr_matrix(data)
    n = len(matrix)
    total = n + 2 * quiet_modules
    img = Image.new("1", (total, total), 1)
    px = img.load()
    for r in range(n):
        for c in range(n):
            if matrix[r][c]:
                px[c + quiet_modules, r + quiet_modules] = 0

    scale = max(1, size // total)
    out_img = img.resize((total * scale, total * scale), Image.Resampling.NEAREST)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_img.save(out_path, format="PNG", optimize=True)


def _load_font(size: int, bold: bool = False):
    from PIL import ImageFont

    candidates = (
        [
            ("/System/Library/Fonts/Avenir Next.ttc", 0 if bold else 7),
            ("/System/Library/Fonts/HelveticaNeue.ttc", 1 if bold else 0),
            ("/System/Library/Fonts/SFNS.ttf", 0),
        ]
        if bold
        else [
            ("/System/Library/Fonts/Avenir Next.ttc", 7),
            ("/System/Library/Fonts/HelveticaNeue.ttc", 0),
            ("/System/Library/Fonts/SFNS.ttf", 0),
        ]
    )
    for path, idx in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size, index=idx)
            except OSError:
                continue
    return ImageFont.load_default()


def build_wallet_card_png(qr_path: Path, out_path: Path) -> None:
    """Compose a vertical Google Wallet visiting card PNG matching the site's dark theme."""
    from PIL import Image, ImageDraw, ImageFilter, ImageOps

    width, height = 1080, 1620
    img = Image.new("RGBA", (width, height), BG_TOP + (255,))
    draw = ImageDraw.Draw(img)

    # Vertical gradient backdrop
    for y in range(height):
        t = y / (height - 1)
        r = int(BG_TOP[0] * (1 - t) + BG_BOTTOM[0] * t)
        g = int(BG_TOP[1] * (1 - t) + BG_BOTTOM[1] * t)
        b = int(BG_TOP[2] * (1 - t) + BG_BOTTOM[2] * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

    # Subtle indigo radial glow near top
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((-120, -260, width + 120, 740), fill=GLOW_INDIGO + (170,))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=110))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)

    # Subtle decorative field-line arcs
    arc_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    adraw = ImageDraw.Draw(arc_layer)
    for i, pad in enumerate((0, 70, 140, 210)):
        alpha = max(14, 42 - i * 8)
        adraw.arc(
            (-260 - pad, -220 - pad, width + 260 + pad, 620 + pad),
            start=10,
            end=170,
            fill=(154, 166, 255, alpha),
            width=2,
        )
    img = Image.alpha_composite(img, arc_layer)
    draw = ImageDraw.Draw(img)

    # Circular portrait
    avatar_size = 228
    portrait = Image.open(PORTRAIT_PATH).convert("RGBA")
    portrait = ImageOps.fit(portrait, (avatar_size, avatar_size), centering=(0.5, 0.2))
    mask = Image.new("L", (avatar_size, avatar_size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, avatar_size - 1, avatar_size - 1), fill=255)

    ax = (width - avatar_size) // 2
    ay = 110
    # Accent ring around portrait
    ring_pad = 6
    draw.ellipse(
        (ax - ring_pad, ay - ring_pad, ax + avatar_size + ring_pad, ay + avatar_size + ring_pad),
        outline=ACCENT + (180,),
        width=4,
    )
    img.paste(portrait, (ax, ay), mask)

    # Typography
    font_name = _load_font(68, bold=True)
    font_role = _load_font(38, bold=False)
    font_meta = _load_font(30, bold=False)
    font_small = _load_font(26, bold=False)

    def draw_centered(y: int, text: str, font, fill) -> int:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text(((width - tw) // 2, y), text, font=font, fill=fill)
        return y + th

    y = ay + avatar_size + 52
    y = draw_centered(y, "Itay Hadas, PhD", font_name, TEXT_PRIMARY)
    y += 22
    y = draw_centered(y, "Lead Scientist  ·  Magnetic Tides", font_role, ACCENT)
    y += 18
    y = draw_centered(y, "Computational Neuroscientist  ·  San Francisco Bay Area", font_meta, TEXT_MUTED)

    # Divider
    y += 48
    draw.line([(130, y), (width - 130, y)], fill=DIVIDER, width=2)

    # QR code framed on crisp white rounded card
    qr_img = Image.open(qr_path).convert("RGBA")
    qr_target = 490
    qr_img = qr_img.resize((qr_target, qr_target), Image.Resampling.NEAREST)

    frame_pad = 36
    frame_size = qr_target + frame_pad * 2
    fx = (width - frame_size) // 2
    fy = y + 58
    draw.rounded_rectangle(
        (fx, fy, fx + frame_size, fy + frame_size),
        radius=32,
        fill=(255, 255, 255, 255),
    )
    img.paste(qr_img, (fx + frame_pad, fy + frame_pad), qr_img)

    # Footer contact lines
    y = fy + frame_size + 46
    y = draw_centered(y, "Scan to save contact & view profile", font_meta, TEXT_PRIMARY)
    y += 22
    y = draw_centered(y, "itayhadas.github.io/card", font_small, ACCENT)
    y += 14
    draw_centered(y, "itay.hadas@gmail.com", font_small, TEXT_MUTED)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, format="PNG", optimize=True)


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def build_google_wallet_jwt(
    issuer_id: str,
    key_file: Path,
    class_suffix: str = "visiting_card_v1",
    object_suffix: str = "itay_hadas_card_v1",
    qr_url: str = CARD_URL,
) -> str:
    """Sign a Google Wallet Generic Pass JWT (RS256) using cryptography (no PyJWT needed)."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding

    creds = json.loads(key_file.read_text(encoding="utf-8"))
    private_key = serialization.load_pem_private_key(
        creds["private_key"].encode("utf-8"),
        password=None,
    )

    class_id = f"{issuer_id}.{class_suffix}"
    object_id = f"{issuer_id}.{object_suffix}"

    claims = {
        "iss": creds["client_email"],
        "aud": "google",
        "typ": "savetowallet",
        "iat": int(time.time()),
        "payload": {
            "genericClasses": [{"id": class_id}],
            "genericObjects": [
                {
                    "id": object_id,
                    "classId": class_id,
                    "state": "ACTIVE",
                    "hexBackgroundColor": "#12132a",
                    "logo": {
                        "sourceUri": {"uri": f"{SITE_URL}/assets/img/prof_pic.jpg"},
                    },
                    "cardTitle": {
                        "defaultValue": {"language": "en-US", "value": "Magnetic Tides"},
                    },
                    "subheader": {
                        "defaultValue": {"language": "en-US", "value": "Lead Scientist"},
                    },
                    "header": {
                        "defaultValue": {"language": "en-US", "value": "Itay Hadas, PhD"},
                    },
                    "textModulesData": [
                        {"id": "email", "header": "EMAIL", "body": "itay.hadas@gmail.com"},
                        {"id": "web", "header": "WEBSITE", "body": "itayhadas.github.io"},
                    ],
                    "linksModuleData": {
                        "uris": [
                            {"uri": CARD_URL, "description": "Visiting Card & vCard", "id": "card"},
                        ]
                    },
                    "barcode": {
                        "type": "QR_CODE",
                        "value": qr_url,
                        "alternateText": "itayhadas.github.io/card",
                    },
                }
            ],
        },
    }

    header = {"alg": "RS256", "typ": "JWT"}
    signing_input = (
        f"{_b64url(json.dumps(header, separators=(',', ':')).encode('utf-8'))}."
        f"{_b64url(json.dumps(claims, separators=(',', ':')).encode('utf-8'))}"
    )
    signature = private_key.sign(
        signing_input.encode("ascii"),
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    return f"{signing_input}.{_b64url(signature)}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_png = sub.add_parser("png", help="Generate QR PNG and Wallet Photo-pass PNG")
    p_png.add_argument("--url", default=CARD_URL, help=f"QR target URL (default: {CARD_URL})")

    p_jwt = sub.add_parser("jwt", help="Sign a native Google Wallet Generic Pass JWT link")
    p_jwt.add_argument("--issuer-id", required=True, help="Google Wallet Issuer ID")
    p_jwt.add_argument("--key-file", required=True, type=Path, help="GCP service account JSON key")
    p_jwt.add_argument("--url", default=CARD_URL, help=f"QR target URL (default: {CARD_URL})")
    p_jwt.add_argument("--class-suffix", default="visiting_card_v1")
    p_jwt.add_argument("--object-suffix", default="itay_hadas_card_v1")

    args = parser.parse_args()

    if args.cmd == "png":
        generate_qr_png(args.url, QR_OUT_PATH, size=512)
        build_wallet_card_png(QR_OUT_PATH, WALLET_CARD_OUT_PATH)
        print(f"Wrote {QR_OUT_PATH} ({QR_OUT_PATH.stat().st_size:,} bytes)")
        print(f"Wrote {WALLET_CARD_OUT_PATH} ({WALLET_CARD_OUT_PATH.stat().st_size:,} bytes)")
        return 0

    if args.cmd == "jwt":
        token = build_google_wallet_jwt(
            issuer_id=args.issuer_id,
            key_file=args.key_file,
            class_suffix=args.class_suffix,
            object_suffix=args.object_suffix,
            qr_url=args.url,
        )
        save_url = f"https://pay.google.com/gp/v/save/{token}"
        print(save_url)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
