#!/usr/bin/env python3
"""
PyFetch - Advanced System Information & Network Diagnostics Tool
A robust, cross-platform CLI utility for hardware probing, system fetching,
and localized network analysis.
"""

import os
import platform
import argparse
import psutil
import subprocess
import time
import socket
import concurrent.futures
from PIL import Image

# --- UTILITY FUNCTIONS ---

def execute_cmd(cmd: str) -> str:
    """Execute a shell command and return the decoded output securely."""
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    except Exception:
        return ""

# --- HARDWARE & SYSTEM PROBING ---

def get_cpu_info() -> str:
    """Extract precise CPU model name."""
    sys_os = platform.system().lower()
    if sys_os == "linux":
        try:
            with open("/proc/cpuinfo", "r") as f:
                for line in f:
                    if "model name" in line:
                        return line.split(":")[1].strip()
        except FileNotFoundError:
            pass
    elif sys_os == "windows":
        out = execute_cmd("wmic cpu get Name")
        lines = [line.strip() for line in out.split('\n') if line.strip() and line.lower() != 'name']
        if lines:
            return lines[0]
    return platform.processor() or "Unknown CPU Architecture"

def get_gpu_info() -> str:
    """Extract precise GPU model name."""
    sys_os = platform.system().lower()
    if sys_os == "linux":
        gpu = execute_cmd("lspci | grep -i 'vga\\|3d\\|display'")
        if gpu:
            parts = gpu.split(":")
            return parts[-1].strip().split("(rev")[0].strip()
    elif sys_os == "windows":
        out = execute_cmd("wmic path win32_VideoController get name")
        lines = [line.strip() for line in out.split('\n') if line.strip() and line.lower() != 'name']
        if lines:
            return " / ".join(lines)
    return "Unknown / Integrated Graphics"

def get_packages() -> str:
    """Count installed packages across multiple package managers."""
    sys_os = platform.system().lower()
    if sys_os != "linux":
        return "N/A"
        
    counts = []
    # Arch / CachyOS (Pacman)
    pacman = execute_cmd("pacman -Qq | wc -l")
    if pacman and pacman != "0": counts.append(f"{pacman} (pacman)")
    
    # Debian / Ubuntu (Dpkg)
    dpkg = execute_cmd("dpkg-query -f '.\\n' -W 2>/dev/null | wc -l")
    if dpkg and dpkg != "0": counts.append(f"{dpkg} (dpkg)")
    
    # Universal (Flatpak)
    flatpak = execute_cmd("flatpak list 2>/dev/null | wc -l")
    if flatpak and flatpak != "0": counts.append(f"{flatpak} (flatpak)")

    return ", ".join(counts) if counts else "Unknown"

# --- NETWORK DIAGNOSTICS ---

