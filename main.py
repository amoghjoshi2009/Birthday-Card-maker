import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading

# Import custom modules
import utils
import templates
import ui_components

# --- Custom Styling Helper ---
def setup_styles():
    style = ttk.Style()
    style.theme_use('clam')
    
    # Colors
    bg_color = "#f8fafc"
    accent_color = "#4f46e5"
    text_color = "#1e293b"
    
    style.configure("TFrame", background=bg_color)
    style.configure("TLabel", background=bg_color, foreground=text_color, font=("Segoe UI", 10))
    style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
    style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground=accent_color)
    style.configure("SubHeader.TLabel", font=("Segoe UI", 11, "italic"), foreground="#64748b")
    
    style.configure("TNotebook", background=bg_color)
    style.configure("TNotebook.Tab", padding=[12, 4], font=("Segoe UI", 10))

class BirthdayApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Birthday Card Creator PRO")
        self.geometry("800x900")
        self.configure(bg="#f8fafc")
        setup_styles()
        
        self.slide_widgets = [] # List of SlideEntry objects
        self.setup_ui()
        
    def setup_ui(self):
        # --- Header ---
        header = ttk.Frame(self, padding=20)
        header.pack(fill="x")
        ttk.Label(header, text="✨ Birthday Card Creator PRO", style="Header.TLabel").pack()
        ttk.Label(header, text="Create unforgettable digital memories", style="SubHeader.TLabel").pack()

        # --- Main Tabs ---
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=5)
        
        self.tab_general = ttk.Frame(self.notebook, padding=15)
        self.tab_slides = ttk.Frame(self.notebook, padding=15)
        self.tab_style = ttk.Frame(self.notebook, padding=15)
        
        self.notebook.add(self.tab_general, text="⚙️ General")
        self.notebook.add(self.tab_style, text="🎨 Style & FX")
        self.notebook.add(self.tab_slides, text="📸 Slides")

        self.build_general_tab()
        self.build_style_tab()
        self.build_slides_tab()

        # --- Footer ---
        footer = ttk.Frame(self, padding=15)
        footer.pack(fill="x")
        
        self.status_var = tk.StringVar(value="Ready to create magic!")
        ttk.Label(footer, textvariable=self.status_var, font=("Segoe UI", 9)).pack(side="left")
        
        self.generate_btn = tk.Button(footer, text="🚀 Generate Website", 
                                      bg="#4f46e5", fg="white", font=("Segoe UI", 12, "bold"),
                                      padx=25, pady=8, borderwidth=0, cursor="hand2",
                                      command=self.start_generation)
        self.generate_btn.pack(side="right")

        # Initial Slide
        self.add_slide()

    def build_general_tab(self):
        # Password
        frm = ttk.LabelFrame(self.tab_general, text="Security & Intro", padding=15)
        frm.pack(fill="x", pady=10)
        
        ttk.Label(frm, text="Lock Password:").grid(row=0, column=0, sticky="w", pady=5)
        self.password_var = tk.StringVar(value="123")
        ttk.Entry(frm, textvariable=self.password_var, width=20).grid(row=0, column=1, padx=10, sticky="w")
        
        ttk.Label(frm, text="Browser Title:").grid(row=1, column=0, sticky="w", pady=5)
        self.title_var = tk.StringVar(value="Happy Birthday!")
        ttk.Entry(frm, textvariable=self.title_var, width=30).grid(row=1, column=1, padx=10, sticky="w")

        # Music
        aud_frm = ttk.LabelFrame(self.tab_general, text="Background Music", padding=15)
        aud_frm.pack(fill="x", pady=10)
        
        ttk.Label(aud_frm, text="MP3 File (Max 5MB):").pack(anchor="w")
        h_box = ttk.Frame(aud_frm)
        h_box.pack(fill="x", pady=5)
        self.music_path = tk.StringVar()
        ttk.Entry(h_box, textvariable=self.music_path).pack(side="left", fill="x", expand=True)
        ttk.Button(h_box, text="Browse", command=self.browse_music).pack(side="left", padx=5)
        
        # Welcome & Goodbye
        img_frm = ttk.LabelFrame(self.tab_general, text="Global Images", padding=15)
        img_frm.pack(fill="x", pady=10)
        
        ttk.Label(img_frm, text="Final 'We Love You' Image:").pack(anchor="w")
        h_box2 = ttk.Frame(img_frm)
        h_box2.pack(fill="x", pady=5)
        self.final_img_path = tk.StringVar()
        ttk.Entry(h_box2, textvariable=self.final_img_path).pack(side="left", fill="x", expand=True)
        ttk.Button(h_box2, text="Browse", command=self.browse_final_img).pack(side="left", padx=5)

    def build_style_tab(self):
        frm = ttk.LabelFrame(self.tab_style, text="Visual Customization", padding=20)
        frm.pack(fill="both", expand=True)
        
        # Helper to create combos from loaded JSON keys
        def create_combo(label, options, row, default=None):
            ttk.Label(frm, text=label).grid(row=row, column=0, sticky="w", pady=10)
            var = tk.StringVar(value=default if default else (options[0] if options else ""))
            cb = ttk.Combobox(frm, textvariable=var, values=options, state="readonly", width=25)
            cb.grid(row=row, column=1, padx=10, sticky="w")
            return var

        self.theme_var = create_combo("Color Theme:", list(templates.THEMES.keys()), 0, "Rose (Default)")
        self.font_var = create_combo("Heading Font:", list(templates.FONTS.keys()), 1, "Playful Script")
        self.trans_var = create_combo("Slide Transition:", list(templates.TRANSITIONS.keys()), 2, "Classic Fade")
        self.effect_var = create_combo("Particle Effect:", ["None", "Confetti", "Hearts", "Snow", "Balloons"], 3, "Confetti")

    def build_slides_tab(self):
        toolbar = ttk.Frame(self.tab_slides)
        toolbar.pack(fill="x", pady=(0, 10))
        ttk.Button(toolbar, text="+ Add New Slide", command=self.add_slide).pack(side="left")
        
        self.scroll_area = ui_components.ScrollableFrame(self.tab_slides)
        self.scroll_area.pack(fill="both", expand=True)

    # --- Actions ---
    def browse_music(self):
        f = filedialog.askopenfilename(filetypes=[("Audio", "*.mp3 *.wav")])
        if f: self.music_path.set(f)

    def browse_final_img(self):
        f = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.gif")])
        if f: self.final_img_path.set(f)

    # --- Slide Logic ---
    def add_slide(self):
        count = len(self.slide_widgets) + 1
        slide = ui_components.SlideEntry(
            self.scroll_area.scrollable_frame,
            count,
            self.move_slide_up,
            self.move_slide_down,
            self.remove_slide
        )
        self.slide_widgets.append(slide)
        self.scroll_area.canvas.update_idletasks()
        self.scroll_area.canvas.yview_moveto(1.0)

    def move_slide_up(self, slide_obj):
        idx = self.slide_widgets.index(slide_obj)
        if idx > 0:
            self.slide_widgets[idx], self.slide_widgets[idx-1] = self.slide_widgets[idx-1], self.slide_widgets[idx]
            self.refresh_slides()

    def move_slide_down(self, slide_obj):
        idx = self.slide_widgets.index(slide_obj)
        if idx < len(self.slide_widgets) - 1:
            self.slide_widgets[idx], self.slide_widgets[idx+1] = self.slide_widgets[idx+1], self.slide_widgets[idx]
            self.refresh_slides()

    def remove_slide(self, slide_obj):
        slide_obj.destroy()
        self.slide_widgets.remove(slide_obj)
        self.refresh_slides()

    def refresh_slides(self):
        # Re-pack all slides in order and update numbers
        for i, s in enumerate(self.slide_widgets):
            s.pack_forget()
            s.pack(fill="x", padx=5, pady=5)
            s.update_index(i + 1)

    # --- Generation Logic ---
    def start_generation(self):
        self.generate_btn.config(state="disabled", text="Generating...")
        threading.Thread(target=self.generate_logic).start()

    def generate_logic(self):
        try:
            # 1. Gather Configuration
            config = {
                "password": self.password_var.get().strip() or "123",
                "title": self.title_var.get().strip(),
                "theme": self.theme_var.get(),
                "font": self.font_var.get(),
                "trans": self.trans_var.get(),
                "effect": self.effect_var.get()
            }
            
            # 2. Process Global Assets
            self.status_var.set("Processing Assets...")
            welcome_img = utils.process_image(None, utils.DEFAULT_WELCOME_IMG)
            final_img = utils.process_image(self.final_img_path.get(), utils.DEFAULT_FINAL_IMG)
            audio_b64 = utils.process_audio(self.music_path.get())
            
            # 3. Build HTML Body
            slides_html = f"""
            <div class="bg-animation"></div>
            <div class="progress-track"><div class="progress-fill" id="progress"></div></div>

            <!-- Slide 1: Welcome -->
            <div class="page active" id="page1">
                <div class="page-content-wrapper">
                    <h1 class="theme-font text-5xl sm:text-6xl mb-4">{config['title']}</h1>
                    <div class="photo-frame"><img src="{welcome_img}" alt="Welcome"></div>
                    <p class="text-lg mt-6" style="opacity: 0.8">Swipe or click next to open your digital scrapbook. 🎈</p>
                </div>
            </div>
            """
            
            total_slides = len(self.slide_widgets)
            for i, slide_widget in enumerate(self.slide_widgets):
                self.status_var.set(f"Processing Slide {i+1}/{total_slides}...")
                
                data = slide_widget.get_data()
                name = data["name"].strip().title()
                heading = data["heading"].strip()
                para = data["message"]
                img_data = utils.process_image(data["image_path"], utils.DEFAULT_WELCOME_IMG)
                
                slides_html += f"""
                <div class="page" id="page{i+2}">
                    <div class="page-content-wrapper">
                        <span class="wish-from">From {name}</span>
                        <h2 class="theme-font text-4xl mb-4">{heading}</h2>
                        <div class="photo-frame"><img src="{img_data}" alt="{name}"></div>
                        <p class="text-lg leading-relaxed mt-6">{para}</p>
                    </div>
                </div>
                """

            total_pages = total_slides + 2
            slides_html += f"""
            <div class="page" id="page{total_pages}">
                <div class="page-content-wrapper">
                    <h2 class="theme-font text-5xl mb-6">We Love You! ❤️</h2>
                    <div class="photo-frame"><img src="{final_img}" alt="Friends"></div>
                    <button onclick="location.reload()" class="mt-8 text-sm uppercase tracking-widest hover:opacity-75" style="color: var(--text-main); border: none; background: none; cursor: pointer;">Replay</button>
                </div>
            </div>
            <div class="nav-container">
                <button class="nav-btn hidden" id="prevBtn" onclick="changePage(-1)">← Back</button>
                <button class="nav-btn" id="nextBtn" onclick="changePage(1)">Next →</button>
            </div>
            """

            # 4. Encrypt
            self.status_var.set("Encrypting...")
            encrypted_blob = utils.aes_encrypt(slides_html, config["password"])
            
            # 5. Assemble Final HTML
            css_block = templates.get_css(config["theme"], config["font"], config["trans"])
            js_block = templates.get_js(encrypted_blob, total_pages, audio_b64, config["effect"])
            
            final_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>{config['title']}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    {css_block}
</head>
<body>
    <div id="login-screen">
        <div class="login-box">
            <h2 class="theme-font text-3xl mb-6">Secret Message 🔒</h2>
            <p class="text-sm mb-4" style="opacity: 0.6">Enter the magic word.</p>
            <input type="password" id="passInput" placeholder="Password" onkeyup="if(event.key==='Enter') unlock()">
            <button class="nav-btn w-full justify-center" id="unlockBtn" onclick="unlock()">Unlock</button>
            <p id="error" class="text-rose-500 text-sm mt-3 min-h-[20px]"></p>
        </div>
    </div>
    <div id="app-content"></div>
    {js_block}
</body>
</html>"""
            
            save_path = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML Files", "*.html")])
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(final_html)
                messagebox.showinfo("Success", f"Saved to: {save_path}")

        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.status_var.set("Ready")
            self.generate_btn.config(state="normal", text="🚀 Generate Website")

if __name__ == "__main__":
    app = BirthdayApp()
    app.mainloop()