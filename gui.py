import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import threading
import time
import math

# Matplotlib configuration for Tkinter embedding
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# Game imports
from engine import OthelloEngine, BLACK, WHITE, EMPTY, BOARD_SIZE
from heuristic import HeuristicEvaluator, POSITION_WEIGHTS
from agents import create_agent, MoveResult


# Premium Glassmorphism Color Palette
COLORS = {
    'bg_primary': '#0f0f1e',      # Deep dark blue main background
    'bg_secondary': '#16162a',    # Slightly lighter blue panel background
    'bg_card': '#1f1f3a',         # Lighter cards/sections
    'accent_purple': '#6c5ce7',    # Vibrant purple accent (Black player)
    'accent_cyan': '#00cec9',      # Vibrant cyan accent (White player)
    'accent_gold': '#fdcb6e',      # Gold for highlight / thinking
    'text': '#f1f2f6',             # Off-white main text
    'text_muted': '#a4b0be',       # Gray muted text
    'board': '#0b6635',            # Dark forest green board
    'board_line': '#074825',       # Grid lines
    'piece_black': '#0b0b14',      # Deep black piece color
    'piece_white': '#f5f6fa',      # Bright white piece color
    'valid_move': '#ffffff',       # White indicator for moves
    'border': '#2d2d4d',           # Frame borders
}

