import tkinter as tk
from tkinter import filedialog, font as tkfont, messagebox, ttk
import random
import xml.etree.ElementTree as ET
from pathlib import Path


SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

BACKGROUND = "#1A0B2E"
PANEL = "#2D1600"
TEXT = "#E8E8E8"
ORANGE = "#FF7518"
BLOOD_RED = "#8B0000"

THEMES = {
    "Midnight Moon": {
        "top": "#14071F",
        "bottom": "#2D1600",
        "accent": "#FF7518",
        "moon": "#FFF1C7",
        "glow": "#FFB85C",
    },
    "Blood Moon": {
        "top": "#25030B",
        "bottom": "#720D1B",
        "accent": "#FF5A63",
        "moon": "#A8323B",
        "glow": "#C62035",
    },
    "Harvest Night": {
        "top": "#28150D",
        "bottom": "#A34E1C",
        "accent": "#FFB347",
        "moon": "#FFE2A0",
        "glow": "#E8993D",
    },
}


def hex_to_rgb(color):
    color = color.lstrip("#")
    return tuple(int(color[index:index + 2], 16) for index in (0, 2, 4))


def blend_colors(start, end, amount):
    start_rgb = hex_to_rgb(start)
    end_rgb = hex_to_rgb(end)
    channels = [
        round(first + (last - first) * amount)
        for first, last in zip(start_rgb, end_rgb)
    ]
    return "#{:02X}{:02X}{:02X}".format(*channels)


class KiroweenInvitationGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Kiroween Invitation Generator")
        self.root.configure(bg=BACKGROUND)
        self.root.minsize(1000, 940)
        self.root.geometry("1120x1000")

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.configure_styles()

        self.values = {
            "Guest Name": tk.StringVar(value="Your Guest"),
            "Event Title": tk.StringVar(value="KIROWEEN"),
            "Date": tk.StringVar(value="October 31"),
            "Time": tk.StringVar(value="7:00 PM"),
            "Location": tk.StringVar(value="The Old Manor"),
            "Theme": tk.StringVar(value="Midnight Moon"),
        }
        self.flicker_on = True
        self._draw_job = None
        self.decorations = {
            "pumpkin_left": {"kind": "pumpkin", "x": 105.0, "y": 690.0},
            "pumpkin_right": {"kind": "pumpkin", "x": 492.0, "y": 700.0},
            "bat_left": {"kind": "bat", "x": 110.0, "y": 340.0},
            "bat_right": {"kind": "bat", "x": 493.0, "y": 335.0},
        }
        self.dragging_decoration = None
        self.drag_offset = (0.0, 0.0)

        self.build_layout()
        for variable in self.values.values():
            variable.trace_add("write", self.schedule_preview)
        self.canvas.bind("<Configure>", self.schedule_preview)
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.drag_decoration)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)
        self.root.after(500, self.animate_title)
        self.schedule_preview()

    def configure_styles(self):
        self.style.configure("App.TFrame", background=BACKGROUND)
        self.style.configure("Panel.TFrame", background=PANEL)
        self.style.configure(
            "Heading.TLabel",
            background=BACKGROUND,
            foreground=TEXT,
            font=("Segoe UI", 20, "bold"),
        )
        self.style.configure(
            "Subheading.TLabel",
            background=BACKGROUND,
            foreground="#B9A8C7",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "PanelTitle.TLabel",
            background=PANEL,
            foreground=ORANGE,
            font=("Segoe UI", 12, "bold"),
        )
        self.style.configure(
            "Field.TLabel",
            background=PANEL,
            foreground=TEXT,
            font=("Segoe UI", 10, "bold"),
        )
        self.style.configure(
            "TEntry",
            fieldbackground="#1D0D05",
            foreground=TEXT,
            insertcolor=TEXT,
            bordercolor="#69401F",
            lightcolor="#69401F",
            darkcolor="#1D0D05",
            padding=(9, 8),
        )
        self.style.map(
            "TEntry",
            bordercolor=[("focus", ORANGE)],
            lightcolor=[("focus", ORANGE)],
        )
        self.style.configure(
            "TCombobox",
            fieldbackground="#1D0D05",
            background="#1D0D05",
            foreground=TEXT,
            arrowcolor=ORANGE,
            bordercolor="#69401F",
            padding=(8, 7),
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", "#1D0D05")],
            foreground=[("readonly", TEXT)],
            selectbackground=[("readonly", "#1D0D05")],
            selectforeground=[("readonly", TEXT)],
        )
        self.style.configure(
            "Download.TButton",
            background=ORANGE,
            foreground="#1A0B2E",
            font=("Segoe UI", 12, "bold"),
            padding=(24, 13),
            borderwidth=0,
        )
        self.style.map(
            "Download.TButton",
            background=[("active", "#FF9A4D"), ("pressed", BLOOD_RED)],
            foreground=[("pressed", TEXT)],
        )
        self.style.configure(
            "Summon.TButton",
            background=BLOOD_RED,
            foreground=TEXT,
            font=("Segoe UI", 12, "bold"),
            padding=(24, 13),
            borderwidth=0,
        )
        self.style.map(
            "Summon.TButton",
            background=[("active", "#B22222"), ("pressed", "#5E0000")],
        )

    def build_layout(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        header = ttk.Frame(self.root, style="App.TFrame", padding=(24, 18, 24, 12))
        header.grid(row=0, column=0, sticky="ew")
        ttk.Label(
            header, text="KIROWEEN", style="Heading.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="A little moonlight. A little mischief. Your invitation, conjured.",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        content = ttk.Frame(self.root, style="App.TFrame", padding=(24, 8, 24, 14))
        content.grid(row=1, column=0, sticky="nsew")
        content.columnconfigure(0, weight=0)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        self.form = ttk.Frame(content, style="Panel.TFrame", padding=20, width=300)
        self.form.grid(row=0, column=0, sticky="nsw", padx=(0, 18))
        self.form.grid_propagate(False)
        ttk.Label(
            self.form, text="MAKE IT SPOOKY", style="PanelTitle.TLabel"
        ).pack(anchor="w", pady=(2, 18))

        for label in ("Guest Name", "Event Title", "Date", "Time", "Location"):
            ttk.Label(self.form, text=label, style="Field.TLabel").pack(
                anchor="w", pady=(0, 6)
            )
            entry = ttk.Entry(self.form, textvariable=self.values[label])
            entry.pack(fill="x", pady=(0, 16))
            entry.bind("<KeyRelease>", self.schedule_preview)

        ttk.Label(self.form, text="Theme", style="Field.TLabel").pack(
            anchor="w", pady=(0, 6)
        )
        theme_box = ttk.Combobox(
            self.form,
            textvariable=self.values["Theme"],
            values=tuple(THEMES),
            state="readonly",
        )
        theme_box.pack(fill="x")
        theme_box.bind("<<ComboboxSelected>>", self.schedule_preview)

        ttk.Label(
            self.form,
            text="Your details update the\ninvitation as you type.",
            background=PANEL,
            foreground="#B9A8C7",
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w", side="bottom", pady=(16, 2))

        preview_frame = ttk.Frame(content, style="App.TFrame")
        preview_frame.grid(row=0, column=1, sticky="nsew")
        preview_frame.rowconfigure(0, weight=1)
        preview_frame.columnconfigure(0, weight=1)
        self.canvas = tk.Canvas(
            preview_frame,
            width=600,
            height=800,
            bg=BACKGROUND,
            highlightthickness=1,
            highlightbackground="#583568",
            bd=0,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")

        footer = ttk.Frame(self.root, style="App.TFrame", padding=(24, 0, 24, 22))
        footer.grid(row=2, column=0, sticky="ew")
        footer.columnconfigure(0, weight=1)
        buttons = ttk.Frame(footer, style="App.TFrame")
        buttons.grid(row=0, column=0)
        ttk.Button(
            buttons,
            text="SUMMON MAGIC",
            style="Summon.TButton",
            command=self.summon_magic,
        ).pack(side="left", padx=(0, 12))
        ttk.Button(
            buttons,
            text="DOWNLOAD SVG",
            style="Download.TButton",
            command=self.export_svg,
        ).pack(side="left")

    def schedule_preview(self, *_):
        if self._draw_job is not None:
            self.root.after_cancel(self._draw_job)
        self._draw_job = self.root.after_idle(self.draw_preview)

    def summon_magic(self):
        event_titles = (
            "Witches Sabbath",
            "Midnight Masquerade",
            "The Phantom Gala",
            "Dance of the Damned",
            "Night of the Hollow Moon",
        )
        spooky_locations = (
            "The Forgotten Crypt",
            "Spiderweb Hollow",
            "The Old Asylum",
            "Raven's End Manor",
            "Blackthorn Cemetery",
        )
        self.values["Theme"].set(random.choice(tuple(THEMES)))
        self.values["Event Title"].set(random.choice(event_titles))
        self.values["Location"].set(random.choice(spooky_locations))
        self.schedule_preview()

    def start_drag(self, event):
        self.dragging_decoration = None
        scale_x = self.canvas.winfo_width() / 600
        scale_y = self.canvas.winfo_height() / 800
        if scale_x <= 0 or scale_y <= 0:
            return
        mouse_x, mouse_y = event.x / scale_x, event.y / scale_y
        for name, decoration in reversed(list(self.decorations.items())):
            extent_x, extent_y = (
                (32, 27) if decoration["kind"] == "pumpkin" else (30, 20)
            )
            if (
                abs(mouse_x - decoration["x"]) <= extent_x
                and abs(mouse_y - decoration["y"]) <= extent_y
            ):
                self.dragging_decoration = name
                self.drag_offset = (
                    decoration["x"] - mouse_x,
                    decoration["y"] - mouse_y,
                )
                break

    def drag_decoration(self, event):
        if self.dragging_decoration is None:
            return
        scale_x = self.canvas.winfo_width() / 600
        scale_y = self.canvas.winfo_height() / 800
        if scale_x <= 0 or scale_y <= 0:
            return
        decoration = self.decorations[self.dragging_decoration]
        extent_x, extent_y = (
            (32, 27) if decoration["kind"] == "pumpkin" else (30, 20)
        )
        decoration["x"] = min(
            max(event.x / scale_x + self.drag_offset[0], extent_x),
            600 - extent_x,
        )
        decoration["y"] = min(
            max(event.y / scale_y + self.drag_offset[1], extent_y),
            800 - extent_y,
        )
        self.schedule_preview()

    def stop_drag(self, _event):
        self.dragging_decoration = None

    def animate_title(self):
        self.flicker_on = not self.flicker_on
        self.schedule_preview()
        self.root.after(620 if self.flicker_on else 280, self.animate_title)

    def event_title_font_size(self, title):
        maximum_width = 520
        base_size = 44
        title_font = tkfont.Font(
            root=self.root, family="Georgia", size=base_size, weight="bold"
        )
        measured_width = title_font.measure(title)
        if measured_width <= maximum_width:
            return base_size
        return max(12, int(base_size * maximum_width / measured_width))

    def draw_preview(self):
        self._draw_job = None
        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 2)
        height = max(canvas.winfo_height(), 2)
        sx, sy = width / 600, height / 800
        scale = min(sx, sy)
        theme_name = self.values["Theme"].get()
        theme = THEMES.get(theme_name, THEMES["Midnight Moon"])

        def point(x, y):
            return x * sx, y * sy

        def polygon(points, **options):
            transformed = []
            for x, y in points:
                transformed.extend(point(x, y))
            return canvas.create_polygon(*transformed, **options)

        for stripe in range(200):
            y0 = stripe * 4
            y1 = min(y0 + 4, 800)
            color = blend_colors(theme["top"], theme["bottom"], stripe / 199)
            canvas.create_rectangle(
                0, y0 * sy, width, y1 * sy + 1, fill=color, outline=color
            )

        for x, y, radius in (
            (457, 150, 73),
            (457, 150, 59),
            (457, 150, 45),
        ):
            px, py = point(x, y)
            r = radius * scale
            canvas.create_oval(
                px - r,
                py - r,
                px + r,
                py + r,
                fill=theme["glow"] if radius == 73 else theme["moon"],
                outline="",
                stipple="gray50" if radius == 73 else "",
            )
        moon_x, moon_y = point(457, 150)
        moon_r = 39 * scale
        canvas.create_oval(
            moon_x - moon_r,
            moon_y - moon_r,
            moon_x + moon_r,
            moon_y + moon_r,
            fill=theme["moon"],
            outline="",
        )
        if theme_name == "Blood Moon":
            craters = ((440, 145, 7), (468, 135, 5), (473, 163, 8),
                       (449, 172, 4), (459, 151, 3))
            for x, y, radius in craters:
                px, py = point(x, y)
                crater_radius = radius * scale
                canvas.create_oval(
                    px - crater_radius, py - crater_radius,
                    px + crater_radius, py + crater_radius,
                    fill="#68101B", outline="#8E2029",
                    width=max(1, round(scale)),
                )

        star_positions = (
            (75, 120), (156, 196), (305, 96), (553, 260), (360, 225),
            (48, 205), (108, 252), (195, 72), (243, 145), (278, 215),
            (332, 173), (390, 82), (520, 94), (572, 180), (87, 292),
            (215, 260), (385, 255), (133, 165), (320, 52), (555, 310),
        )
        if theme_name == "Midnight Moon":
            for x, y in star_positions:
                if 410 < x < 505 and 100 < y < 200:
                    continue
                px, py = point(x, y)
                r = 1.7 * scale
                canvas.create_oval(
                    px - r, py - r, px + r, py + r,
                    fill="#E8D8FF", outline=""
                )

        if theme_name == "Midnight Moon":
            self.draw_cobweb(0, 0, False, scale, point)
            self.draw_cobweb(600, 0, True, scale, point)

        mountain_colors = {
            "Midnight Moon": ("#170B20", "#100817"),
            "Blood Moon": ("#310912", "#1C0710"),
            "Harvest Night": ("#422112", "#28140E"),
        }
        near_color, far_color = mountain_colors.get(
            theme_name, mountain_colors["Midnight Moon"]
        )
        polygon(
            [(0, 565), (90, 488), (160, 555), (255, 474), (343, 560),
             (433, 490), (600, 570), (600, 800), (0, 800)],
            fill=near_color,
            outline="",
        )
        polygon(
            [(0, 625), (103, 570), (185, 628), (303, 547), (407, 635),
             (505, 565), (600, 620), (600, 800), (0, 800)],
            fill=far_color,
            outline="",
        )

        if theme_name == "Midnight Moon":
            self.draw_ghost(point, scale)

        self.draw_scene_shapes(self.theme_scenery(theme_name), point, scale)

        for decoration in self.decorations.values():
            x, y = decoration["x"], decoration["y"]
            if decoration["kind"] == "pumpkin":
                self.draw_pumpkin(x, y, scale, sx, sy, theme["accent"])
            elif theme_name == "Blood Moon":
                self.draw_spider(x, y, point, scale)
            elif theme_name == "Harvest Night":
                self.draw_scene_shapes(
                    self.crow_perch_shapes(x, y), point, scale
                )
                self.draw_crow(x, y, point, scale)
            else:
                self.draw_bat(x, y, scale, sx, sy)

        def text(value, x, y, size, color, font=("Segoe UI", "normal"), **kwargs):
            px, py = point(x, y)
            canvas.create_text(
                px,
                py,
                text=value,
                fill=color,
                font=(font[0], max(1, round(size * scale)), font[1]),
                **kwargs
            )

        text("YOU ARE CORDIALLY INVITED", 300, 75, 13, theme["accent"],
             ("Segoe UI", "bold"), anchor="center")
        event_title = self.values["Event Title"].get().strip() or "KIROWEEN"
        title_color = theme["moon"] if self.flicker_on else theme["glow"]
        text(event_title.upper(), 300, 281,
             self.event_title_font_size(event_title.upper()), title_color,
             ("Georgia", "bold"), anchor="center")
        text("A NIGHT OF HAUNTS & DELIGHTS", 300, 326, 12, TEXT,
             ("Segoe UI", "bold"), anchor="center")

        guest = self.values["Guest Name"].get().strip() or "Your Guest"
        text("IN HONOR OF", 300, 710, 10, theme["accent"],
             ("Segoe UI", "bold"), anchor="center")
        text(guest, 300, 739, 23, TEXT, ("Georgia", "bold"), anchor="center")
        date_time = "  •  ".join(
            value for value in (
                self.values["Date"].get().strip(),
                self.values["Time"].get().strip(),
            ) if value
        )
        text(date_time or "October 31  •  7:00 PM", 300, 769, 13, TEXT,
             ("Segoe UI", "normal"), anchor="center")
        location = self.values["Location"].get().strip() or "The Old Manor"
        text(location, 300, 789, 11, "#C9B6D7",
             ("Segoe UI", "normal"), anchor="center")

    def theme_scenery(self, theme_name):
        shapes = []

        def polygon(points, fill, stroke=None, width=1):
            shapes.append({
                "kind": "polygon", "points": points, "fill": fill,
                "stroke": stroke, "width": width,
            })

        def rect(x, y, width, height, fill, stroke=None, stroke_width=1):
            shapes.append({
                "kind": "rect", "x": x, "y": y, "width": width,
                "height": height, "fill": fill, "stroke": stroke,
                "stroke_width": stroke_width,
            })

        def oval(x1, y1, x2, y2, fill, opacity=1.0, stroke=None):
            shapes.append({
                "kind": "oval", "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                "fill": fill, "opacity": opacity, "stroke": stroke,
            })

        def line(points, stroke, width=1):
            shapes.append({
                "kind": "line", "points": points, "stroke": stroke,
                "width": width,
            })

        if theme_name == "Midnight Moon":
            silhouette = "#09070E"
            rect(175, 471, 246, 197, silhouette)
            polygon([(152, 482), (294, 380), (445, 482)], silhouette)
            rect(214, 418, 51, 72, silhouette)
            polygon([(204, 420), (239, 375), (275, 420)], silhouette)
            rect(332, 424, 53, 66, silhouette)
            polygon([(321, 427), (358, 376), (396, 427)], silhouette)
            rect(281, 540, 39, 128, "#1B0E18")
            for x, y in ((208, 518), (365, 518), (228, 575), (348, 575)):
                rect(x, y, 24, 34, "#FFB347")
                line([(x + 12, y), (x + 12, y + 34)], "#291321", 2)
                line([(x, y + 17), (x + 24, y + 17)], "#291321", 2)
            for points in (
                [(0, 675), (22, 649), (49, 670), (77, 643), (110, 675),
                 (110, 800), (0, 800)],
                [(490, 679), (518, 647), (546, 671), (575, 644), (600, 674),
                 (600, 800), (490, 800)],
            ):
                polygon(points, "#08070D")
            for x, y in ((35, 641), (63, 651), (535, 644), (565, 650)):
                oval(x - 5, y - 2, x + 5, y + 2, "#FFE66D")
                oval(x - 1, y - 2, x + 1, y + 2, "#17110D")
            for x, y, width, height in (
                (0, 682, 600, 45), (34, 665, 500, 48),
                (108, 701, 420, 42), (0, 730, 600, 50),
            ):
                oval(x, y, x + width, y + height, "#B8AFC5", 0.3)
            self.add_graveyard_fence_shapes(shapes)

        elif theme_name == "Blood Moon":
            silhouette = "#10070D"
            polygon(
                [(0, 670), (0, 563), (42, 563), (42, 545), (57, 563),
                 (91, 563), (91, 522), (108, 495), (124, 538), (124, 563),
                 (176, 563), (176, 535), (195, 550), (214, 526), (236, 563),
                 (281, 563), (281, 490), (302, 470), (320, 501), (320, 563),
                 (365, 563), (365, 536), (389, 550), (407, 526), (425, 563),
                 (474, 563), (474, 520), (492, 494), (509, 537), (509, 563),
                 (555, 563), (555, 542), (575, 562), (600, 562), (600, 800),
                 (0, 800)],
                silhouette,
            )
            for x, base in ((38, 656), (112, 650), (204, 669),
                            (394, 658), (520, 668), (572, 652)):
                line([(x, base), (x, base - 33)], "#B7A58D", 3)
                line([(x - 11, base - 22), (x + 11, base - 22)],
                     "#B7A58D", 3)
                polygon(
                    [(x, base - 35), (x - 5, base - 27), (x + 5, base - 27)],
                    "#B7A58D",
                )
            for x, y in ((152, 638), (280, 652), (451, 641)):
                polygon(
                    [(x, y), (x + 8, y - 22), (x + 16, y), (x + 26, y - 16),
                     (x + 31, y + 2), (x - 5, y + 2)],
                    "#1B0A12",
                )
            for x, y in ((70, 0), (190, 0), (320, 0), (450, 0), (540, 0)):
                line([(x, y), (x, y + 54)], "#6E2832", 1)
                oval(x - 6, y + 48, x + 6, y + 60, "#181016")
                for dx, dy in ((-9, -5), (9, -5), (-9, 5), (9, 5)):
                    line([(x, y + 54), (x + dx, y + 54 + dy)], "#181016", 1)
            self.add_graveyard_fence_shapes(shapes, color="#17080F", y_top=700)

        elif theme_name == "Harvest Night":
            silhouette = "#160D09"
            rect(187, 484, 225, 184, silhouette)
            polygon([(165, 490), (300, 402), (435, 490)], silhouette)
            rect(272, 548, 58, 120, "#24120B")
            rect(223, 521, 31, 40, "#9A501E")
            rect(344, 521, 31, 40, "#9A501E")
            line([(300, 408), (300, 476)], "#3A2012", 4)
            line([(222, 478), (264, 452), (300, 478), (338, 450), (378, 479)],
                 "#452313", 3)
            # Scarecrow crossbar, head, tattered coat, and glowing eyes.
            line([(112, 479), (112, 654)], "#4C2B16", 7)
            line([(72, 526), (154, 526)], "#4C2B16", 6)
            polygon([(84, 524), (95, 490), (112, 481), (130, 490), (141, 524)],
                    "#3A2116")
            oval(100, 502, 106, 508, "#FFE86A")
            oval(119, 502, 125, 508, "#FFE86A")
            polygon([(73, 530), (153, 530), (142, 569), (156, 615), (127, 603),
                     (111, 628), (96, 603), (68, 616), (82, 569)],
                    "#24150E")
            line([(112, 620), (94, 659)], "#4C2B16", 5)
            line([(112, 620), (132, 659)], "#4C2B16", 5)
            # Crooked field fence with two perched crows.
            line([(0, 626), (140, 635), (276, 620), (420, 632), (600, 617)],
                 "#5C351A", 6)
            line([(0, 661), (154, 668), (303, 653), (455, 665), (600, 650)],
                 "#5C351A", 6)
            for x, y, top in ((35, 674, 586), (135, 680, 594), (244, 662, 580),
                              (354, 672, 590), (470, 668, 582), (566, 658, 576)):
                line([(x, y), (x + 5, top), (x + 12, y)], "#593519", 5)
            for x, y in ((215, 613), (408, 623), (520, 612)):
                self.add_crow_shapes(shapes, x, y)
            for x in (24, 53, 452, 483, 552, 578):
                line([(x, 686), (x + 3, 626)], "#34501F", 3)
                line([(x + 3, 651), (x - 8, 641)], "#48652A", 2)
                line([(x + 3, 663), (x + 13, 650)], "#48652A", 2)

        return shapes

    def add_graveyard_fence_shapes(self, shapes, color="#0A0710", y_top=700):
        shapes.append({
            "kind": "rect", "x": 0, "y": y_top + 16, "width": 600,
            "height": 8, "fill": color,
        })
        shapes.append({
            "kind": "rect", "x": 0, "y": y_top + 58, "width": 600,
            "height": 8, "fill": color,
        })
        for x in range(4, 600, 32):
            shapes.append({
                "kind": "polygon",
                "points": [(x, 798), (x, y_top), (x + 5, y_top - 14),
                           (x + 10, y_top), (x + 10, 798)],
                "fill": color,
            })

    def add_crow_shapes(self, shapes, x, y):
        shapes.extend([
            {"kind": "oval", "x1": x - 12, "y1": y - 8, "x2": x + 10, "y2": y + 5,
             "fill": "#0D0912", "stroke": "#493A49"},
            {"kind": "oval", "x1": x + 4, "y1": y - 14, "x2": x + 16, "y2": y - 2,
             "fill": "#0D0912"},
            {"kind": "polygon", "points": [(x + 15, y - 10), (x + 23, y - 7),
                                             (x + 15, y - 5)], "fill": "#A85B32"},
            {"kind": "polygon", "points": [(x - 10, y - 2), (x - 22, y + 3),
                                             (x - 10, y + 5)], "fill": "#0D0912"},
            {"kind": "line", "points": [(x - 3, y + 4), (x - 3, y + 10)],
             "stroke": "#8C583A", "width": 1},
            {"kind": "line", "points": [(x + 5, y + 4), (x + 5, y + 10)],
             "stroke": "#8C583A", "width": 1},
        ])

    def crow_shapes(self, x, y):
        shapes = []
        self.add_crow_shapes(shapes, x, y)
        return shapes

    def crow_perch_shapes(self, x, y):
        return [
            {
                "kind": "line",
                "points": [(x - 28, y + 10), (x - 5, y + 13),
                           (x + 25, y + 9)],
                "stroke": "#5C351A",
                "width": 4,
            },
            {
                "kind": "line",
                "points": [(x - 20, y + 11), (x - 22, y + 23)],
                "stroke": "#593519",
                "width": 3,
            },
            {
                "kind": "line",
                "points": [(x + 17, y + 10), (x + 19, y + 22)],
                "stroke": "#593519",
                "width": 3,
            },
        ]

    def draw_scene_shapes(self, shapes, point, scale):
        for shape in shapes:
            kind = shape["kind"]
            if kind == "polygon":
                coords = [coordinate for pair in shape["points"]
                          for coordinate in point(*pair)]
                self.canvas.create_polygon(
                    *coords,
                    fill=shape.get("fill", ""),
                    outline=shape.get("stroke", ""),
                    width=max(1, round(shape.get("width", 1) * scale)),
                )
            elif kind == "rect":
                self.canvas.create_rectangle(
                    *point(shape["x"], shape["y"]),
                    *point(shape["x"] + shape["width"],
                           shape["y"] + shape["height"]),
                    fill=shape.get("fill", ""),
                    outline=shape.get("stroke", ""),
                    width=max(1, round(shape.get("stroke_width", 1) * scale)),
                )
            elif kind == "oval":
                opacity = shape.get("opacity", 1.0)
                self.canvas.create_oval(
                    *point(shape["x1"], shape["y1"]),
                    *point(shape["x2"], shape["y2"]),
                    fill=shape.get("fill", ""),
                    outline=shape.get("stroke", ""),
                    stipple="gray25" if opacity < 0.4 else (
                        "gray50" if opacity < 1 else ""
                    ),
                )
            elif kind == "line":
                coords = [coordinate for pair in shape["points"]
                          for coordinate in point(*pair)]
                self.canvas.create_line(
                    *coords,
                    fill=shape["stroke"],
                    width=max(1, round(shape.get("width", 1) * scale)),
                    smooth=shape.get("smooth", False),
                )

    def draw_spider(self, x, y, point, scale):
        self.canvas.create_line(
            *point(x, y - 18), *point(x, y - 5),
            fill="#6E2832", width=max(1, round(scale))
        )
        px, py = point(x, y)
        radius = 5 * scale
        self.canvas.create_oval(
            px - radius, py - radius, px + radius, py + radius,
            fill="#181016", outline="#A13A46", width=max(1, round(scale))
        )
        for dx, dy in ((-9, -5), (9, -5), (-9, 5), (9, 5)):
            self.canvas.create_line(
                *point(x, y), *point(x + dx, y + dy),
                fill="#181016", width=max(1, round(scale))
            )

    def append_svg_scene(self, root, shapes):
        for shape in shapes:
            kind = shape["kind"]
            if kind == "polygon":
                attributes = {
                    "points": " ".join(
                        "%s,%s" % pair for pair in shape["points"]
                    ),
                    "fill": shape.get("fill", "none"),
                    "stroke": shape.get("stroke") or "none",
                    "stroke-width": str(shape.get("width", 1)),
                }
                self.svg_element(root, "polygon", attributes)
            elif kind == "rect":
                attributes = {
                    "x": str(shape["x"]),
                    "y": str(shape["y"]),
                    "width": str(shape["width"]),
                    "height": str(shape["height"]),
                    "fill": shape.get("fill", "none"),
                    "stroke": shape.get("stroke") or "none",
                    "stroke-width": str(shape.get("stroke_width", 1)),
                }
                self.svg_element(root, "rect", attributes)
            elif kind == "oval":
                attributes = {
                    "cx": str((shape["x1"] + shape["x2"]) / 2),
                    "cy": str((shape["y1"] + shape["y2"]) / 2),
                    "rx": str((shape["x2"] - shape["x1"]) / 2),
                    "ry": str((shape["y2"] - shape["y1"]) / 2),
                    "fill": shape.get("fill", "none"),
                    "opacity": str(shape.get("opacity", 1.0)),
                    "stroke": shape.get("stroke") or "none",
                }
                self.svg_element(root, "ellipse", attributes)
            elif kind == "line":
                attributes = {
                    "points": " ".join(
                        "%s,%s" % pair for pair in shape["points"]
                    ),
                    "fill": "none",
                    "stroke": shape["stroke"],
                    "stroke-width": str(shape.get("width", 1)),
                    "stroke-linecap": "round",
                    "stroke-linejoin": "round",
                }
                self.svg_element(root, "polyline", attributes)

    def draw_cobweb(self, origin_x, origin_y, mirrored, scale, point):
        offsets = [(0, 116), (36, 112), (75, 96), (108, 72), (116, 36), (112, 0)]

        def coords(offset):
            x, y = offset
            return point(origin_x + (-x if mirrored else x), origin_y + y)

        origin = point(origin_x, origin_y)
        for offset in offsets:
            endpoint = coords(offset)
            self.canvas.create_line(
                *origin, *endpoint,
                fill="#D8C5E5",
                stipple="gray50",
                width=max(1, round(scale)),
            )
        for fraction in (0.22, 0.44, 0.66, 0.88):
            ring = []
            for offset in offsets:
                x, y = offset
                ring.extend(point(
                    origin_x + (-x if mirrored else x) * fraction,
                    origin_y + y * fraction,
                ))
            ring.extend(ring[:2])
            self.canvas.create_line(
                *ring,
                fill="#D8C5E5",
                stipple="gray50",
                width=max(1, round(scale)),
            )

    def draw_ghost(self, point, scale):
        ghost = "#E8E8E8"
        head_left, head_top = point(148, 413)
        head_right, head_bottom = point(180, 449)
        self.canvas.create_oval(
            head_left, head_top, head_right, head_bottom,
            fill=ghost, stipple="gray25", outline=""
        )
        body_points = [
            (145, 439), (183, 439), (183, 462), (177, 458),
            (171, 464), (165, 459), (159, 464), (153, 459),
            (147, 463), (145, 459),
        ]
        transformed = []
        for x, y in body_points:
            transformed.extend(point(x, y))
        self.canvas.create_polygon(
            *transformed, fill=ghost, stipple="gray25", outline=""
        )
        wave_points = []
        for x, y in ((147, 463), (153, 459), (159, 464), (165, 459),
                     (171, 464), (177, 458), (183, 462)):
            wave_points.extend(point(x, y))
        self.canvas.create_line(
            *wave_points,
            fill=ghost,
            stipple="gray50",
            width=max(1, round(2 * scale)),
            smooth=True,
        )

    def draw_crow(self, x, y, point, scale):
        self.draw_scene_shapes(self.crow_shapes(x, y), point, scale)

    def draw_graveyard_fence(self, point, scale):
        fence_color = "#0A0710"
        for top, bottom in ((716, 724), (758, 766)):
            self.canvas.create_rectangle(
                *point(0, top), *point(600, bottom),
                fill=fence_color, outline=""
            )
        for x in range(4, 600, 32):
            points = [
                (x, 798), (x, 700), (x + 5, 686),
                (x + 10, 700), (x + 10, 798),
            ]
            transformed = []
            for px, py in points:
                transformed.extend(point(px, py))
            self.canvas.create_polygon(
                *transformed, fill=fence_color, outline=""
            )

    def draw_pumpkin(self, x, y, scale, sx, sy, accent):
        px, py = x * sx, y * sy
        rx, ry = 25 * scale, 16 * scale
        self.canvas.create_oval(
            px - rx, py - ry, px + rx, py + ry,
            fill=accent, outline="#1A0B12", width=max(1, round(scale))
        )
        for offset in (-11, 0, 11):
            self.canvas.create_arc(
                px + (offset - 12) * scale,
                py - ry,
                px + (offset + 12) * scale,
                py + ry,
                start=70,
                extent=220,
                style="arc",
                outline="#9E3D13",
                width=max(1, round(2 * scale)),
            )
        self.canvas.create_polygon(
            px - 4 * scale, py - ry,
            px - 2 * scale, py - 25 * scale,
            px + 5 * scale, py - 25 * scale,
            px + 5 * scale, py - ry,
            fill="#416333", outline=""
        )

    def draw_bat(self, x, y, scale, sx, sy):
        points = [
            (x - 27, y - 10), (x - 15, y - 7), (x - 7, y - 15),
            (x, y - 8), (x + 7, y - 15), (x + 15, y - 7),
            (x + 27, y - 10), (x + 22, y + 5), (x + 10, y + 1),
            (x, y + 12), (x - 10, y + 1), (x - 22, y + 5),
        ]
        transformed = []
        for px, py in points:
            transformed.extend((px * sx, py * sy))
        self.canvas.create_polygon(*transformed, fill="#09070E", outline="")

    def svg_element(self, parent, name, attributes=None, text=None):
        element = ET.SubElement(
            parent,
            "{%s}%s" % (SVG_NS, name),
            attributes or {},
        )
        if text is not None:
            element.text = text
        return element

    def build_svg(self):
        theme_name = self.values["Theme"].get()
        theme = THEMES.get(theme_name, THEMES["Midnight Moon"])
        root = ET.Element(
            "{%s}svg" % SVG_NS,
            {
                "width": "100%",
                "height": "100%",
                "viewBox": "0 0 600 800",
                "preserveAspectRatio": "xMidYMid meet",
                "style": "display:block;margin:auto",
            },
        )
        defs = self.svg_element(root, "defs")
        gradient = self.svg_element(
            defs,
            "linearGradient",
            {"id": "sky", "x1": "0", "y1": "0", "x2": "0", "y2": "1"},
        )
        self.svg_element(gradient, "stop", {"offset": "0%", "stop-color": theme["top"]})
        self.svg_element(
            gradient, "stop", {"offset": "100%", "stop-color": theme["bottom"]}
        )
        moon_gradient = self.svg_element(
            defs,
            "radialGradient",
            {"id": "moonGlow", "cx": "50%", "cy": "50%", "r": "50%"},
        )
        self.svg_element(
            moon_gradient,
            "stop",
            {"offset": "0%", "stop-color": theme["moon"], "stop-opacity": "0.95"},
        )
        self.svg_element(
            moon_gradient,
            "stop",
            {"offset": "100%", "stop-color": theme["glow"], "stop-opacity": "0"},
        )

        self.svg_element(
            root, "rect", {"width": "600", "height": "800", "fill": "url(#sky)"}
        )

        def svg_polygon(points, fill):
            self.svg_element(
                root,
                "polygon",
                {
                    "points": " ".join("%s,%s" % pair for pair in points),
                    "fill": fill,
                },
            )

        self.svg_element(
            root, "circle",
            {"cx": "457", "cy": "150", "r": "73", "fill": "url(#moonGlow)"},
        )
        self.svg_element(
            root, "circle",
            {"cx": "457", "cy": "150", "r": "39", "fill": theme["moon"]},
        )
        if theme_name == "Blood Moon":
            for cx, cy, radius in (
                (440, 145, 7), (468, 135, 5), (473, 163, 8),
                (449, 172, 4), (459, 151, 3),
            ):
                self.svg_element(
                    root, "circle",
                    {"cx": str(cx), "cy": str(cy), "r": str(radius),
                     "fill": "#68101B", "stroke": "#8E2029",
                     "stroke-width": "1"},
                )

        if theme_name == "Midnight Moon":
            star_positions = (
                (75, 120), (156, 196), (305, 96), (553, 260), (360, 225),
                (48, 205), (108, 252), (195, 72), (243, 145), (278, 215),
                (332, 173), (390, 82), (520, 94), (572, 180), (87, 292),
                (215, 260), (385, 255), (133, 165), (320, 52), (555, 310),
            )
            for cx, cy in star_positions:
                if 410 < cx < 505 and 100 < cy < 200:
                    continue
                self.svg_element(
                    root, "circle",
                    {"cx": str(cx), "cy": str(cy), "r": "1.7",
                     "fill": "#E8D8FF"},
                )
            offsets = [(0, 116), (36, 112), (75, 96), (108, 72), (116, 36), (112, 0)]
            for origin_x, mirrored in ((0, False), (600, True)):
                web = self.svg_element(
                    root,
                    "g",
                    {"fill": "none", "stroke": "#D8C5E5",
                     "stroke-opacity": "0.48", "stroke-width": "1"},
                )
                for x, y in offsets:
                    end_x = origin_x + (-x if mirrored else x)
                    self.svg_element(
                        web, "path",
                        {"d": "M %s 0 L %s %s" % (origin_x, end_x, y)},
                    )
                for fraction in (0.22, 0.44, 0.66, 0.88):
                    ring_points = []
                    for x, y in offsets:
                        ring_x = origin_x + (-x if mirrored else x) * fraction
                        ring_y = y * fraction
                        ring_points.append("%s,%s" % (ring_x, ring_y))
                    ring_points.append(ring_points[0])
                    self.svg_element(
                        web, "polyline", {"points": " ".join(ring_points)}
                    )

        mountain_colors = {
            "Midnight Moon": ("#170B20", "#100817"),
            "Blood Moon": ("#310912", "#1C0710"),
            "Harvest Night": ("#422112", "#28140E"),
        }
        near_color, far_color = mountain_colors.get(
            theme_name, mountain_colors["Midnight Moon"]
        )
        self.svg_element(
            root, "polygon",
            {"points": "0,565 90,488 160,555 255,474 343,560 433,490 "
             "600,570 600,800 0,800", "fill": near_color},
        )
        self.svg_element(
            root, "polygon",
            {"points": "0,625 103,570 185,628 303,547 407,635 505,565 "
             "600,620 600,800 0,800", "fill": far_color},
        )

        if theme_name == "Midnight Moon":
            self.svg_element(
                root, "ellipse",
                {"cx": "164", "cy": "431", "rx": "16", "ry": "18",
                 "fill": "#E8E8E8", "opacity": "0.72"},
            )
            self.svg_element(
                root, "path",
                {"d": "M 145 439 H 183 V 462 L 177 458 L 171 464 L 165 459 "
                 "L 159 464 L 153 459 L 147 463 L 145 459 Z",
                 "fill": "#E8E8E8", "opacity": "0.72"},
            )
            self.svg_element(
                root, "path",
                {"d": "M 147 463 Q 153 459 159 464 T 171 464 T 183 462",
                 "fill": "none", "stroke": "#E8E8E8",
                 "stroke-opacity": "0.72", "stroke-width": "2"},
            )

        self.append_svg_scene(root, self.theme_scenery(theme_name))

        for decoration in self.decorations.values():
            x, y = decoration["x"], decoration["y"]
            if decoration["kind"] == "pumpkin":
                self.svg_element(
                    root, "ellipse",
                    {"cx": str(x), "cy": str(y), "rx": "25", "ry": "16",
                     "fill": theme["accent"], "stroke": "#1A0B12"},
                )
                for offset in (-11, 0, 11):
                    self.svg_element(
                        root, "path",
                        {"d": "M %s %s a 12 16 0 0 1 0 32" % (x + offset, y - 16),
                         "fill": "none", "stroke": "#9E3D13", "stroke-width": "2"},
                    )
                svg_polygon(
                    [(x - 4, y - 16), (x - 2, y - 25), (x + 5, y - 25), (x + 5, y - 16)],
                    "#416333",
                )
            elif theme_name == "Blood Moon":
                self.svg_element(
                    root, "path",
                    {"d": "M %s %s V %s" % (x, y - 18, y - 5),
                     "stroke": "#6E2832", "stroke-width": "1"},
                )
                self.svg_element(
                    root, "circle",
                    {"cx": str(x), "cy": str(y), "r": "5",
                     "fill": "#181016", "stroke": "#A13A46"},
                )
                for dx, dy in ((-9, -5), (9, -5), (-9, 5), (9, 5)):
                    self.svg_element(
                        root, "line",
                        {"x1": str(x), "y1": str(y),
                         "x2": str(x + dx), "y2": str(y + dy),
                         "stroke": "#181016", "stroke-width": "1"},
                    )
            elif theme_name == "Harvest Night":
                self.append_svg_scene(root, self.crow_perch_shapes(x, y))
                self.append_svg_scene(root, self.crow_shapes(x, y))
            else:
                svg_polygon(
                    [(x - 27, y - 10), (x - 15, y - 7), (x - 7, y - 15),
                     (x, y - 8), (x + 7, y - 15), (x + 15, y - 7),
                     (x + 27, y - 10), (x + 22, y + 5), (x + 10, y + 1),
                     (x, y + 12), (x - 10, y + 1), (x - 22, y + 5)],
                    "#09070E",
                )

        def svg_text(value, x, y, size, color, family="Segoe UI", weight="normal"):
            self.svg_element(
                root,
                "text",
                {
                    "x": str(x),
                    "y": str(y),
                    "text-anchor": "middle",
                    "font-family": family,
                    "font-size": str(size),
                    "font-weight": weight,
                    "fill": color,
                },
                value,
            )

        svg_text("YOU ARE CORDIALLY INVITED", 300, 79, 13, theme["accent"], weight="bold")
        event_title = (self.values["Event Title"].get().strip() or "KIROWEEN").upper()
        svg_text(
            event_title,
            300,
            296,
            self.event_title_font_size(event_title),
            theme["moon"],
            "Georgia",
            "bold",
        )
        svg_text("A NIGHT OF HAUNTS & DELIGHTS", 300, 330, 12, TEXT, weight="bold")
        svg_text("IN HONOR OF", 300, 714, 10, theme["accent"], weight="bold")
        svg_text(
            self.values["Guest Name"].get().strip() or "Your Guest",
            300, 747, 23, TEXT, "Georgia", "bold"
        )
        date_time = "  •  ".join(
            value for value in (
                self.values["Date"].get().strip(),
                self.values["Time"].get().strip(),
            ) if value
        ) or "October 31  •  7:00 PM"
        svg_text(date_time, 300, 774, 13, TEXT)
        svg_text(
            self.values["Location"].get().strip() or "The Old Manor",
            300, 794, 11, "#C9B6D7"
        )
        return ET.tostring(root, encoding="unicode", xml_declaration=True)

    def export_svg(self):
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save your Kiroween invitation",
            defaultextension=".svg",
            initialfile="kiroween-invitation.svg",
            filetypes=(("SVG files", "*.svg"),),
        )
        if not path:
            return
        try:
            Path(path).write_text(self.build_svg(), encoding="utf-8")
        except OSError as error:
            messagebox.showerror(
                "Could not save invitation",
                "The SVG could not be saved:\n%s" % error,
                parent=self.root,
            )
            return
        messagebox.showinfo(
            "Invitation saved",
            "Your Kiroween invitation was saved as an SVG.",
            parent=self.root,
        )


def main():
    root = tk.Tk()
    KiroweenInvitationGenerator(root)
    root.mainloop()


if __name__ == "__main__":
    main()