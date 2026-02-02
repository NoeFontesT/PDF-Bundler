import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import io
import PyPDF2
from reportlab.pdfgen import canvas

class PDFMergerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self._configure_window()
        self.pdf_files = []
        
        # UI Variables
        self.add_numbers_var = tk.BooleanVar(value=False)
        self.margin_var = tk.IntVar(value=15)
        
        self._setup_styles()
        self._setup_ui()
        self._update_status("Ready")

    def _configure_window(self):
        """Sets up the main window properties."""
        self.root.title("PDF Merger Tool")
        self.root.geometry("600x650")
        self.root.resizable(True, True)
        
        # Configure grid weights for responsiveness
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

    def _setup_styles(self):
        """Configures ttk styles."""
        style = ttk.Style()
        style.theme_use('clam')
        # You can add custom configure calls here if needed

    def _setup_ui(self):
        """Builds the user interface."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(1, weight=1) # Listbox row gets weight

        # 1. Title
        title_label = ttk.Label(
            main_frame, 
            text="Merge PDF Files", 
            font=('Arial', 16, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=10)

        # 2. File List Area
        self._create_listbox_area(main_frame)

        # 3. Control Buttons
        self._create_control_buttons(main_frame)

        # 4. Page Numbering Options
        self._create_numbering_options(main_frame)

        # 5. Output File Options
        self._create_output_options(main_frame)

        # 6. Action Area (Merge Button & Progress)
        self.merge_btn = ttk.Button(
            main_frame, 
            text="MERGE PDFS", 
            command=self.merge_pdfs
        )
        self.merge_btn.grid(row=5, column=0, columnspan=3, pady=20)

        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=6, column=0, columnspan=3, sticky="ew")

        # 7. Status Bar
        self.status_label = ttk.Label(main_frame, text="Ready", foreground="green")
        self.status_label.grid(row=7, column=0, columnspan=3, pady=5)

    def _create_listbox_area(self, parent):
        list_frame = ttk.LabelFrame(parent, text="Selected Files", padding="5")
        list_frame.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=5)
        
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.listbox = tk.Listbox(
            list_frame, 
            height=10, 
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE
        )
        self.listbox.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=self.listbox.yview)

    def _create_control_buttons(self, parent):
        btn_frame = ttk.Frame(parent)
        btn_frame.grid(row=2, column=0, columnspan=3, pady=5)

        buttons = [
            ("Add PDFs", self.add_pdfs),
            ("Remove Selected", self.remove_pdf),
            ("Move Up", self.move_up),
            ("Move Down", self.move_down),
            ("Clear All", self.clear_all)
        ]

        for text, cmd in buttons:
            ttk.Button(btn_frame, text=text, command=cmd).pack(side=tk.LEFT, padx=5)

    def _create_numbering_options(self, parent):
        opt_frame = ttk.LabelFrame(parent, text="Page Numbering", padding="10")
        opt_frame.grid(row=3, column=0, columnspan=3, sticky="ew", pady=10)

        # Checkbox
        ttk.Checkbutton(
            opt_frame, 
            text="Add page numbers (format: x/y)", 
            variable=self.add_numbers_var,
            command=self.toggle_numbering_options
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 5))

        # Position Dropdown
        ttk.Label(opt_frame, text="Position:").grid(row=1, column=0, sticky="w", padx=5)
        self.position_combo = ttk.Combobox(
            opt_frame, 
            width=15, 
            state='disabled',
            values=('Bottom Center', 'Bottom Right', 'Bottom Left', 
                    'Top Center', 'Top Right', 'Top Left')
        )
        self.position_combo.current(4) # Default to Top Right
        self.position_combo.grid(row=1, column=1, padx=5, sticky="w")

        # Font Size
        ttk.Label(opt_frame, text="Size:").grid(row=1, column=2, sticky="w", padx=5)
        self.font_size_spin = ttk.Spinbox(opt_frame, from_=8, to=20, width=5, state='disabled')
        self.font_size_spin.set(16)
        self.font_size_spin.grid(row=1, column=3, padx=5, sticky="w")

        # Margin
        ttk.Label(opt_frame, text="Margin:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.margin_spin = ttk.Spinbox(
            opt_frame, 
            from_=10, 
            to=100, 
            width=5, 
            state='disabled', 
            textvariable=self.margin_var
        )
        self.margin_spin.grid(row=2, column=1, padx=5, sticky="w", pady=5)
        ttk.Label(opt_frame, text="px").grid(row=2, column=2, sticky="w")

    def _create_output_options(self, parent):
        out_frame = ttk.LabelFrame(parent, text="Output Settings", padding="10")
        out_frame.grid(row=4, column=0, columnspan=3, sticky="ew", pady=5)

        ttk.Label(out_frame, text="Filename:").grid(row=0, column=0, sticky="w", padx=5)
        
        self.output_entry = ttk.Entry(out_frame, width=40)
        self.output_entry.insert(0, "merged_document.pdf")
        self.output_entry.grid(row=0, column=1, padx=5, sticky="ew")
        
        # Allow entry to expand
        out_frame.columnconfigure(1, weight=1)

        ttk.Button(
            out_frame, 
            text="Browse...", 
            command=self.browse_output
        ).grid(row=0, column=2, padx=5)

    # --- Logic Methods ---

    def toggle_numbering_options(self):
        state = 'readonly' if self.add_numbers_var.get() else 'disabled'
        spin_state = 'normal' if self.add_numbers_var.get() else 'disabled'
        
        self.position_combo.config(state=state)
        self.font_size_spin.config(state=spin_state)
        self.margin_spin.config(state=spin_state)

    def _update_status(self, message, color="blue"):
        self.status_label.config(text=message, foreground=color)
        self.root.update_idletasks()

    def add_pdfs(self):
        files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        count = 0
        for file in files:
            if file not in self.pdf_files:
                self.pdf_files.append(file)
                self.listbox.insert(tk.END, Path(file).name)
                count += 1
        
        self._update_status(f"Added {count} file(s). Total: {len(self.pdf_files)}")

    def remove_pdf(self):
        selection = self.listbox.curselection()
        if selection:
            index = selection[0]
            self.listbox.delete(index)
            removed = self.pdf_files.pop(index)
            self._update_status(f"Removed: {Path(removed).name}")

    def move_up(self):
        selection = self.listbox.curselection()
        if selection and selection[0] > 0:
            idx = selection[0]
            # Swap in list
            self.pdf_files[idx], self.pdf_files[idx-1] = self.pdf_files[idx-1], self.pdf_files[idx]
            # Swap in UI
            text = self.listbox.get(idx)
            self.listbox.delete(idx)
            self.listbox.insert(idx-1, text)
            self.listbox.selection_set(idx-1)

    def move_down(self):
        selection = self.listbox.curselection()
        if selection and selection[0] < len(self.pdf_files) - 1:
            idx = selection[0]
            # Swap in list
            self.pdf_files[idx], self.pdf_files[idx+1] = self.pdf_files[idx+1], self.pdf_files[idx]
            # Swap in UI
            text = self.listbox.get(idx)
            self.listbox.delete(idx)
            self.listbox.insert(idx+1, text)
            self.listbox.selection_set(idx+1)

    def clear_all(self):
        self.pdf_files.clear()
        self.listbox.delete(0, tk.END)
        self._update_status("List cleared")

    def browse_output(self):
        filename = filedialog.asksaveasfilename(
            title="Save Output As",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        if filename:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, filename)

    def create_page_number_overlay(self, page_num, total_pages, width, height):
        """Generates a single-page PDF in memory containing just the page number."""
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=(width, height))
        
        font_size = int(self.font_size_spin.get())
        margin = self.margin_var.get()
        text = f"{page_num}/{total_pages}"
        position = self.position_combo.get().lower()
        
        # Calculate Y position
        if 'bottom' in position:
            y = margin
        else:  # Top
            y = height - margin
        
        # Calculate X position and Draw
        can.setFont("Helvetica", font_size)
        
        if 'center' in position:
            can.drawCentredString(width / 2, y, text)
        elif 'right' in position:
            can.drawRightString(width - margin, y, text)
        else:  # Left
            can.drawString(margin, y, text)
            
        can.save()
        packet.seek(0)
        return PyPDF2.PdfReader(packet)

    def merge_pdfs(self):
        if len(self.pdf_files) < 2:
            messagebox.showwarning("Warning", "Please select at least 2 PDF files.")
            return

        output_path = self.output_entry.get()
        if not output_path:
            messagebox.showwarning("Warning", "Please specify an output filename.")
            return
            
        if not output_path.lower().endswith('.pdf'):
            output_path += '.pdf'

        try:
            self.progress.start()
            self.merge_btn.config(state='disabled')
            self._update_status("Merging PDFs...")
            
            # Force UI update so the user sees the "Merging" status
            self.root.update()

            merger = PyPDF2.PdfMerger()

            for pdf in self.pdf_files:
                merger.append(pdf)

            # If NO numbering is needed, save directly
            if not self.add_numbers_var.get():
                merger.write(output_path)
                merger.close()
            
            # If numbering IS needed
            else:
                self._update_status("Applying page numbers...")
                
                # Write merged file to memory buffer
                temp_buffer = io.BytesIO()
                merger.write(temp_buffer)
                merger.close()
                temp_buffer.seek(0)
                
                reader = PyPDF2.PdfReader(temp_buffer)
                writer = PyPDF2.PdfWriter()
                total_pages = len(reader.pages)
                
                for i, page in enumerate(reader.pages):
                    # Get page dimensions
                    w = float(page.mediabox.width)
                    h = float(page.mediabox.height)
                    
                    # Create overlay
                    overlay_pdf = self.create_page_number_overlay(i + 1, total_pages, w, h)
                    page.merge_page(overlay_pdf.pages[0])
                    writer.add_page(page)
                
                with open(output_path, 'wb') as f_out:
                    writer.write(f_out)

            self.progress.stop()
            self.merge_btn.config(state='normal')
            self._update_status("Success!", "green")
            messagebox.showinfo("Success", f"File saved successfully:\n{output_path}")

        except Exception as e:
            self.progress.stop()
            self.merge_btn.config(state='normal')
            self._update_status("Error Occurred", "red")
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()