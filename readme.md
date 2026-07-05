```markdown
# PyFetch

**PyFetch** is an advanced, cross-platform system information and security diagnostics utility. Moving beyond standard system fetchers, it combines deep hardware probing with network analysis and local security diagnostics, all presented alongside dynamically generated TrueColor (24-bit) ASCII art. 

Built with performance and accuracy in mind, PyFetch bypasses superficial OS APIs to read directly from lower-level system files and interfaces, ensuring precise hardware identification across environments, with specific optimizations for Arch-based distributions.

## ✨ Core Features

* **Aesthetic TrueColor ASCII Generation:** Seamlessly converts any input image into terminal-ready ASCII art using precise luminance mapping and ANSI 24-bit escape sequences.
* **Deep Hardware Probing:** Directly parses `/proc/cpuinfo`, `lspci`, and `wmic` to extract exact CPU architectures and GPU models, ignoring generic OS fallbacks.
* **Security Diagnostics:** Integrates a multi-threaded local port scanner to rapidly identify open, listening local ports (SSH, HTTP, databases) with zero operational latency.
* **Network Mapping:** Enumerates active network interfaces, dynamically displaying assigned local IP and hardware MAC addresses.
* **Multi-Manager Package Counting:** Optimized specifically for Arch ecosystems (`pacman`), while intelligently adapting to `dpkg` and `flatpak` across other Linux environments.

## 🚀 Quick Start & Usage

Below is the complete workflow to install dependencies, clone the repository, and run PyFetch with all security and network diagnostics enabled.

```bash
# 1. Clone the repository and navigate into the directory
git clone [https://github.com/Ahmetchimp/pyfetch.git](https://github.com/Ahmetchimp/pyfetch.git)
cd pyfetch

# 2. Install the required Python dependencies
pip install -r requirements.txt

# 3. Basic Execution (Standard System Fetch)
python pyfetch.py -i profile.png

# 4. Advanced Execution (Network mapping & Port scanning enabled)
python pyfetch.py -i profile.png -n -p -w 40

```

## 🛠️ Command-Line Arguments

PyFetch is designed to be highly modular. You can adjust its output using the following flags:

| Flag | Long Name | Description |
| --- | --- | --- |
| `-i` | `--image` | **[Required]** The file path to the target image to be rendered as ASCII art. |
| `-w` | `--width` | **[Optional]** Defines the character width of the ASCII output. Default is `35`. |
| `-n` | `--network` | **[Optional]** Triggers the network diagnostic module, revealing active interfaces, IPs, and MAC addresses. |
| `-p` | `--ports` | **[Optional]** Executes the multi-threaded local port scanner to list common open ports. |

## ⚙️ Architecture & Technical Logic

1. **ASCII Rendering Engine:** Utilizing the `Pillow` library, the target image is dynamically resized while mathematically compensating for the height-to-width ratio of standard terminal characters (~0.45). The RGB values are extracted and run through the standard grayscale luminance formula (`0.2126*R + 0.7152*G + 0.0722*B`) to map each pixel to a specific ASCII character density, which is then wrapped in its exact ANSI TrueColor string.
2. **System & Diagnostic Pipelines:** `psutil` handles real-time memory and disk allocations. Hardware telemetry is executed via secure `subprocess` calls routed to `dev/null` to prevent terminal clutter. The port scanner leverages the `concurrent.futures.ThreadPoolExecutor` to probe critical ports simultaneously, ensuring the fetch executes in milliseconds rather than hanging on socket timeouts.

## 📋 Requirements

* Python 3.x
* `Pillow` (Image processing)
* `psutil` (System telemetry)
* A modern terminal emulator with TrueColor (24-bit) support.

```

```