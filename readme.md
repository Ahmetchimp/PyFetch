```markdown
# PyFetch

PyFetch is a minimalist, Python-based system fetch utility that displays your system information alongside a TrueColor (24-bit) ASCII art representation of any user-provided image.

## ⚙️ How It Works

The project operates by gathering data from two main pipelines and rendering them side-by-side in the terminal:

1. **Image Processing (ASCII Conversion):**
   * Utilizes the `Pillow` library to resize the target image, adjusting for terminal character proportions (preserving the aspect ratio based on the target width).
   * Reads the precise RGB values for every pixel.
   * Calculates the luminance of each pixel using the grayscale standard formula (`0.2126*R + 0.7152*G + 0.0722*B`). This brightness value dictates the corresponding ASCII character mapping (`@%#*+=-:. `).
   * Wraps the selected character in ANSI TrueColor escape sequences (`\033[38;2;R;G;Bm`) to accurately reflect the original pixel color in the terminal.

2. **System Information Gathering:**
   * Leverages Python's native `platform` and `os` modules to fetch the kernel version, operating system, CPU architecture, username, and hostname.
   * Utilizes the `psutil` library to calculate real-time RAM allocation (used/total memory).

3. **Rendering:**
   * Combines the colored ASCII line array and the system information array. It iterates through the maximum length of both arrays, printing them concurrently with dynamic padding to ensure perfectly aligned side-by-side terminal output.

## 🚀 Installation

Clone the repository and navigate into the directory:
```bash
git clone [https://github.com/Ahmetchimp/pyfetch.git](https://github.com/Ahmetchimp/pyfetch.git)
cd pyfetch

```

Install the required dependencies:

```bash
pip install -r requirements.txt

```

## 💻 Usage

To execute the tool, providing an image path is mandatory:

```bash
python pyfetch.py -i your_image.jpg

```

**Optional Arguments:**
You can adjust the width of the ASCII art (in terminal characters) using the `-w` or `--width` flag. The default width is 35.

```bash
python pyfetch.py -i profile.png -w 45

```

## 📋 Requirements

* Python 3.x
* Pillow
* psutil
* A terminal emulator with TrueColor (24-bit) support

```

```