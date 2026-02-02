import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import PyPDF2
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io

class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger")
        self.root.geometry("600x600")
        self.root.resizable(True, True)
        
        # Configure grid for responsiveness
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        self.pdf_files = []
        
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure main frame grid
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Merge PDF Files", 
                                font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # PDF list
        list_frame = ttk.LabelFrame(main_frame, text="Selected files", 
                                    padding="5")
        list_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), 
                       pady=10)
        
        # Configure list_frame grid
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Listbox
        self.listbox = tk.Listbox(list_frame, height=10,
                                  yscrollcommand=scrollbar.set)
        self.listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.config(command=self.listbox.yview)
        
        # Control buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, columnspan=3, pady=10)
        
        ttk.Button(btn_frame, text="Add PDFs", 
                  command=self.add_pdfs).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Remove selected", 
                  command=self.remove_pdf).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Move up", 
                  command=self.move_up).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Move down", 
                  command=self.move_down).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear all", 
                  command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        # Numbering options
        numbering_frame = ttk.LabelFrame(main_frame, text="Page numbering", 
                                        padding="10")
        numbering_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), 
                            pady=10)
        
        self.add_numbers = tk.BooleanVar(value=False)
        ttk.Checkbutton(numbering_frame, text="Add page numbers (format n/n)", 
                       variable=self.add_numbers,
                       command=self.toggle_numbering_options).grid(row=0, column=0, 
                                                                    columnspan=3, 
                                                                    sticky=tk.W, pady=5)
        
        # Position
        ttk.Label(numbering_frame, text="Position:").grid(row=1, column=0, 
                                                          sticky=tk.W, padx=5)
        self.position = ttk.Combobox(numbering_frame, width=20, state='disabled')
        self.position['values'] = ('Bottom center', 'Bottom right', 
                                   'Bottom left', 'Top center',
                                   'Top right', 'Top left')
        self.position.current(4)  # Top right by default
        self.position.grid(row=1, column=1, padx=5, sticky=tk.W)
        
        # Font size
        ttk.Label(numbering_frame, text="Size:").grid(row=1, column=2, 
                                                        sticky=tk.W, padx=5)
        self.font_size = ttk.Spinbox(numbering_frame, from_=8, to=20, 
                                     width=10, state='disabled')
        self.font_size.set(16)  # Size 16 by default
        self.font_size.grid(row=1, column=3, padx=5, sticky=tk.W)
        
        # Margin
        ttk.Label(numbering_frame, text="Margin:").grid(row=2, column=0, 
                                                        sticky=tk.W, padx=5, pady=5)
        self.margin_var = tk.IntVar(value=15)  # Margin 15 by default
        self.margin = ttk.Spinbox(numbering_frame, from_=10, to=100, 
                                  width=10, state='disabled', 
                                  textvariable=self.margin_var)
        self.margin.grid(row=2, column=1, padx=5, sticky=tk.W, pady=5)
        ttk.Label(numbering_frame, text="px").grid(row=2, column=2, 
                                                   sticky=tk.W)
        
        # Output name
        output_frame = ttk.LabelFrame(main_frame, text="Output file", 
                                     padding="10")
        output_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), 
                         pady=10)
        
        ttk.Label(output_frame, text="Name:").grid(row=0, column=0, 
                                                      sticky=tk.W, padx=5)
        self.output_name = ttk.Entry(output_frame, width=40)
        self.output_name.grid(row=0, column=1, padx=5)
        self.output_name.insert(0, "merged_document.pdf")
        
        ttk.Button(output_frame, text="Browse...", 
                  command=self.browse_output).grid(row=0, column=2, padx=5)
        
        # Merge button
        self.merge_btn = ttk.Button(main_frame, text="MERGE PDFs", 
                                    command=self.merge_pdfs,
                                    style='Accent.TButton')
        self.merge_btn.grid(row=5, column=0, columnspan=3, pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        # Status
        self.status_label = ttk.Label(main_frame, text="Ready", 
                                      foreground="green")
        self.status_label.grid(row=7, column=0, columnspan=3, pady=5)
    
    def toggle_numbering_options(self):
        state = 'normal' if self.add_numbers.get() else 'disabled'
        self.position.config(state='readonly' if state == 'normal' else state)
        self.font_size.config(state=state)
        self.margin.config(state=state)
    
    def add_pdfs(self):
        files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        for file in files:
            if file not in self.pdf_files:
                self.pdf_files.append(file)
                self.listbox.insert(tk.END, Path(file).name)
        self.update_status(f"{len(self.pdf_files)} file(s) loaded")
    
    def remove_pdf(self):
        selection = self.listbox.curselection()
        if selection:
            index = selection[0]
            self.listbox.delete(index)
            self.pdf_files.pop(index)
            self.update_status("File removed")
    
    def move_up(self):
        selection = self.listbox.curselection()
        if selection and selection[0] > 0:
            index = selection[0]
            self.pdf_files[index], self.pdf_files[index-1] = \
                self.pdf_files[index-1], self.pdf_files[index]
            item = self.listbox.get(index)
            self.listbox.delete(index)
            self.listbox.insert(index-1, item)
            self.listbox.selection_set(index-1)
    
    def move_down(self):
        selection = self.listbox.curselection()
        if selection and selection[0] < len(self.pdf_files) - 1:
            index = selection[0]
            self.pdf_files[index], self.pdf_files[index+1] = \
                self.pdf_files[index+1], self.pdf_files[index]
            item = self.listbox.get(index)
            self.listbox.delete(index)
            self.listbox.insert(index+1, item)
            self.listbox.selection_set(index+1)
    
    def clear_all(self):
        self.pdf_files.clear()
        self.listbox.delete(0, tk.END)
        self.update_status("List cleared")
    
    def browse_output(self):
        filename = filedialog.asksaveasfilename(
            title="Save PDF as",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        if filename:
            self.output_name.delete(0, tk.END)
            self.output_name.insert(0, filename)
    
    def create_page_number_overlay(self, page_num, total_pages, width, height):
        """Creates an overlay with the page number"""
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=(width, height))
        
        font_size = int(self.font_size.get())
        margin = self.margin_var.get()
        text = f"{page_num}/{total_pages}"
        position = self.position.get()
        
        # Calculate coordinates based on position
        if 'Bottom' in position:
            y = margin
        else:  # Top
            y = height - margin
        
        if 'center' in position:
            x = width / 2
            can.drawCentredString(x, y, text)
        elif 'right' in position:
            x = width - margin
            can.drawRightString(x, y, text)
        else:  # left
            x = margin
            can.drawString(x, y, text)
        
        can.setFont("Helvetica", font_size)
        can.save()
        packet.seek(0)
        return PyPDF2.PdfReader(packet)
    
    def merge_pdfs(self):
        if len(self.pdf_files) < 2:
            messagebox.showwarning("Warning", 
                                  "You must select at least 2 PDF files")
            return
        
        output_file = self.output_name.get()
        if not output_file:
            messagebox.showwarning("Warning", 
                                  "You must specify an output name")
            return
        
        if not output_file.endswith('.pdf'):
            output_file += '.pdf'
        
        try:
            self.progress.start()
            self.merge_btn.config(state='disabled')
            self.update_status("Merging PDFs...")
            
            merger = PyPDF2.PdfMerger()
            
            # First merge all PDFs
            for pdf in self.pdf_files:
                merger.append(pdf)
            
            # If numbering is required
            if self.add_numbers.get():
                self.update_status("Adding page numbers...")
                temp_output = io.BytesIO()
                merger.write(temp_output)
                merger.close()
                temp_output.seek(0)
                
                # Read the temporary PDF
                pdf_reader = PyPDF2.PdfReader(temp_output)
                pdf_writer = PyPDF2.PdfWriter()
                total_pages = len(pdf_reader.pages)
                
                # Add numbers to each page
                for page_num in range(total_pages):
                    page = pdf_reader.pages[page_num]
                    page_width = float(page.mediabox.width)
                    page_height = float(page.mediabox.height)
                    
                    # Create overlay with the number
                    overlay = self.create_page_number_overlay(
                        page_num + 1, total_pages, page_width, page_height
                    )
                    page.merge_page(overlay.pages[0])
                    pdf_writer.add_page(page)
                
                # Save the final file
                with open(output_file, 'wb') as output:
                    pdf_writer.write(output)
            else:
                # Save directly without numbering
                merger.write(output_file)
                merger.close()
            
            self.progress.stop()
            self.merge_btn.config(state='normal')
            self.update_status("PDFs merged successfully!", "green")
            messagebox.showinfo("Success", 
                              f"PDFs merged successfully to:\n{output_file}")
            
        except Exception as e:
            self.progress.stop()
            self.merge_btn.config(state='normal')
            self.update_status("Error merging PDFs", "red")
            messagebox.showerror("Error", f"Error merging PDFs:\n{str(e)}")
    
    def update_status(self, message, color="blue"):
        self.status_label.config(text=message, foreground=color)

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()