# SnapPalette 🎨

SnapPalette is a tiny Python CLI tool that extracts **dominant colors** from an image and generates a clean **palette strip** with labeled hex codes.

Because manually sampling colors with an eyedropper 50 times is a crime against your time.

---

## Features

- 🖼 **Image → Palette**  
  Takes any input image (photo, screenshot, frame from a movie, etc.) and finds the dominant colors.

- 🎨 **Palette Image Output**  
  Generates a `*_palette.png` image: horizontal blocks of color with hex codes overlaid.

- 🧮 **K-Means Under the Hood**  
  Uses `scikit-learn`’s `KMeans` on image pixels to find clusters of colors.

- ⚙️ **Configurable Color Count**  
  Choose how many colors you want in the palette (default: 5).

- 🐍 **Simple CLI**  
  One command, no UI, no drama.

---

## Demo

Basic usage:

```bash
python snap_palette.py my_photo.jpg --colors 8
