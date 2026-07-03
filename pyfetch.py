#!/usr/bin/env python3
import os
import platform
import argparse
import psutil
from PIL import Image

def get_sys_info() -> list[str]:
    """Fetch and format system information."""
    mem = psutil.virtual_memory()
    user = os.getenv('USER', os.getenv('USERNAME', 'user'))
    host = platform.node()
    
    raw_title = f"{user}@{host}"
    
    return [
        f"\033[1;36m{raw_title}\033[0m",
        "-" * len(raw_title),
        f"\033[1;33mOS\033[0m: {platform.system()} {platform.release()}",
        f"\033[1;33mKernel\033[0m: {platform.version().split()[0]}",
        f"\033[1;33mRAM\033[0m: {mem.used // 1048576} MB / {mem.total // 1048576} MB",
        f"\033[1;33mCPU\033[0m: {platform.processor()}"
    ]

def get_ascii_art(img_path: str, width: int) -> list[str]:
    """Convert an image to TrueColor ASCII art."""
    try:
        img = Image.open(img_path).convert("RGB")
    except FileNotFoundError:
        return [f"\033[1;31m[ERROR] File '{img_path}' not found.\033[0m".ljust(width)]
    except Exception as e:
        return [f"\033[1;31m[ERROR] Failed to read image: {e}\033[0m".ljust(width)]

    w, h = img.size
    # Compensate for terminal character height-to-width ratio (~0.45)
    img = img.resize((width, int((h / w) * width * 0.45)))
    
    chars = "@%#*+=-:. "
    lines = []
    
    for y in range(img.height):
        line = ""
        for x in range(img.width):
            r, g, b = img.getpixel((x, y))
            # Calculate luminance for character mapping
            luminance = int(0.2126 * r + 0.7152 * g + 0.0722 * b)
            char_idx = int((luminance / 255) * (len(chars) - 1))
            char = chars[char_idx]
            line += f"\033[38;2;{r};{g};{b}m{char}"
        lines.append(line + "\033[0m")
    
    return lines

def main() -> None:
    parser = argparse.ArgumentParser(description="Minimalist Python-based system fetch utility.")
    parser.add_argument("-i", "--image", required=True, help="Path to the target image file")
    parser.add_argument("-w", "--width", type=int, default=35, help="Width of the ASCII art (Default: 35)")
    args = parser.parse_args()

    ascii_art = get_ascii_art(args.image, args.width)
    sys_info = get_sys_info()
    
    print()
    for i in range(max(len(ascii_art), len(sys_info))):
        left = ascii_art[i] if i < len(ascii_art) else " " * args.width
        right = sys_info[i] if i < len(sys_info) else ""
        print(f"  {left}   {right}")
    print()

if __name__ == "__main__":
    main()