def scan_single_port(port: int) -> int | None:
    """Attempt connection to a single local port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.1)
        if s.connect_ex(('127.0.0.1', port)) == 0:
            return port
    return None

def get_open_ports() -> str:
    """Scan critical local ports using multi-threading for speed."""
    common_ports = [21, 22, 23, 25, 53, 80, 111, 135, 139, 443, 445, 3306, 5432, 8080, 8443]
    open_ports = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(common_ports)) as executor:
        results = executor.map(scan_single_port, common_ports)
        for res in results:
            if res:
                open_ports.append(str(res))
                
    return ", ".join(open_ports) if open_ports else "None detected"

def get_network_interfaces() -> list[str]:
    """Retrieve active network interfaces, their IPs, and MAC addresses."""
    interfaces = []
    c_label = "\033[1;33m"
    c_reset = "\033[0m"
    
    for interface, snics in psutil.net_if_addrs().items():
        if interface == "lo": continue # Skip loopback
        ip_addr = "N/A"
        mac_addr = "N/A"
        for snic in snics:
            if snic.family == socket.AF_INET:
                ip_addr = snic.address
            elif snic.family == psutil.AF_LINK:
                mac_addr = snic.address
        if ip_addr != "N/A": # Only show connected interfaces
            interfaces.append(f"{c_label}Net ({interface}){c_reset}: {ip_addr} [MAC: {mac_addr}]")
            
    return interfaces if interfaces else [f"{c_label}Network{c_reset}: Disconnected"]

# --- CORE RENDERING ---

def get_sys_info(args: argparse.Namespace) -> list[str]:
    """Compile system information payload based on CLI arguments."""
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/') if platform.system().lower() == "linux" else psutil.disk_usage('C:\\')
    
    user = os.getenv('USER', os.getenv('USERNAME', 'root'))
    host = platform.node()
    raw_title = f"{user}@{host}"
    
    c_main = "\033[1;36m"   # Cyan
    c_label = "\033[1;33m"  # Yellow
    c_reset = "\033[0m"     # Reset

    info = [
        f"{c_main}{raw_title}{c_reset}",
        "-" * len(raw_title),
        f"{c_label}OS{c_reset}: {platform.system()} {platform.release()}",
        f"{c_label}Kernel{c_reset}: {platform.version().split()[0]}",
        f"{c_label}Uptime{c_reset}: {int((time.time() - psutil.boot_time()) // 3600)}h {int(((time.time() - psutil.boot_time()) % 3600) // 60)}m",
        f"{c_label}Packages{c_reset}: {get_packages()}",
        f"{c_label}Shell{c_reset}: {os.path.basename(os.getenv('SHELL', 'cmd'))}",
        f"{c_label}CPU{c_reset}: {get_cpu_info()}",
        f"{c_label}GPU{c_reset}: {get_gpu_info()}",
        f"{c_label}Memory{c_reset}: {mem.used // 1048576} MB / {mem.total // 1048576} MB",
        f"{c_label}Disk{c_reset}: {disk.used // (1024**3)} GB / {disk.total // (1024**3)} GB"
    ]

    # Append dynamic features if requested
    if args.network:
        info.extend(["", f"{c_main}Network Interfaces{c_reset}"])
        info.extend(get_network_interfaces())
        
    if args.ports:
        info.extend(["", f"{c_main}Security Diagnostics{c_reset}"])
        info.append(f"{c_label}Open Ports (Local){c_reset}: {get_open_ports()}")

    return info

def get_ascii_art(img_path: str, width: int) -> list[str]:
    """Render image into TrueColor ASCII."""
    try:
        img = Image.open(img_path).convert("RGB")
    except Exception as e:
        return [f"\033[1;31m[!] Image Load Failed: {e}\033[0m".ljust(width)]

    w, h = img.size
    img = img.resize((width, int((h / w) * width * 0.45)))
    
    chars = "@%#*+=-:. "
    lines = []
    
    for y in range(img.height):
        line = ""
        for x in range(img.width):
            r, g, b = img.getpixel((x, y))
            lum = int(0.2126 * r + 0.7152 * g + 0.0722 * b)
            char = chars[int((lum / 255) * (len(chars) - 1))]
            line += f"\033[38;2;{r};{g};{b}m{char}"
        lines.append(line + "\033[0m")
    
    return lines

def main() -> None:
    parser = argparse.ArgumentParser(
        description="PyFetch - Advanced System Info & Diagnostics Tool",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("-i", "--image", required=True, help="Target image path for ASCII rendering")
    parser.add_argument("-w", "--width", type=int, default=35, help="ASCII output width (Default: 35)")
    parser.add_argument("-n", "--network", action="store_true", help="Display active network interfaces and MAC addresses")
    parser.add_argument("-p", "--ports", action="store_true", help="Scan and list open local ports (Security Diagnostic)")
    
    args = parser.parse_args()

    ascii_art = get_ascii_art(args.image, args.width)
    sys_info = get_sys_info(args)
    
    print()
    for i in range(max(len(ascii_art), len(sys_info))):
        left = ascii_art[i] if i < len(ascii_art) else " " * args.width
        right = sys_info[i] if i < len(sys_info) else ""
        print(f"  {left}   {right}")
    print()

if __name__ == "__main__":
    main()