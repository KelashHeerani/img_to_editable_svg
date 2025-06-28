# img_to_editable_svg

🖼️ PNG to SVG Converter (Python + Tesseract)
This script converts all .png images in the input/ folder into two types of .svg files using Tesseract OCR and Python:

A standard SVG with the original image (svg/)

An editable SVG with erased background and real text elements (editable_svg/)

It is ideal for converting screenshots, posters, or scanned images into editable vector files compatible with tools like PenPot and Inkscape.




🛠 Requirements
Python 3.6+

Tesseract OCR (must be installed and added to system PATH)





📦 Installation Instructions (Windows)

1. Install Python
Download and install Python from:
🔗 https://www.python.org/downloads/

☑️ Make sure to check "Add Python to PATH" during installation


2. Install Tesseract OCR
Download and install Tesseract from:
🔗 https://github.com/tesseract-ocr/tesseract/wiki


After installation:

Go to the install path, e.g., C:\Program Files\Tesseract-OCR

Copy this path.

Add it to your System Environment Variables → Path


🧪 To verify it's working, open Command Prompt and run:
tesseract --version
You should see the installed version output.


📂 Folder Setup
Place your .png files into the input/ folder.

Use names like: image1.png, poster2.png, etc.


project-folder/
├── input/
│   ├── image1.png
│   ├── image2.png
├── svg/
├── editable_svg/
├── script.py


▶️ Run the Script
Open Command Prompt, navigate to your project folder, and run:

python convert.py



In a few seconds, you'll get:

svg/image1.svg – original image as SVG

editable_svg/image1.svg – background + editable text



✨ Features
Replaces image text with real <text> elements

Text background is erased with nearby pixel color

Font size and color are automatically estimated

Works great with PenPot, Figma, or Inkscape


✅ Output Example
Editable SVG

✅ Real editable text (not paths)

✅ Clean image background

✅ Matches original layout & font size

📬 Need Help?
If Tesseract isn’t recognized, try restarting your computer or double-check the environment variable settings.
