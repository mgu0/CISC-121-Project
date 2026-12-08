import random
import tkinter as tk
from tkinter import filedialog, ttk

from PIL import Image, ImageEnhance, ImageTk

from searches import SEARCH_NAMES, run_search
from sorts import SORT_NAMES, run_sort

IMG_W, IMG_H = 860, 440
COMPARE_COLOR = "#ffd23c"
SWAP_COLOR = "#ff5050"
FOUND_COLOR = "#50dc78"
START_ORDERS = ["Random", "Reversed", "Nearly sorted"]


# scale the image to fit the display area without stretching it
def fit_to_area(image):
    scale = min(IMG_W / image.width, IMG_H / image.height)
    return image.resize((int(image.width * scale), int(image.height * scale)), Image.LANCZOS)


class App:
    def __init__(self, root):
        self.root = root
        root.title("Image Sorting and Searching Visualiser")
        # breeze theme from github
        root.tk.call("source", "theme/breeze/breeze.tcl")
        ttk.Style().theme_use("Breeze")
        # default picture
        self.image = Image.open("default.jpg").convert("RGB")
        self.message = ""

        # sorting and searching tabs
        self.tabs = ttk.Notebook(root)
        sort_tab = ttk.Frame(self.tabs, padding=8)
        search_tab = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(sort_tab, text="Sorting")
        self.tabs.add(search_tab, text="Searching")
        self.tabs.pack(fill="x", padx=10, pady=(10, 0))

        # dropdowns in the sorting tab
        self.sort_algo = ttk.Combobox(sort_tab, values=SORT_NAMES, state="readonly", width=12)
        self.sort_algo.current(0)
        self.start_order = ttk.Combobox(sort_tab, values=START_ORDERS, state="readonly", width=14)
        self.start_order.current(0)
        ttk.Label(sort_tab, text="Algorithm:").pack(side="left")
        self.sort_algo.pack(side="left", padx=(4, 16))
        ttk.Label(sort_tab, text="Start:").pack(side="left")
        self.start_order.pack(side="left", padx=4)

        # dropdown in the searching tab
        self.search_algo = ttk.Combobox(search_tab, values=SEARCH_NAMES, state="readonly", width=20)
        self.search_algo.current(0)
        ttk.Label(search_tab, text="Algorithm:").pack(side="left")
        self.search_algo.pack(side="left", padx=4)

        # picture area and counters
        self.canvas = tk.Canvas(root, width=IMG_W, height=IMG_H)
        self.canvas.pack(padx=10, pady=10)
        self.stats = ttk.Label(root)
        self.stats.pack(anchor="w", padx=10)

        # buttons
        buttons = ttk.Frame(root)
        buttons.pack(fill="x", padx=10, pady=8)
        self.play_button = ttk.Button(buttons, text="Play", command=self.toggle_play)
        self.play_button.pack(side="left")
        ttk.Button(buttons, text="Step", command=self.step_once).pack(side="left", padx=4)
        ttk.Button(buttons, text="Shuffle", command=self.shuffle).pack(side="left")
        ttk.Button(buttons, text="Upload", command=self.upload).pack(side="right")

        # sliders each with a label above it showing its value
        sliders = ttk.Frame(root)
        sliders.pack(fill="x", padx=10, pady=(0, 10))

        slices_box = ttk.Frame(sliders)
        slices_box.pack(side="left")
        self.slices_label = ttk.Label(slices_box, text="Slices: 60")
        self.slices_label.pack(anchor="w")
        self.slices = ttk.Scale(slices_box, from_=5, to=300, length=400, command=self.on_slices_moved)
        self.slices.set(60)
        self.slices.pack()

        speed_box = ttk.Frame(sliders)
        speed_box.pack(side="right")
        self.speed_label = ttk.Label(speed_box, text="Speed: 5")
        self.speed_label.pack(anchor="w")
        self.speed = ttk.Scale(speed_box, from_=1, to=200, length=400, command=self.on_speed_moved)
        self.speed.set(5)
        self.speed.pack()

        self.build_slices()

        # what happens when the user changes something
        self.slices.bind("<ButtonRelease-1>", self.on_slices_changed)
        self.sort_algo.bind("<<ComboboxSelected>>", self.on_algorithm_changed)
        self.search_algo.bind("<<ComboboxSelected>>", self.on_algorithm_changed)
        self.start_order.bind("<<ComboboxSelected>>", self.on_start_changed)
        self.tabs.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        self.canvas.bind("<Button-1>", self.choose_target)
        self.tick()

    def on_slices_changed(self, event):
        self.build_slices()

    def on_algorithm_changed(self, event):
        self.reset_run()

    def on_start_changed(self, event):
        self.shuffle()

    # switching tabs keeps the picture
    def on_tab_changed(self, event):
        self.target = None
        self.message = ""
        self.reset_run()

    # update the slider labels as they move
    def on_slices_moved(self, value):
        self.slices_label.config(text=f"Slices: {round(float(value))}")

    def on_speed_moved(self, value):
        self.speed_label.config(text=f"Speed: {round(float(value))}")

    # cut the picture into vertical strips and shuffle them
    def build_slices(self):
        picture = fit_to_area(self.image)
        n = round(self.slices.get())
        # a very narrow picture can't have more slices than pixels
        if n > picture.width:
            n = picture.width
        self.slice_w = picture.width // n
        self.slice_h = picture.height
        self.strips = []
        # darker copies for slices the search has ruled out
        self.dark_strips = []
        for i in range(n):
            strip = picture.crop((i * self.slice_w, 0, (i + 1) * self.slice_w, self.slice_h))
            self.strips.append(ImageTk.PhotoImage(strip))
            self.dark_strips.append(ImageTk.PhotoImage(ImageEnhance.Brightness(strip).enhance(0.35)))
        self.origin = ((IMG_W - self.slice_w * n) // 2, (IMG_H - self.slice_h) // 2)
        self.shuffle()

    # put the strips in the starting order chosen in the dropdown
    def shuffle(self):
        n = len(self.strips)
        mode = self.start_order.get()
        self.order = list(range(n))
        if mode == "Random":
            random.shuffle(self.order)
        elif mode == "Reversed":
            self.order.reverse()
        else:
            # nearly sorted swaps a few strips with nearby ones
            for count in range(max(n // 15, 1)):
                i = random.randrange(n - 1)
                j = min(i + random.randint(1, 3), n - 1)
                self.order[i], self.order[j] = self.order[j], self.order[i]
        # strip to search for
        self.target = None
        self.reset_run()

    # forget the current run but keep the strips where they are
    def reset_run(self):
        # binary and interpolation search need sorted strips so show them sorted
        if self.algorithm() == "Binary search" or self.algorithm() == "Interpolation search":
            self.order.sort()
        self.steps = None
        self.search_range = None
        self.result = ""
        self.running = False
        self.done = False
        self.highlight = None
        self.comparisons = 0
        self.swaps = 0
        self.play_button.config(text="Play")
        self.draw()

    def load_image(self, path):
        try:
            self.image = Image.open(path).convert("RGB")
            self.message = ""
        except OSError as err:
            self.message = f"Could not open that file: {err}"
            self.draw()
            return
        self.build_slices()

    # true when the searching tab is open
    def is_search(self):
        return self.tabs.index("current") == 1

    # name of the algorithm picked in the open tab
    def algorithm(self):
        if self.is_search():
            return self.search_algo.get()
        else:
            return self.sort_algo.get()

    def toggle_play(self):
        if self.done:
            if self.is_search():
                self.reset_run()
            else:
                self.shuffle()
        self.running = not self.running
        if self.running:
            self.play_button.config(text="Pause")
        else:
            self.play_button.config(text="Play")

    def step_once(self):
        self.running = False
        self.play_button.config(text="Play")
        self.advance()
        self.draw()

    # in the searching tab clicking a strip makes it the target
    def choose_target(self, event):
        x0, y0 = self.origin
        p = (event.x - x0) // self.slice_w
        inside_x = p >= 0 and p < len(self.order)
        inside_y = event.y >= y0 and event.y < y0 + self.slice_h
        if self.is_search() and inside_x and inside_y:
            self.target = self.order[p]
            self.message = f"Searching for slice #{self.target}"
            self.reset_run()

    def upload(self):
        path = filedialog.askopenfilename(
            title="Choose an image",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif *.webp")],
        )
        if path:
            self.load_image(path)

    # play the next recorded step of the sort or search on the picture
    def advance(self):
        if self.done:
            return
        name = self.algorithm()
        if self.steps is None:
            if self.is_search():
                # nothing to search for until a strip is clicked
                if self.target is None:
                    self.running = False
                    self.play_button.config(text="Play")
                    return
                self.steps = run_search(name, self.order, self.target)
            else:
                # sort a copy all at once and keep the list of steps it took
                self.steps = run_sort(name, list(self.order))
            self.step_index = 0
        if self.step_index == len(self.steps):
            self.finish()
            return
        kind, i, j = self.steps[self.step_index]
        self.step_index += 1
        if kind == "check":
            self.comparisons += 1
            self.search_range = j
            kind = "compare"
            j = None
        elif kind == "found":
            self.result = "Found!"
        elif kind == "compare":
            self.comparisons += 1
        elif kind == "swap":
            self.order[i], self.order[j] = self.order[j], self.order[i]
            self.swaps += 1
        else:
            # write step puts strip j at position i
            self.order[i] = j
            self.swaps += 1
            j = None
        self.highlight = (kind, i, j)

    def finish(self):
        self.done = True
        self.running = False
        self.play_button.config(text="Play")
        if not self.is_search():
            self.highlight = None
            self.result = "Sorted!"

    # draw a coloured box around the strip at position p
    def outline(self, p, color, width):
        x = self.origin[0] + p * self.slice_w
        y = self.origin[1]
        self.canvas.create_rectangle(x, y, x + self.slice_w, y + self.slice_h, outline=color, width=width)

    def draw(self):
        c = self.canvas
        c.delete("all")
        x0, y0 = self.origin

        # strips darkened if the search has ruled them out
        for p in range(len(self.order)):
            strip_id = self.order[p]
            dark = False
            if self.is_search() and self.search_range is not None:
                low, high = self.search_range
                if p < low or p > high:
                    dark = True
            if dark:
                image = self.dark_strips[strip_id]
            else:
                image = self.strips[strip_id]
            c.create_image(x0 + p * self.slice_w, y0, image=image, anchor="nw")

        # green box on the strip being searched for
        if self.is_search() and self.target is not None:
            self.outline(self.order.index(self.target), FOUND_COLOR, 3)

        # boxes on the strips the last step touched
        if self.highlight:
            kind, i, j = self.highlight
            if kind == "compare":
                color = COMPARE_COLOR
            elif kind == "found":
                color = FOUND_COLOR
            else:
                color = SWAP_COLOR
            self.outline(i, color, 2)
            if j is not None:
                self.outline(j, color, 2)

        # result banner when finished
        if self.done:
            text = c.create_text(IMG_W // 2, IMG_H // 2, text=self.result, fill="white", font=("Helvetica", 32, "bold"))
            background = c.create_rectangle(c.bbox(text), fill="black")
            c.tag_lower(background, text)

        self.stats.config(text=f"Comparisons: {self.comparisons}    Swaps/writes: {self.swaps}    {self.message}")

    # plays the animation while play is on
    def tick(self):
        if self.running:
            for step in range(round(self.speed.get())):
                self.advance()
            self.draw()
        self.root.after(16, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