class ScrollableFrame(ttk.Frame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        
        self.canvas = tk.Canvas(self, bg=COLORS['bg_primary'], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Adjust canvas window width to match canvas width on resize
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        
        # Bind mousewheel for scrolling
        self.bind_mousewheel(self.canvas)
        self.bind_mousewheel(self.scrollable_frame)
        
    def _on_canvas_configure(self, event):
        # Update the width of the inner frame to match the canvas
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        
    def bind_mousewheel(self, widget):
        def _on_mousewheel(event):
            if event.num == 5 or event.delta < 0:
                self.canvas.yview_scroll(1, "units")
            elif event.num == 4 or event.delta > 0:
                self.canvas.yview_scroll(-1, "units")
        
        widget.bind("<MouseWheel>", _on_mousewheel)
        widget.bind("<Button-4>", _on_mousewheel)
        widget.bind("<Button-5>", _on_mousewheel)
        
        # Recursively bind to all children
        for child in widget.winfo_children():
            self.bind_mousewheel(child)
            
    def update_scroll_bindings(self):
        self.bind_mousewheel(self.scrollable_frame)


class BoardCanvas(tk.Canvas):
    def __init__(self, parent, on_cell_click=None, cell_size=60, piece_radius=24):
        self.cell_size = cell_size
        self.board_size = cell_size * 8
        self.piece_radius = piece_radius
        super().__init__(parent, width=self.board_size, height=self.board_size,
                         bg=COLORS['board'], highlightthickness=1, highlightbackground=COLORS['border'])
        self.on_cell_click = on_cell_click
        self.bind('<Button-1>', self._handle_click)

    def draw_board(self, engine, valid_moves=None, show_heatmap=False, heuristic=None, last_move=None):
        self.delete('all')

        # 1. Draw Grid Lines
        for i in range(9):
            pos = i * self.cell_size
            self.create_line(pos, 0, pos, self.board_size, fill=COLORS['board_line'], width=2)
            self.create_line(0, pos, self.board_size, pos, fill=COLORS['board_line'], width=2)

        # 2. Draw Heatmap (if enabled)
        if show_heatmap and not engine.game_over:
            self._draw_heatmap(engine, heuristic)

        # 3. Draw Valid Moves (small dots)
        if valid_moves and not engine.game_over:
            for r, c, _ in valid_moves:
                cx = c * self.cell_size + self.cell_size // 2
                cy = r * self.cell_size + self.cell_size // 2
                # White translucent dot
                self.create_oval(cx - 6, cy - 6, cx + 6, cy + 6,
                                 fill=COLORS['valid_move'], outline='', tags='valid_dot')

        # 4. Highlight Last Move
        if last_move:
            r, c = last_move
            if 0 <= r < 8 and 0 <= c < 8:
                x1 = c * self.cell_size + 2
                y1 = r * self.cell_size + 2
                x2 = x1 + self.cell_size - 4
                y2 = y1 + self.cell_size - 4
                self.create_rectangle(x1, y1, x2, y2, outline=COLORS['accent_gold'], width=2.5)

        # 5. Draw Pieces
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                val = engine.board[r][c]
                if val != EMPTY:
                    self._draw_piece(r, c, val)

    def _draw_piece(self, row, col, player, radius=None, tags=None):
        if radius is None:
            radius = self.piece_radius
        cx = col * self.cell_size + self.cell_size // 2
        cy = row * self.cell_size + self.cell_size // 2
        r = radius

        piece_tag = tags or f'piece_{row}_{col}'

        if player == BLACK:
            # Outer boundary glow
            self.create_oval(cx - r, cy - r, cx + r, cy + r,
                             fill=COLORS['piece_black'], outline=COLORS['accent_purple'], width=2, tags=piece_tag)
            # Internal highlight (3D shine effect)
            if r > 8:
                self.create_oval(cx - r + 6, cy - r + 5, cx - r + 14, cy - r + 13,
                                 fill='#2c2c44', outline='', tags=piece_tag)
        else:
            # Outer boundary glow
            self.create_oval(cx - r, cy - r, cx + r, cy + r,
                             fill=COLORS['piece_white'], outline=COLORS['accent_cyan'], width=2, tags=piece_tag)
            # Internal highlight (3D shine effect)
            if r > 8:
                self.create_oval(cx - r + 6, cy - r + 5, cx - r + 14, cy - r + 13,
                                 fill='#ffffff', outline='', tags=piece_tag)

    def _draw_heatmap(self, engine, heuristic):
        player = engine.current_player
        valid_moves = engine.get_valid_moves(player)
        if len(valid_moves) == 0:
            return

        scores = []
        for r, c, _ in valid_moves:
            clone = engine.clone()
            clone.make_move(r, c, player)
            score = heuristic.evaluate(clone, player)
            scores.append((r, c, score))

        min_score = min(s[2] for s in scores)
        max_score = max(s[2] for s in scores)
        score_range = max_score - min_score
        if score_range == 0:
            score_range = 1.0

        for r, c, score in scores:
            normalized = (score - min_score) / score_range
            # Interpolate color: Cyan (Cold/low score) -> Purple/Magenta (Hot/high score)
            # Blue-cyan: #3498db (52, 152, 219) to Red-pink: #e74c3c (231, 76, 60)
            red = int(52 + (231 - 52) * normalized)
            green = int(152 + (76 - 152) * normalized)
            blue = int(219 + (60 - 219) * normalized)
            color_hex = f'#{red:02x}{green:02x}{blue:02x}'

            x1 = c * self.cell_size + 3
            y1 = r * self.cell_size + 3
            x2 = x1 + self.cell_size - 6
            y2 = y1 + self.cell_size - 6

            # Translucent background representation using rectangle outline + stipple/color
            self.create_rectangle(x1, y1, x2, y2, fill=color_hex, outline=COLORS['accent_gold'], width=1)
            # Display score text
            cx = c * self.cell_size + self.cell_size // 2
            cy = r * self.cell_size + self.cell_size // 2
            self.create_text(cx, cy, text=f"{int(score)}", fill='#ffffff', font=('Segoe UI', 10, 'bold'))

    def animate_flip(self, flipped_cells, new_player, engine, callback):
        """2D Scale animation for pieces lật: 24 -> 4 -> 24"""
        if not flipped_cells:
            callback()
            return

        old_player = engine.get_opponent(new_player)
        
        # We perform animation frames:
        # Frame 1: scale down old piece
        # Frame 2: scale down to minimal size
        # Frame 3: scale up in new color
        # Frame 4: scale up to normal size in new color
        
        def step1():
            for r, c in flipped_cells:
                self.delete(f'piece_{r}_{c}')
                self._draw_piece(r, c, old_player, radius=14, tags=f'flip_{r}_{c}')
            self.after(60, step2)

        def step2():
            for r, c in flipped_cells:
                self.delete(f'flip_{r}_{c}')
                self._draw_piece(r, c, old_player, radius=4, tags=f'flip_{r}_{c}')
            self.after(60, step3)

        def step3():
            for r, c in flipped_cells:
                self.delete(f'flip_{r}_{c}')
                self._draw_piece(r, c, new_player, radius=14, tags=f'flip_{r}_{c}')
            self.after(60, step4)

        def step4():
            for r, c in flipped_cells:
                self.delete(f'flip_{r}_{c}')
                # Redraw normal piece with normal tag
                self._draw_piece(r, c, new_player, radius=self.piece_radius)
            callback()

        step1()

    def _handle_click(self, event):
        col = event.x // self.cell_size
        row = event.y // self.cell_size
        if 0 <= row < 8 and 0 <= col < 8 and self.on_cell_click:
            self.on_cell_click(row, col)


class OthelloApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Othello AI Laboratory")
        self.root.geometry("1200x800")  # Resizable premium view
        self.root.configure(bg=COLORS['bg_primary'])

        # Enforce high-contrast dark styles for the Combobox dropdown listbox popups
        self.root.option_add('*TCombobox*Listbox.background', COLORS['bg_secondary'])
        self.root.option_add('*TCombobox*Listbox.foreground', COLORS['text'])
        self.root.option_add('*TCombobox*Listbox.selectBackground', COLORS['accent_purple'])
        self.root.option_add('*TCombobox*Listbox.selectForeground', '#ffffff')
        self.root.option_add('*TCombobox*Listbox.font', ('Segoe UI', 10))

        # State initialization
        self.engine = OthelloEngine()
        self.heuristic = HeuristicEvaluator()


        # GUI State variables
        self.game_mode = tk.StringVar(value="Người vs AI (Black vs White)")
        self.ai1_algo = tk.StringVar(value="A* Search")
        self.ai2_algo = tk.StringVar(value="Greedy")
        self.search_depth = tk.IntVar(value=3)
        self.show_heatmap = tk.BooleanVar(value=False)
        self.is_autoplaying = False
        self.is_ai_thinking = False
        
        # History lists for graphing
        self.nodes_history = []
        self.time_history = []
        self.move_number = 0

        self.setup_theme()
        self.create_widgets()
        self.reset_game()

    def setup_theme(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure frames and elements
        style.configure('.', background=COLORS['bg_primary'], foreground=COLORS['text'])
        style.configure('TFrame', background=COLORS['bg_primary'])
        style.configure('TLabel', background=COLORS['bg_primary'], foreground=COLORS['text'], font=('Segoe UI', 10))
        style.configure('Title.TLabel', font=('Segoe UI', 14, 'bold'))
        style.configure('MetricVal.TLabel', font=('Segoe UI', 16, 'bold'), foreground=COLORS['accent_cyan'])
        style.configure('MetricLbl.TLabel', font=('Segoe UI', 9), foreground=COLORS['text_muted'])
        
        # Buttons
        style.configure('TButton', background=COLORS['bg_card'], foreground=COLORS['text'],
                        font=('Segoe UI', 10, 'bold'), borderwidth=1, bordercolor=COLORS['border'], relief='flat')
        style.map('TButton',
                  background=[('active', COLORS['accent_purple']), ('pressed', COLORS['accent_purple'])],
                  foreground=[('active', '#ffffff')])
        
        style.configure('Accent.TButton', background=COLORS['accent_purple'], foreground='#ffffff')
        style.map('Accent.TButton',
                  background=[('active', '#5b4bc4'), ('pressed', '#4939b3')])

        # Notebook (Tabs)
        style.configure('TNotebook', background=COLORS['bg_primary'], borderwidth=0)
        style.configure('TNotebook.Tab', background=COLORS['bg_secondary'], foreground=COLORS['text_muted'],
                        padding=[12, 6], font=('Segoe UI', 10, 'bold'), borderwidth=0)
        style.map('TNotebook.Tab',
                  background=[('selected', COLORS['bg_primary'])],
                  foreground=[('selected', COLORS['text'])])

        # Combobox styling with state mapping to ensure high contrast in all states (active, readonly, disabled, etc.)
        style.configure('TCombobox', fieldbackground=COLORS['bg_secondary'], background=COLORS['bg_secondary'],
                        foreground=COLORS['text'], arrowcolor=COLORS['text'])
        style.map('TCombobox',
                  fieldbackground=[
                      ('readonly', COLORS['bg_secondary']),
                      ('disabled', COLORS['bg_primary']),
                      ('active', COLORS['bg_secondary']),
                      ('focus', COLORS['bg_secondary'])
                  ],
                  foreground=[
                      ('readonly', COLORS['text']),
                      ('disabled', COLORS['text_muted']),
                      ('active', COLORS['text']),
                      ('focus', COLORS['text'])
                  ],
                  background=[
                      ('readonly', COLORS['bg_secondary']),
                      ('active', COLORS['accent_purple'])
                  ],
                  arrowcolor=[
                      ('readonly', COLORS['text']),
                      ('disabled', COLORS['text_muted']),
                      ('active', '#ffffff')
                  ])

        # Scrollbar styling to make it premium and highly visible
        style.configure('TScrollbar',
                        background=COLORS['bg_card'],
                        troughcolor=COLORS['bg_secondary'],
                        bordercolor=COLORS['border'],
                        arrowcolor=COLORS['text_muted'],
                        lightcolor=COLORS['bg_card'],
                        darkcolor=COLORS['bg_card'],
                        gripcount=0)
        style.map('TScrollbar',
                  background=[('active', COLORS['accent_purple']), ('pressed', COLORS['accent_purple'])],
                  arrowcolor=[('active', '#ffffff')])

        # Scale/Slider styling for premium dark mode
        style.configure('TScale',
                        background=COLORS['bg_primary'],
                        troughcolor=COLORS['bg_secondary'],
                        sliderthickness=15,
                        sliderlength=25,
                        lightcolor=COLORS['border'],
                        darkcolor=COLORS['border'],
                        bordercolor=COLORS['border'])
        style.map('TScale',
                  background=[('active', COLORS['accent_purple'])])

        # Checkbutton styling for cohesive premium look
        style.configure('TCheckbutton',
                        background=COLORS['bg_primary'],
                        foreground=COLORS['text'],
                        indicatorbackground=COLORS['bg_secondary'],
                        indicatorforeground=COLORS['accent_cyan'],
                        focuscolor='')
        style.map('TCheckbutton',
                  background=[('active', COLORS['bg_primary'])],
                  indicatorbackground=[('active', COLORS['bg_card']), ('selected', COLORS['bg_secondary'])],
                  indicatorforeground=[('active', COLORS['accent_cyan'])])

    def create_widgets(self):
        # Top Title Bar
        header = ttk.Frame(self.root, padding=(15, 10))
        header.pack(fill='x')
        title_lbl = ttk.Label(header, text="OTHELLO AI LABORATORY", font=('Segoe UI', 18, 'bold'), foreground=COLORS['accent_cyan'])
        title_lbl.pack(side='left')
        
        subtitle_lbl = ttk.Label(header, text="Môn học: Trí tuệ Nhân tạo", font=('Segoe UI', 10, 'italic'), foreground=COLORS['text_muted'])
        subtitle_lbl.pack(side='left', padx=15, pady=(5, 0))

        # Main content frame (no tabs - single page)
        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Setup game UI
        self.setup_game_tab()

    # =========================================================================
    # TAB 1: GAME MODE SETUP & LOGIC
    # =========================================================================
    def setup_game_tab(self):
        # Grid layout: Left Configuration, Center Board, Right Stats
        self.main_frame.columnconfigure(0, weight=1)  # config panel
        self.main_frame.columnconfigure(1, weight=2)  # center board
        self.main_frame.columnconfigure(2, weight=1)  # right metrics + charts
        self.main_frame.rowconfigure(0, weight=1)

        # --- LEFT PANEL: CONFIGURATION ---
        self.left_panel_container = ScrollableFrame(self.main_frame)
        self.left_panel_container.grid(row=0, column=0, sticky='nsew', padx=5)
        left_panel = self.left_panel_container.scrollable_frame

        # Game Setup Section
        setup_lbl = ttk.Label(left_panel, text="Cấu Hình Trò Chơi", style="Title.TLabel")
        setup_lbl.pack(anchor='w', pady=(0, 10))

        # Game Mode Selection
        ttk.Label(left_panel, text="Chế độ chơi:").pack(anchor='w', pady=(5, 2))
        self.mode_combo = ttk.Combobox(left_panel, textvariable=self.game_mode, state="readonly",
                                       values=["Người vs AI (Black vs White)", "AI vs AI"])
        self.mode_combo.pack(fill='x', pady=(0, 10))
        self.mode_combo.bind("<<ComboboxSelected>>", self.on_game_mode_change)

        # AI 1 (Black/Current) Agent Selection
        self.ai1_label = ttk.Label(left_panel, text="Thuật toán AI (Trắng):")
        self.ai1_label.pack(anchor='w', pady=(5, 2))
        self.ai1_combo = ttk.Combobox(left_panel, textvariable=self.ai1_algo, state="readonly",
                                       values=["A* Search", "UCS", "DFS", "BFS", "Greedy", "Random"])
        self.ai1_combo.pack(fill='x', pady=(0, 10))

        # AI 2 (Black) Agent Selection (visible only in AI vs AI)
        self.ai2_label = ttk.Label(left_panel, text="Thuật toán AI 2 (Đen):")
        self.ai2_combo = ttk.Combobox(left_panel, textvariable=self.ai2_algo, state="readonly",
                                       values=["A* Search", "UCS", "DFS", "BFS", "Greedy", "Random"])

        # Depth Slider
        self.depth_label_text = tk.StringVar(value="Độ sâu tìm kiếm AI: 3")
        self.depth_label = ttk.Label(left_panel, textvariable=self.depth_label_text)
        self.depth_label.pack(anchor='w', pady=(5, 2))
        self.depth_scale = ttk.Scale(left_panel, from_=1, to=7, orient='horizontal', variable=self.search_depth,
                                     command=self.on_depth_slide)
        self.depth_scale.pack(fill='x', pady=(0, 10))

        # Heuristic Weights
        ttk.Label(left_panel, text="Trọng số Heuristic (BFS/DFS/UCS/A*):", font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(10, 5))

        self.w_coin = tk.IntVar(value=25)
        self.w_corner = tk.IntVar(value=50)
        self.w_mobility = tk.IntVar(value=15)
        self.w_stability = tk.IntVar(value=10)

        self.create_weight_slider(left_panel, "Coin Parity (Quân số):", self.w_coin)
        self.create_weight_slider(left_panel, "Corner Occupancy (Chiếm góc):", self.w_corner)
        self.create_weight_slider(left_panel, "Mobility (Sự cơ động):", self.w_mobility)
        self.create_weight_slider(left_panel, "Stability (Tính ổn định):", self.w_stability)

        # Presets
        ttk.Label(left_panel, text="Presets Heuristic:").pack(anchor='w', pady=(10, 2))
        preset_frame = ttk.Frame(left_panel)
        preset_frame.pack(fill='x', pady=(0, 10))
        preset_frame.columnconfigure((0, 1), weight=1)

        ttk.Button(preset_frame, text="🍴 Tham lam", command=lambda: self.apply_preset(80, 10, 5, 5)).grid(row=0, column=0, padx=2, pady=2, sticky='ew')
        ttk.Button(preset_frame, text="♟️ Chiến lược", command=lambda: self.apply_preset(25, 50, 15, 10)).grid(row=0, column=1, padx=2, pady=2, sticky='ew')
        ttk.Button(preset_frame, text="🛡️ Phòng thủ", command=lambda: self.apply_preset(10, 30, 10, 50)).grid(row=1, column=0, padx=2, pady=2, sticky='ew')
        ttk.Button(preset_frame, text="⚖️ Cân bằng", command=lambda: self.apply_preset(25, 25, 25, 25)).grid(row=1, column=1, padx=2, pady=2, sticky='ew')

        # Action Buttons
        actions_lbl = ttk.Label(left_panel, text="Thao Tác", style="Title.TLabel")
        actions_lbl.pack(anchor='w', pady=(15, 5))

        # Heatmap Checkbox
        self.heatmap_cb = ttk.Checkbutton(left_panel, text="Hiện Heatmap Nước Đi", variable=self.show_heatmap, command=self.on_heatmap_toggle)
        self.heatmap_cb.pack(anchor='w', pady=5)

        self.btn_new = ttk.Button(left_panel, text="🔄 Ván mới", style="Accent.TButton", command=self.reset_game)
        self.btn_new.pack(fill='x', pady=5)

        self.btn_undo = ttk.Button(left_panel, text="↩️ Hoàn tác nước đi", command=self.undo_move)
        self.btn_undo.pack(fill='x', pady=5)

        self.btn_autoplay = ttk.Button(left_panel, text="⚔️ Bắt đầu đấu AI", command=self.toggle_autoplay)

        # Benchmark controls (visible only in AI vs AI mode)
        self.bench_separator = ttk.Label(left_panel, text="─── Benchmark Đối Đầu ───", foreground=COLORS['text_muted'], font=('Segoe UI', 9))
        self.bench_num_games = tk.IntVar(value=20)
        self.bench_num_lbl_text = tk.StringVar(value="Số trận đấu: 20")
        self.bench_num_lbl = ttk.Label(left_panel, textvariable=self.bench_num_lbl_text)
        self.bench_num_scale = ttk.Scale(left_panel, from_=5, to=50, orient='horizontal', variable=self.bench_num_games,
                                         command=lambda val: self.bench_num_lbl_text.set(f"Số trận đấu: {int(float(val))}"))
        self.btn_benchmark = ttk.Button(left_panel, text="📊 Chạy Benchmark", command=self.run_benchmark)
        self.bench_status_lbl = ttk.Label(left_panel, text="", foreground=COLORS['accent_gold'], font=('Segoe UI', 9, 'bold'))

        # --- CENTER PANEL: BOARD & TURN ---
        center_panel = ttk.Frame(self.main_frame, padding=10)
        center_panel.grid(row=0, column=1, sticky='nsew')

        # Turn & Status labels
        self.turn_lbl = tk.Label(center_panel, text="● Lượt Đen (Người)", font=('Segoe UI', 14, 'bold'),
                                 bg=COLORS['bg_primary'], fg=COLORS['accent_purple'])
        self.turn_lbl.pack(pady=5)

        self.thinking_lbl = tk.Label(center_panel, text="", font=('Segoe UI', 10),
                                     bg=COLORS['bg_primary'], fg=COLORS['accent_gold'])
        self.thinking_lbl.pack(pady=(0, 5))

        # Canvas Wrapper
        canvas_wrapper = ttk.Frame(center_panel, borderwidth=1, relief='solid')
        canvas_wrapper.pack(pady=5)
        
        self.board_canvas = BoardCanvas(canvas_wrapper, on_cell_click=self.on_cell_click)
        self.board_canvas.pack()

        # Bottom stats bar
        self.board_score_lbl = ttk.Label(center_panel, text="Đen: 2   vs   Trắng: 2", font=('Segoe UI', 12, 'bold'))
        self.board_score_lbl.pack(pady=10)

        # --- RIGHT PANEL: METRICS & GRAPHS ---
        right_panel = ttk.Frame(self.main_frame, padding=10)
        right_panel.grid(row=0, column=2, sticky='nsew', padx=5)

        metrics_lbl = ttk.Label(right_panel, text="Thông Số AI Nước Cuối", style="Title.TLabel")
        metrics_lbl.pack(anchor='w', pady=(0, 10))

        # 2x2 grid of metrics cards
        metrics_grid = ttk.Frame(right_panel)
        metrics_grid.pack(fill='x', pady=5)
        metrics_grid.columnconfigure((0, 1), weight=1)

        card_nodes = self.create_metric_card(metrics_grid, "Nodes Duyệt", "0", 0, 0)
        card_time = self.create_metric_card(metrics_grid, "Thời Gian Tính", "0ms", 0, 1)
        card_depth = self.create_metric_card(metrics_grid, "Độ Sâu Thực", "0", 1, 0)
        card_score = self.create_metric_card(metrics_grid, "Điểm Đánh Giá", "0", 1, 1)

        self.lbl_metric_nodes = card_nodes[0]
        self.lbl_metric_time = card_time[0]
        self.lbl_metric_depth = card_depth[0]
        self.lbl_metric_score = card_score[0]

        # Matplotlib charts for nodes and execution times
        # Embedded 2 charts inside right panel
        self.chart_frame = ttk.Frame(right_panel)
        self.chart_frame.pack(fill='both', expand=True, pady=10)

        # Chart 1: Nodes Expanded per move
        self.nodes_fig = Figure(figsize=(3.8, 1.8), dpi=100, facecolor=COLORS['bg_primary'])
        self.nodes_ax = self.nodes_fig.add_subplot(111)
        self.nodes_ax.set_facecolor(COLORS['bg_secondary'])
        self.nodes_ax.tick_params(colors=COLORS['text_muted'], labelsize=7)
        self.nodes_ax.set_title('Nodes Expanded per Move', color=COLORS['text_muted'], fontsize=8)
        self.nodes_fig.tight_layout()
        self.canvas_nodes_chart = FigureCanvasTkAgg(self.nodes_fig, master=self.chart_frame)
        self.canvas_nodes_chart.get_tk_widget().pack(fill='both', expand=True, pady=2)

        # Chart 2: Execution Time per move
        self.time_fig = Figure(figsize=(3.8, 1.8), dpi=100, facecolor=COLORS['bg_primary'])
        self.time_ax = self.time_fig.add_subplot(111)
        self.time_ax.set_facecolor(COLORS['bg_secondary'])
        self.time_ax.tick_params(colors=COLORS['text_muted'], labelsize=7)
        self.time_ax.set_title('Time per Move (ms)', color=COLORS['text_muted'], fontsize=8)
        self.time_fig.tight_layout()
        self.canvas_time_chart = FigureCanvasTkAgg(self.time_fig, master=self.chart_frame)
        self.canvas_time_chart.get_tk_widget().pack(fill='both', expand=True, pady=2)

        # Move history log
        ttk.Label(right_panel, text="Lịch Sử Nước Đi:").pack(anchor='w', pady=(5, 2))
        history_frame = ttk.Frame(right_panel)
        history_frame.pack(fill='x', pady=(0, 10))
        
        self.history_text = tk.Text(history_frame, height=8, width=26, bg=COLORS['bg_secondary'],
                                    fg=COLORS['text'], insertbackground=COLORS['text'], relief='flat',
                                    font=('Consolas', 9), state='disabled')
        scrollbar_history = ttk.Scrollbar(history_frame, orient='vertical', command=self.history_text.yview)
        self.history_text.configure(yscrollcommand=scrollbar_history.set)
        
        scrollbar_history.pack(side='right', fill='y')
        self.history_text.pack(side='left', fill='both', expand=True)
        self.bind_text_mousewheel(self.history_text)

    def create_weight_slider(self, parent, label, var):
        frame = ttk.Frame(parent)
        frame.pack(fill='x', pady=2)
        
        lbl_text = tk.StringVar(value=f"{label} {var.get()}")
        var.trace_add("write", lambda *args: lbl_text.set(f"{label} {var.get()}"))
        
        def update_val(val):
            val_int = int(float(val))
            var.set(val_int)
            # Update heuristic
            self.heuristic.set_weights({
                'coin_parity': self.w_coin.get(),
                'corner': self.w_corner.get(),
                'mobility': self.w_mobility.get(),
                'stability': self.w_stability.get()
            })
            if self.show_heatmap.get():
                self.board_canvas.draw_board(self.engine, self.engine.get_valid_moves(self.engine.current_player),
                                             self.show_heatmap.get(), self.heuristic, self.get_last_move_coords())

        lbl = ttk.Label(frame, textvariable=lbl_text, font=('Segoe UI', 9))
        lbl.pack(side='left')
        scale = ttk.Scale(frame, from_=0, to=100, orient='horizontal', variable=var, command=update_val)
        scale.pack(side='right', fill='x', expand=True, padx=(10, 0))

    def apply_preset(self, w_c, w_cr, w_m, w_s):
        self.w_coin.set(w_c)
        self.w_corner.set(w_cr)
        self.w_mobility.set(w_m)
        self.w_stability.set(w_s)
        self.heuristic.set_weights({
            'coin_parity': w_c,
            'corner': w_cr,
            'mobility': w_m,
            'stability': w_s
        })
        # Trigger update of widgets
        # (Tkinter triggers commands automatically if set, but we manually trigger update)
        self.root.update_idletasks()
        if self.show_heatmap.get():
            self.board_canvas.draw_board(self.engine, self.engine.get_valid_moves(self.engine.current_player),
                                         self.show_heatmap.get(), self.heuristic, self.get_last_move_coords())

    def create_metric_card(self, parent, label_txt, val_txt, row, col):
        card = tk.Frame(parent, bg=COLORS['bg_secondary'], bd=1, relief='solid', highlightthickness=0)
        card.grid(row=row, column=col, padx=4, pady=4, sticky='ew')
        
        lbl = ttk.Label(card, text=label_txt, style="MetricLbl.TLabel", background=COLORS['bg_secondary'])
        lbl.pack(pady=(5, 0), padx=8, anchor='w')
        
        val = ttk.Label(card, text=val_txt, style="MetricVal.TLabel", background=COLORS['bg_secondary'])
        val.pack(pady=(0, 5), padx=8, anchor='w')
        return val, lbl

    def on_depth_slide(self, val):
        self.depth_label_text.set(f"Độ sâu tìm kiếm AI: {int(float(val))}")

    def on_heatmap_toggle(self):
        self.board_canvas.draw_board(self.engine, self.engine.get_valid_moves(self.engine.current_player),
                                     self.show_heatmap.get(), self.heuristic, self.get_last_move_coords())

    def on_game_mode_change(self, event):
        mode = self.game_mode.get()
        if "AI vs AI" in mode:
            # show AI 2 configuration + benchmark controls
            self.ai2_label.pack(anchor='w', pady=(5, 2), before=self.depth_label if hasattr(self, 'depth_label') else None)
            self.ai2_combo.pack(fill='x', pady=(0, 10), before=self.depth_label if hasattr(self, 'depth_label') else None)
            self.btn_autoplay.pack(fill='x', pady=5)
            self.bench_separator.pack(anchor='w', pady=(15, 5))
            self.bench_num_lbl.pack(anchor='w', pady=(2, 2))
            self.bench_num_scale.pack(fill='x', pady=(0, 5))
            self.btn_benchmark.pack(fill='x', pady=5)
            self.bench_status_lbl.pack(anchor='w', pady=2)
            self.ai1_label.config(text="Thuật toán AI 1 (Trắng):")
        else:
            # hide AI 2 configuration + benchmark controls
            self.ai2_label.pack_forget()
            self.ai2_combo.pack_forget()
            self.btn_autoplay.pack_forget()
            self.bench_separator.pack_forget()
            self.bench_num_lbl.pack_forget()
            self.bench_num_scale.pack_forget()
            self.btn_benchmark.pack_forget()
            self.bench_status_lbl.pack_forget()
            self.ai1_label.config(text="Thuật toán AI (Trắng):")
            self.stop_autoplay()
        self.left_panel_container.update_scroll_bindings()
        self.reset_game()

    def get_last_move_coords(self):
        if self.engine.move_history:
            last = self.engine.move_history[-1]
            if last['row'] >= 0 and last['col'] >= 0:
                return last['row'], last['col']
        return None

    def reset_game(self):
        self.stop_autoplay()
        self.is_ai_thinking = False
        self.engine.init_game()
        self.move_number = 0
        self.nodes_history = []
        self.time_history = []
        self.lbl_metric_nodes.config(text="0")
        self.lbl_metric_time.config(text="0ms")
        self.lbl_metric_depth.config(text="0")
        self.lbl_metric_score.config(text="0")
        
        # Clear charts
        self.nodes_ax.clear()
        self.nodes_ax.set_title('Nodes Expanded per Move', color=COLORS['text_muted'], fontsize=8)
        self.canvas_nodes_chart.draw()
        self.time_ax.clear()
        self.time_ax.set_title('Time per Move (ms)', color=COLORS['text_muted'], fontsize=8)
        self.canvas_time_chart.draw()

        # Reset history text
        self.history_text.config(state='normal')
        self.history_text.delete('1.0', tk.END)
        self.history_text.insert('1.0', "Chưa có nước đi nào.\n")
        self.history_text.config(state='disabled')

        self.update_ui_state()

    def update_ui_state(self):
        score = self.engine.count_pieces()
        self.board_score_lbl.config(text=f"Đen: {score['black']}   vs   Trắng: {score['white']}")

        # Update Turn Indicator
        if self.engine.game_over:
            winner = self.engine.get_winner()
            if winner == BLACK:
                self.turn_lbl.config(text="🏆 ĐEN CHIẾN THẮNG!", fg=COLORS['accent_purple'])
            elif winner == WHITE:
                self.turn_lbl.config(text="🏆 TRẮNG CHIẾN THẮNG!", fg=COLORS['accent_cyan'])
            else:
                self.turn_lbl.config(text="🤝 GAME HOÀ!", fg=COLORS['text'])
            self.stop_autoplay()
            self.show_game_over_popup(score, winner)
        else:
            curr = self.engine.current_player
            if curr == BLACK:
                if "AI vs AI" in self.game_mode.get():
                    self.turn_lbl.config(text="● Lượt Đen (AI 2)", fg=COLORS['accent_purple'])
                else:
                    self.turn_lbl.config(text="● Lượt Đen (Người)", fg=COLORS['accent_purple'])
            else:
                self.turn_lbl.config(text="○ Lượt Trắng (AI)", fg=COLORS['accent_cyan'])

        # Draw Board
        valid_moves = self.engine.get_valid_moves(self.engine.current_player)
        self.board_canvas.draw_board(self.engine, valid_moves, self.show_heatmap.get(), self.heuristic, self.get_last_move_coords())

        # If it is AI turn, trigger it
        self.check_ai_turn()

    def check_ai_turn(self):
        if self.engine.game_over:
            return

        is_ai_vs_ai = "AI vs AI" in self.game_mode.get()
        curr = self.engine.current_player

        if curr == WHITE or (curr == BLACK and is_ai_vs_ai):
            # It's an AI's turn!
            if is_ai_vs_ai:
                if self.is_autoplaying:
                    self.trigger_ai_move()
                else:
                    self.thinking_lbl.config(text="💡 Hãy bấm 'Bắt đầu đấu AI' để chạy tự động!", fg=COLORS['accent_gold'])
            else:
                self.trigger_ai_move()

    def trigger_ai_move(self):
        if self.is_ai_thinking or self.engine.game_over:
            return

        self.is_ai_thinking = True
        self.thinking_lbl.config(text="🤔 AI đang tính toán...")

        # Disable Board click
        self.board_canvas.config(cursor="watch")

        # Determine agent configuration
        is_ai_vs_ai = "AI vs AI" in self.game_mode.get()
        curr = self.engine.current_player

        if curr == BLACK:  # AI 2 in AI vs AI mode
            algo = self.translate_algo_name(self.ai2_algo.get())
        else:  # AI 1 (White)
            algo = self.translate_algo_name(self.ai1_algo.get())

        depth = self.search_depth.get()
        heuristic_obj = self.heuristic

        # Compute in a separate thread to prevent freezing Tkinter GUI
        def ai_compute_thread():
            agent = create_agent(algo, depth=depth, heuristic=heuristic_obj)
            move_res = agent.get_move(self.engine, curr)
            self.root.after(0, lambda: self.on_ai_computation_complete(move_res))

        thread = threading.Thread(target=ai_compute_thread, daemon=True)
        thread.start()

    def translate_algo_name(self, displayName):
        if not displayName:
            return "random"
        name = displayName.lower()
        if "a*" in name or "astar" in name:
            return "astar"
        elif "ucs" in name:
            return "ucs"
        elif "dfs" in name:
            return "dfs"
        elif "bfs" in name:
            return "bfs"
        elif "greedy" in name:
            return "greedy"
        return "random"

    def bind_text_mousewheel(self, text_widget):
        def _on_mousewheel(event):
            if event.num == 5 or event.delta < 0:
                text_widget.yview_scroll(1, "units")
            elif event.num == 4 or event.delta > 0:
                text_widget.yview_scroll(-1, "units")
        text_widget.bind("<MouseWheel>", _on_mousewheel)
        text_widget.bind("<Button-4>", _on_mousewheel)
        text_widget.bind("<Button-5>", _on_mousewheel)

    def on_ai_computation_complete(self, move_res):
        self.is_ai_thinking = False
        self.thinking_lbl.config(text="")
        self.board_canvas.config(cursor="")

        if self.engine.game_over:
            return

        if not move_res:
            # AI has no valid move, pass
            self.engine.pass_turn()
            self.update_ui_state()
            return

        # Perform the move
        player = self.engine.current_player
        flips = self.engine.make_move(move_res.row, move_res.col, player)
        self.move_number += 1

        # Record metrics
        stats = move_res.stats
        self.lbl_metric_nodes.config(text=f"{stats.get('nodesExpanded', 0):,}")
        self.lbl_metric_time.config(text=f"{stats.get('executionTime', 0.0):.1f}ms")
        self.lbl_metric_depth.config(text=f"{stats.get('searchDepth', 0)}")
        self.lbl_metric_score.config(text=f"{stats.get('bestScore', 0.0):.1f}")

        # Update graphs
        self.nodes_history.append((self.move_number, stats.get('nodesExpanded', 1)))
        self.time_history.append((self.move_number, stats.get('executionTime', 0.0)))
        self.update_graphs()

        # Update history with stats
        if self.engine.move_history:
            self.engine.move_history[-1]['stats'] = stats

        # Update history view
        self.append_history_text(self.move_number, player, move_res.row, move_res.col, stats)

        # Trigger Flip Animation, then continue game flow
        self.board_canvas.animate_flip(flips, player, self.engine, self.on_flip_animation_complete)

    def on_flip_animation_complete(self):
        self.update_ui_state()

    def update_graphs(self):
        # 1. Update Nodes Graph
        self.nodes_ax.clear()
        self.nodes_ax.set_facecolor(COLORS['bg_secondary'])
        self.nodes_ax.set_title('Nodes Expanded per Move', color=COLORS['text_muted'], fontsize=8)
        self.nodes_ax.tick_params(colors=COLORS['text_muted'], labelsize=7)
        for spine in self.nodes_ax.spines.values():
            spine.set_color(COLORS['border'])

        if self.nodes_history:
            x_vals = list(range(len(self.nodes_history)))
            y_vals = [val for _, val in self.nodes_history]
            labels = [f"#{m}" for m, _ in self.nodes_history]
            self.nodes_ax.bar(x_vals, y_vals, color=COLORS['accent_purple'], width=0.6)
            self.nodes_ax.set_xticks(x_vals)
            self.nodes_ax.set_xticklabels(labels, rotation=45, ha='right')
        self.canvas_nodes_chart.draw()

        # 2. Update Execution Time Graph
        self.time_ax.clear()
        self.time_ax.set_facecolor(COLORS['bg_secondary'])
        self.time_ax.set_title('Time per Move (ms)', color=COLORS['text_muted'], fontsize=8)
        self.time_ax.tick_params(colors=COLORS['text_muted'], labelsize=7)
        for spine in self.time_ax.spines.values():
            spine.set_color(COLORS['border'])

        if self.time_history:
            x_vals = list(range(len(self.time_history)))
            y_vals = [val for _, val in self.time_history]
            labels = [f"#{m}" for m, _ in self.time_history]
            self.time_ax.plot(x_vals, y_vals, color=COLORS['accent_cyan'], marker='o', markersize=4, linewidth=1.5)
            self.time_ax.set_xticks(x_vals)
            self.time_ax.set_xticklabels(labels, rotation=45, ha='right')
        self.canvas_time_chart.draw()

    def append_history_text(self, move_num, player, r, c, stats):
        if r == -1 and c == -1:
            notation = "Pass"
        else:
            notation = OthelloEngine.coord_to_notation(r, c)
            
        player_name = "Đen" if player == BLACK else "Trắng"
        nodes = stats.get('nodesExpanded', 0)
        algo = stats.get('algorithm', '')
        
        if nodes > 0:
            move_log = f"{move_num}. {player_name}: {notation} ({algo}, {nodes:,} nodes)\n"
        else:
            move_log = f"{move_num}. {player_name}: {notation}\n"
        
        self.history_text.config(state='normal')
        if move_num == 1:
            self.history_text.delete('1.0', tk.END)
        self.history_text.insert(tk.END, move_log)
        self.history_text.see(tk.END)
        self.history_text.config(state='disabled')

    def on_cell_click(self, row, col):
        if self.is_ai_thinking or self.engine.game_over:
            return

        is_ai_vs_ai = "AI vs AI" in self.game_mode.get()
        if is_ai_vs_ai:
            return  # Click disabled in AI vs AI mode

        if self.engine.current_player != BLACK:
            return  # Only allow human (Black) clicks

        if not self.engine.is_valid_move(row, col, BLACK):
            return

        # Perform the human move
        flips = self.engine.make_move(row, col, BLACK)
        self.move_number += 1
        
        # Store human stats in history
        if self.engine.move_history:
            self.engine.move_history[-1]['stats'] = {'algorithm': 'Human', 'nodesExpanded': 0}

        # Add to logs
        self.append_history_text(self.move_number, BLACK, row, col, {'algorithm': 'Human', 'nodesExpanded': 0})

        # Animate flips, update UI and chain trigger AI turn
        self.board_canvas.animate_flip(flips, BLACK, self.engine, self.on_flip_animation_complete)

    def undo_move(self):
        if self.is_ai_thinking:
            return
        
        self.stop_autoplay()

        # In Human vs AI, undoing should revert 2 moves (AI move and Human move)
        # In AI vs AI, revert 1 move
        is_ai_vs_ai = "AI vs AI" in self.game_mode.get()

        success = False
        if is_ai_vs_ai:
            success = self.engine.undo()
            if success:
                self.move_number = max(0, self.move_number - 1)
                if self.nodes_history:
                    self.nodes_history.pop()
                if self.time_history:
                    self.time_history.pop()
        else:
            # Revert AI move (White)
            success1 = self.engine.undo()
            # Revert Human move (Black)
            success2 = self.engine.undo()
            success = success1 or success2
            if success:
                if success1:
                    if self.nodes_history:
                        self.nodes_history.pop()
                    if self.time_history:
                        self.time_history.pop()
                undone_count = (1 if success1 else 0) + (1 if success2 else 0)
                self.move_number = max(0, self.move_number - undone_count)

        if success:
            # Re-read logs from engine history
            self.history_text.config(state='normal')
            self.history_text.delete('1.0', tk.END)
            if not self.engine.move_history:
                self.history_text.insert('1.0', "Chưa có nước đi nào.\n")
            else:
                for idx, h in enumerate(self.engine.move_history):
                    if h.get('passed'):
                        notation = "Pass"
                    else:
                        notation = OthelloEngine.coord_to_notation(h['row'], h['col'])
                    player_name = "Đen" if h['player'] == BLACK else "Trắng"
                    
                    stats = h.get('stats')
                    if stats and stats.get('nodesExpanded'):
                        nodes = stats.get('nodesExpanded', 0)
                        algo = stats.get('algorithm', '')
                        self.history_text.insert(tk.END, f"{idx+1}. {player_name}: {notation} ({algo}, {nodes:,} nodes)\n")
                    else:
                        self.history_text.insert(tk.END, f"{idx+1}. {player_name}: {notation}\n")
            self.history_text.config(state='disabled')
            
            self.update_graphs()
            self.update_ui_state()
        else:
            messagebox.showinfo("Thông báo", "Không có nước đi nào để hoàn tác!")

    def toggle_autoplay(self):
        if self.is_autoplaying:
            self.stop_autoplay()
        else:
            self.is_autoplaying = True
            self.btn_autoplay.config(text="⏸️ Tạm dừng đấu AI", style="Accent.TButton")
            self.trigger_ai_move()

    def stop_autoplay(self):
        self.is_autoplaying = False
        self.btn_autoplay.config(text="⚔️ Bắt đầu đấu AI", style="TButton")

    def show_game_over_popup(self, score, winner):
        # Custom premium Game Over dialog (Toplevel)
        dialog = tk.Toplevel(self.root)
        dialog.title("Kết Thúc Trò Chơi")
        dialog.geometry("380x300")
        dialog.resizable(False, False)
        dialog.configure(bg=COLORS['bg_primary'])
        dialog.transient(self.root)
        dialog.grab_set()

        # Center inside main root
        dialog.update_idletasks()
        rx = self.root.winfo_x() + (self.root.winfo_width() // 2) - 190
        ry = self.root.winfo_y() + (self.root.winfo_height() // 2) - 150
        dialog.geometry(f"+{rx}+{ry}")

        # Title
        if winner == BLACK:
            title_text = "🏆 ĐEN CHIẾN THẮNG!"
            title_color = COLORS['accent_purple']
        elif winner == WHITE:
            title_text = "🏆 TRẮNG CHIẾN THẮNG!"
            title_color = COLORS['accent_cyan']
        else:
            title_text = "🤝 TRẬN ĐẤU HOÀ!"
            title_color = COLORS['text']

        tk.Label(dialog, text=title_text, bg=COLORS['bg_primary'], fg=title_color,
                 font=('Segoe UI', 18, 'bold')).pack(pady=(25, 10))

        # Scores display
        score_frame = tk.Frame(dialog, bg=COLORS['bg_primary'])
        score_frame.pack(pady=15)
        
        tk.Label(score_frame, text=f"Đen ● {score['black']}", bg=COLORS['bg_primary'], fg=COLORS['accent_purple'],
                 font=('Segoe UI', 24, 'bold')).pack(side='left', padx=15)
        tk.Label(score_frame, text="vs", bg=COLORS['bg_primary'], fg=COLORS['text_muted'],
                 font=('Segoe UI', 14)).pack(side='left', padx=10)
        tk.Label(score_frame, text=f"{score['white']} ○ Trắng", bg=COLORS['bg_primary'], fg=COLORS['accent_cyan'],
                 font=('Segoe UI', 24, 'bold')).pack(side='left', padx=15)

        # Difference
        if winner != 0:
            diff = abs(score['black'] - score['white'])
            tk.Label(dialog, text=f"Chênh lệch: {diff} quân cờ", bg=COLORS['bg_primary'],
                     fg=COLORS['text_muted'], font=('Segoe UI', 10, 'italic')).pack()

        # Buttons
        btn_frame = tk.Frame(dialog, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=25)
        
        ttk.Button(btn_frame, text="🔄 Chơi lại", style="Accent.TButton",
                   command=lambda: [dialog.destroy(), self.reset_game()]).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Đóng",
                   command=dialog.destroy).pack(side='left', padx=10)
    # =========================================================================
    # BENCHMARK LOGIC (integrated into AI vs AI mode)
    # =========================================================================
    def run_benchmark(self):
        total_games = self.bench_num_games.get()
        ai1 = self.translate_algo_name(self.ai1_algo.get())
        ai2 = self.translate_algo_name(self.ai2_algo.get())
        depth = self.search_depth.get()

        self.btn_benchmark.config(state='disabled')
        self.bench_status_lbl.config(text="Đang chạy...")

        def benchmark_thread():
            wins1 = 0
            wins2 = 0
            draws = 0
            total_nodes1 = 0
            total_nodes2 = 0
            total_time1 = 0.0
            total_time2 = 0.0

            h = HeuristicEvaluator()

            for i in range(total_games):
                res = self._play_single_game(ai1, ai2, depth, h)
                winner = res['winner']
                if winner == BLACK:
                    wins1 += 1
                elif winner == WHITE:
                    wins2 += 1
                else:
                    draws += 1

                total_nodes1 += res['nodes_ai1']
                total_nodes2 += res['nodes_ai2']
                total_time1 += res['time_ai1']
                total_time2 += res['time_ai2']

                self.root.after(0, lambda current=i+1: 
                    self.bench_status_lbl.config(text=f"Đang đấu {current}/{total_games}..."))

            self.root.after(0, lambda: self._show_benchmark_results(
                ai1, ai2, wins1, wins2, draws, total_games,
                total_nodes1, total_time1, total_nodes2, total_time2
            ))

        thread = threading.Thread(target=benchmark_thread, daemon=True)
        thread.start()

    def _play_single_game(self, algo1, algo2, depth, heuristic_obj) -> dict:
        """Simulates one game completely between two algorithms."""
        engine = OthelloEngine()
        agent1 = create_agent(algo1, depth=depth, heuristic=heuristic_obj)
        agent2 = create_agent(algo2, depth=depth, heuristic=heuristic_obj)

        nodes_ai1 = 0
        nodes_ai2 = 0
        time_ai1 = 0.0
        time_ai2 = 0.0

        pass_count = 0
        max_moves = 100
        while not engine.is_game_over() and pass_count < 2 and max_moves > 0:
            curr = engine.current_player
            valid_moves = engine.get_valid_moves(curr)
            if len(valid_moves) == 0:
                engine.pass_turn()
                pass_count += 1
                max_moves -= 1
                continue

            agent = agent1 if curr == BLACK else agent2
            move_res = agent.get_move(engine, curr)

            if move_res:
                engine.make_move(move_res.row, move_res.col, curr)
                pass_count = 0
                stats = move_res.stats
                if curr == BLACK:
                    nodes_ai1 += stats.get('nodesExpanded', 0)
                    time_ai1 += stats.get('executionTime', 0.0)
                else:
                    nodes_ai2 += stats.get('nodesExpanded', 0)
                    time_ai2 += stats.get('executionTime', 0.0)
            else:
                engine.pass_turn()
                pass_count += 1
            max_moves -= 1

        if not engine.game_over:
            engine._end_game()

        return {
            'winner': engine.get_winner(),
            'nodes_ai1': nodes_ai1,
            'nodes_ai2': nodes_ai2,
            'time_ai1': time_ai1,
            'time_ai2': time_ai2
        }

    def _show_benchmark_results(self, algo1, algo2, w1, w2, d, total,
                                 total_nodes1, total_time1, total_nodes2, total_time2):
        self.btn_benchmark.config(state='normal')
        self.bench_status_lbl.config(text="Hoàn tất! ✅")

        pct1 = (w1 / total) * 100
        pct2 = (w2 / total) * 100
        avg_nodes1 = int(total_nodes1 / total) if total > 0 else 0
        avg_time1 = total_time1 / total if total > 0 else 0
        avg_nodes2 = int(total_nodes2 / total) if total > 0 else 0
        avg_time2 = total_time2 / total if total > 0 else 0

        algo1_name = self.ai2_algo.get()  # AI 2 = Black
        algo2_name = self.ai1_algo.get()  # AI 1 = White

        # Show results in a popup dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Kết Quả Benchmark")
        dialog.geometry("420x380")
        dialog.resizable(False, False)
        dialog.configure(bg=COLORS['bg_primary'])
        dialog.transient(self.root)
        dialog.grab_set()

        dialog.update_idletasks()
        rx = self.root.winfo_x() + (self.root.winfo_width() // 2) - 210
        ry = self.root.winfo_y() + (self.root.winfo_height() // 2) - 190
        dialog.geometry(f"+{rx}+{ry}")

        tk.Label(dialog, text="📊 Kết Quả Benchmark", bg=COLORS['bg_primary'],
                 fg=COLORS['accent_cyan'], font=('Segoe UI', 16, 'bold')).pack(pady=(15, 10))

        tk.Label(dialog, text=f"{total} trận đấu", bg=COLORS['bg_primary'],
                 fg=COLORS['text_muted'], font=('Segoe UI', 10)).pack()

        # Results frame
        results = tk.Frame(dialog, bg=COLORS['bg_secondary'], bd=1, relief='solid')
        results.pack(fill='x', padx=20, pady=10)

        # Win stats
        tk.Label(results, text=f"● {algo1_name} (Đen): {w1} thắng ({pct1:.0f}%)",
                 bg=COLORS['bg_secondary'], fg=COLORS['accent_purple'],
                 font=('Segoe UI', 11, 'bold')).pack(anchor='w', padx=12, pady=(10, 2))
        tk.Label(results, text=f"   Avg Nodes: {avg_nodes1:,}  |  Avg Time: {avg_time1:.1f}ms",
                 bg=COLORS['bg_secondary'], fg=COLORS['text_muted'],
                 font=('Segoe UI', 9)).pack(anchor='w', padx=12, pady=(0, 8))

        tk.Label(results, text=f"○ {algo2_name} (Trắng): {w2} thắng ({pct2:.0f}%)",
                 bg=COLORS['bg_secondary'], fg=COLORS['accent_cyan'],
                 font=('Segoe UI', 11, 'bold')).pack(anchor='w', padx=12, pady=(2, 2))
        tk.Label(results, text=f"   Avg Nodes: {avg_nodes2:,}  |  Avg Time: {avg_time2:.1f}ms",
                 bg=COLORS['bg_secondary'], fg=COLORS['text_muted'],
                 font=('Segoe UI', 9)).pack(anchor='w', padx=12, pady=(0, 8))

        if d > 0:
            tk.Label(results, text=f"🤝 Hòa: {d} trận",
                     bg=COLORS['bg_secondary'], fg=COLORS['text_muted'],
                     font=('Segoe UI', 10)).pack(anchor='w', padx=12, pady=(2, 10))

        # Verdict
        if w1 > w2:
            verdict = f"🏆 {algo1_name} mạnh hơn!"
            verdict_color = COLORS['accent_purple']
        elif w2 > w1:
            verdict = f"🏆 {algo2_name} mạnh hơn!"
            verdict_color = COLORS['accent_cyan']
        else:
            verdict = "⚖️ Ngang tài ngang sức!"
            verdict_color = COLORS['text']

        tk.Label(dialog, text=verdict, bg=COLORS['bg_primary'],
                 fg=verdict_color, font=('Segoe UI', 14, 'bold')).pack(pady=10)

        ttk.Button(dialog, text="Đóng", command=dialog.destroy).pack(pady=10)


    def run(self):
        self.root.mainloop()
