import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext

class ScrollableFrame(ttk.Frame):
    """Helper for scrollable areas."""
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        canvas = tk.Canvas(self, borderwidth=0, background="#f8fafc")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas, style="TFrame")

        self.scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.canvas = canvas

class SlideEntry(ttk.LabelFrame):
    """A self-contained modular component for a single slide's data."""
    def __init__(self, parent, index, on_move_up, on_move_down, on_delete):
        super().__init__(parent, text=f"Slide #{index}", padding=10)
        self.pack(fill="x", padx=5, pady=5)
        
        self.on_move_up = on_move_up
        self.on_move_down = on_move_down
        self.on_delete = on_delete

        self.create_widgets()

    def create_widgets(self):
        # Layout
        grid = ttk.Frame(self)
        grid.pack(fill="x")
        
        # Name Input
        ttk.Label(grid, text="Name:").grid(row=0, column=0, sticky="e")
        self.name_entry = ttk.Entry(grid, width=25)
        self.name_entry.grid(row=0, column=1, sticky="w", padx=5, pady=2)
        
        # Heading Input
        ttk.Label(grid, text="Heading:").grid(row=1, column=0, sticky="e")
        self.head_entry = ttk.Entry(grid, width=25)
        self.head_entry.insert(0, "Happy Birthday!")
        self.head_entry.grid(row=1, column=1, sticky="w", padx=5, pady=2)
        
        # Message Input
        ttk.Label(grid, text="Message:").grid(row=0, column=2, sticky="ne", padx=10)
        self.msg_text = scrolledtext.ScrolledText(grid, width=30, height=4, font=("Segoe UI", 9))
        self.msg_text.grid(row=0, column=3, rowspan=3, sticky="w")

        # Image Row
        img_row = ttk.Frame(self)
        img_row.pack(fill="x", pady=5)
        ttk.Label(img_row, text="Photo:").pack(side="left")
        
        self.img_path_var = tk.StringVar()
        ttk.Entry(img_row, textvariable=self.img_path_var).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(img_row, text="📂", width=3, command=self.browse_image).pack(side="left")
        
        # Control Buttons
        btn_row = ttk.Frame(self)
        btn_row.pack(anchor="e", pady=5)
        
        ttk.Button(btn_row, text="↑", width=3, command=lambda: self.on_move_up(self)).pack(side="left", padx=2)
        ttk.Button(btn_row, text="↓", width=3, command=lambda: self.on_move_down(self)).pack(side="left", padx=2)
        ttk.Button(btn_row, text="Delete", command=lambda: self.on_delete(self)).pack(side="left", padx=5)

    def browse_image(self):
        f = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.gif")])
        if f: self.img_path_var.set(f)

    def get_data(self):
        """Extract data from widgets"""
        return {
            "name": self.name_entry.get(),
            "heading": self.head_entry.get(),
            "message": self.msg_text.get("1.0", "end").strip(),
            "image_path": self.img_path_var.get()
        }

    def update_index(self, index):
        self.config(text=f"Slide #{index}")