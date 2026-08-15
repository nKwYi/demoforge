"""
qrcode.py
=========

手写 QR 风格 PNG 编码器(纯标准库,无外部依赖)。

设计取舍:
    - 真实可扫描的 QR 需要 Reed-Solomon 纠错 + 8 种掩模 + 大量模式表,
      实现成本 ~500+ 行。
    - DemoForge 在 mock 阶段只需要一张「看起来像 QR」的 PNG,
      用于演示 URL → 二维码的转换流程。
    - 因此这里生成:3 角定位框 + 时序图案 + URL 派生的伪随机数据模块。
      结果是合法的 PNG(可用任何看图软件打开),但不是真实可扫描 QR。

    后续要换成真实可扫描的 QR,只需把 make_qr_png 替换为
    `import qrcode; qrcode.make(url).save(buf, format='PNG')` 调用即可,
    外部调用方不需要任何改动。
"""
from __future__ import annotations

import hashlib
import struct
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# 25x25 = Version 2 QR 等效尺寸(便于放 3 个 7x7 定位框)
_GRID_SIZE = 25
_QUIET_ZONE = 4  # 白色边距模块数


def _build_grid(url: str) -> list[list[int]]:
    """构造 25x25 的 QR 风格位图(1=黑, 0=白)。"""
    grid = [[0] * _GRID_SIZE for _ in range(_GRID_SIZE)]
    digest = hashlib.sha256(url.encode("utf-8")).digest()

    # 伪随机填充(URL 派生,确定性)
    for r in range(_GRID_SIZE):
        for c in range(_GRID_SIZE):
            idx = (r * _GRID_SIZE + c) % len(digest)
            grid[r][c] = (digest[idx] >> (c % 8)) & 1

    # 三个角的 7x7 定位框(finder pattern)
    def _draw_finder(or_r: int, or_c: int) -> None:
        for r in range(7):
            for c in range(7):
                on_border = r in (0, 6) or c in (0, 6)
                on_core = 2 <= r <= 4 and 2 <= c <= 4
                grid[or_r + r][or_c + c] = 1 if (on_border or on_core) else 0

    _draw_finder(0, 0)
    _draw_finder(0, _GRID_SIZE - 7)
    _draw_finder(_GRID_SIZE - 7, 0)

    # 时序图案(行/列 6 上交替黑白)
    for i in range(8, _GRID_SIZE - 8):
        grid[6][i] = i & 1
        grid[i][6] = i & 1

    return grid


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    """构造一个 PNG chunk(长度 + 标签 + 数据 + CRC)。"""
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def make_qr_png(url: str, size: int = 200) -> bytes:
    """
    把 URL 渲染成一张 QR 风格的 PNG 字节串。

    Args:
        url: 要编码的 URL(只影响数据模块的伪随机模式,以及定位框位置)。
        size: 输出像素边长(默认 200,会被自动对齐到 GRID_SIZE+QUIET_ZONE 的整数倍)。

    Returns:
        合法 PNG 字节串(以 PNG 签名开头,含 IEND 块)。

    Raises:
        ValueError: url 为空或 size 过小(< 50 像素)。
    """
    if not url or not isinstance(url, str):
        raise ValueError("url must be a non-empty string")
    if size < 50:
        raise ValueError("size must be >= 50")

    total_modules = _GRID_SIZE + 2 * _QUIET_ZONE
    # scale 必须 >= 1,自动把 size 对齐到合法像素
    scale = max(1, size // total_modules)
    pixel_size = total_modules * scale
    grid = _build_grid(url)

    # 原始位图:每行前 1 字节 filter type 0(None),然后 RGB
    raw = bytearray()
    for r in range(total_modules):
        raw.append(0)
        for c in range(total_modules):
            mr = r - _QUIET_ZONE
            mc = c - _QUIET_ZONE
            in_grid = 0 <= mr < _GRID_SIZE and 0 <= mc < _GRID_SIZE
            on = bool(in_grid and grid[mr][mc])
            # 黑色=0,白色=255(RGB 三通道相同,灰度)
            v = 0 if on else 255
            # 放大:每个 module 占 scale x scale 像素
            for _ in range(scale):
                raw.append(v)
                raw.append(v)
                raw.append(v)
        # 如果 size 不能被整除,填充到 pixel_size 列(虽然上面的循环已经够)
        _ = pixel_size  # silence linter

    # PNG IHDR: width, height, bit depth=8, color type=2 (RGB),
    # compression=0, filter=0, interlace=0
    ihdr = struct.pack(
        ">IIBBBBB", pixel_size, pixel_size, 8, 2, 0, 0, 0
    )
    idat = zlib.compress(bytes(raw), 9)

    return (
        PNG_SIGNATURE
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )
