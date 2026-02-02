# PDF Merger Tool

A lightweight, user-friendly desktop application built with **Python** and **Tkinter**.  
This tool allows you to easily merge multiple PDF files into a single document, reorder them, and optionally add page numbering.

---

## Features

- **Merge Multiple Files**  
  Select and merge any number of PDF documents.

- **Reorder Files**  
  Move files up and down in the list to determine their order in the final document.

- **Page Numbering**  
  Add page numbers (e.g., `1/10`) to your merged document.
  - Customizable position:
    - Top / Bottom
    - Left / Center / Right
  - Adjustable font size and margins.

- **Simple GUI**  
  Clean and intuitive interface built with **tkinter**.

## Required Libraries

This project relies on the following external libraries:

- **PyPDF2** – for reading and writing PDF files  
- **reportlab** – for generating the page number overlays  

Install them using pip:

```bash
pip install PyPDF2 reportlab
```
---

## Installation & Usage

### 1. Download the script
Save the code as:

```text
pdf_merger.py
```

### 2. Run the application
Open a terminal or command prompt, navigate to the folder containing the script, and run:

```bash
python pdf_merger.py
```

---

## How to Use

1. Click **"Add PDFs"** to select the files you want to merge.
2. Use **"Move Up"** or **"Move Down"** to arrange the order.
3. *(Optional)* Check **"Add page numbers"** and customize numbering options.
4. Enter a name for your output file or use **"Browse..."**.
5. Click **"MERGE PDFS"** to finish.

---

## License

This project is **open-source** and free to use.