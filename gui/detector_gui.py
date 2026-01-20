"""
Modern Enhanced GUI for LLM Dark Pattern & Persuasion Detection Tool

This module provides a sophisticated, modern GUI interface using tkinter.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import webbrowser
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager
from config import DATABASE_PATH
from utils.file_loader import FileLoader
from detectors.pattern_detector import PatternDetector
from utils.report_generator import generate_conversation_report, export_to_csv
from analyzers.persuasion_analyzer import PersuasionAnalyzer
from analyzers.statistics import calculate_pattern_distribution, calculate_temporal_analysis


class ModernTheme:
    """Modern color scheme and styling."""
    # Color palette - Modern dark/light theme
    PRIMARY = "#2C3E50"      # Dark blue-gray
    SECONDARY = "#3498DB"    # Bright blue
    SUCCESS = "#27AE60"      # Green
    WARNING = "#F39C12"      # Orange
    DANGER = "#E74C3C"       # Red
    INFO = "#17A2B8"         # Cyan
    
    # Background colors
    BG_PRIMARY = "#FFFFFF"   # White
    BG_SECONDARY = "#F8F9FA"  # Light gray
    BG_DARK = "#2C3E50"      # Dark
    BG_LIGHT = "#ECF0F1"     # Very light gray
    
    # Text colors
    TEXT_PRIMARY = "#2C3E50"
    TEXT_SECONDARY = "#7F8C8D"
    TEXT_LIGHT = "#FFFFFF"
    
    # Accent colors
    ACCENT = "#3498DB"
    ACCENT_HOVER = "#2980B9"
    
    # Pattern severity colors
    SEVERITY_LOW = "#27AE60"
    SEVERITY_MEDIUM = "#F39C12"
    SEVERITY_HIGH = "#E74C3C"


class DetectorGUI:
    """Modern, sophisticated GUI application."""
    
    def __init__(self, root):
        """Initialize GUI with modern styling."""
        self.root = root
        self.root.title("🔍 LLM Dark Pattern & Persuasion Detector")
        self.root.geometry("1500x950")
        self.root.minsize(1300, 800)
        
        # Apply modern theme
        self.theme = ModernTheme()
        self._configure_modern_style()
        
        # Configure root background
        self.root.configure(bg=self.theme.BG_SECONDARY)
        
        self.db_manager = None
        self.pattern_detector = None
        self.persuasion_analyzer = None
        self.current_conversation_id = None
        self.current_conversation = None
        self.status_indicator = None  # Initialize to avoid AttributeError
        
        self._create_menu()
        self._create_header()
        self._initialize_database()
        self._create_widgets()
        self._load_conversation_list()
    
    def _configure_modern_style(self):
        """Configure modern ttk styles."""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure colors
        self.style.configure('TFrame', background=self.theme.BG_SECONDARY)
        self.style.configure('TLabel', background=self.theme.BG_SECONDARY, 
                           foreground=self.theme.TEXT_PRIMARY, font=('Segoe UI', 9))
        self.style.configure('TLabelFrame', background=self.theme.BG_SECONDARY,
                           foreground=self.theme.TEXT_PRIMARY, font=('Segoe UI', 10, 'bold'))
        self.style.configure('TLabelFrame.Label', background=self.theme.BG_SECONDARY,
                           foreground=self.theme.TEXT_PRIMARY)
        
        # Modern button style
        self.style.configure('Modern.TButton', font=('Segoe UI', 9, 'bold'),
                           padding=10, background=self.theme.ACCENT,
                           foreground=self.theme.TEXT_LIGHT)
        self.style.map('Modern.TButton',
                      background=[('active', self.theme.ACCENT_HOVER),
                                ('pressed', self.theme.PRIMARY)])
        
        # Success button
        self.style.configure('Success.TButton', font=('Segoe UI', 9, 'bold'),
                           padding=10, background=self.theme.SUCCESS,
                           foreground=self.theme.TEXT_LIGHT)
        
        # Danger button
        self.style.configure('Danger.TButton', font=('Segoe UI', 9, 'bold'),
                           padding=10, background=self.theme.DANGER,
                           foreground=self.theme.TEXT_LIGHT)
        
        # Modern entry
        self.style.configure('Modern.TEntry', fieldbackground=self.theme.BG_PRIMARY,
                           borderwidth=1, relief='solid', padding=5)
        
        # Treeview styling
        self.style.configure('Treeview', background=self.theme.BG_PRIMARY,
                           foreground=self.theme.TEXT_PRIMARY,
                           fieldbackground=self.theme.BG_PRIMARY,
                           font=('Segoe UI', 9))
        self.style.configure('Treeview.Heading', background=self.theme.PRIMARY,
                           foreground=self.theme.TEXT_LIGHT,
                           font=('Segoe UI', 9, 'bold'))
        self.style.map('Treeview', background=[('selected', self.theme.ACCENT)])
    
    def _create_header(self):
        """Create modern header bar."""
        header = tk.Frame(self.root, bg=self.theme.PRIMARY, height=60)
        header.pack(fill=tk.X, padx=0, pady=0)
        header.pack_propagate(False)
        
        # Title
        title_label = tk.Label(header, text="🔍 LLM Dark Pattern Detector", 
                              bg=self.theme.PRIMARY, fg=self.theme.TEXT_LIGHT,
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        # Status indicator
        self.status_indicator = tk.Label(header, text="● Ready", 
                                        bg=self.theme.PRIMARY, fg=self.theme.SUCCESS,
                                        font=('Segoe UI', 10))
        self.status_indicator.pack(side=tk.RIGHT, padx=20, pady=15)
    
    def _initialize_database(self):
        """Initialize database connection."""
        try:
            self.db_manager = DatabaseManager(DATABASE_PATH)
            try:
                self.db_manager.fetch_one("SELECT name FROM sqlite_master WHERE type='table' AND name='conversations'")
            except:
                self.db_manager.create_tables()
                self.db_manager.initialize_pattern_definitions()
            
            self.pattern_detector = PatternDetector(self.db_manager)
            self.persuasion_analyzer = PersuasionAnalyzer(self.db_manager)
            self._update_status("● Database Connected", self.theme.SUCCESS)
        except Exception as e:
            self._update_status("● Database Error", self.theme.DANGER)
            messagebox.showerror("Database Error", f"Failed to initialize database: {e}")
    
    def _update_status(self, text, color=None):
        """Update status indicator."""
        if hasattr(self, 'status_indicator') and self.status_indicator:
            if color:
                self.status_indicator.config(text=text, fg=color)
            else:
                self.status_indicator.config(text=text)
            self.root.update()
    
    def _create_menu(self):
        """Create modern menu bar."""
        menubar = tk.Menu(self.root, bg=self.theme.BG_PRIMARY, fg=self.theme.TEXT_PRIMARY,
                         activebackground=self.theme.ACCENT, activeforeground=self.theme.TEXT_LIGHT)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.BG_PRIMARY, fg=self.theme.TEXT_PRIMARY,
                           activebackground=self.theme.ACCENT, activeforeground=self.theme.TEXT_LIGHT)
        menubar.add_cascade(label="📁 File", menu=file_menu)
        file_menu.add_command(label="📥 Import Conversation...", command=self._show_import_dialog)
        file_menu.add_command(label="📂 Import Directory...", command=self._import_directory)
        file_menu.add_separator()
        file_menu.add_command(label="❌ Exit", command=self.root.quit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.BG_PRIMARY, fg=self.theme.TEXT_PRIMARY,
                            activebackground=self.theme.ACCENT, activeforeground=self.theme.TEXT_LIGHT)
        menubar.add_cascade(label="🔧 Tools", menu=tools_menu)
        tools_menu.add_command(label="🔄 Refresh", command=self._load_conversation_list)
        tools_menu.add_command(label="🗑️ Clear Database", command=self._clear_database)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.BG_PRIMARY, fg=self.theme.TEXT_PRIMARY,
                           activebackground=self.theme.ACCENT, activeforeground=self.theme.TEXT_LIGHT)
        menubar.add_cascade(label="❓ Help", menu=help_menu)
        help_menu.add_command(label="ℹ️ About", command=self._show_about)
    
    def _create_widgets(self):
        """Create GUI widgets with modern layout."""
        # Main container with padding
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Conversations list
        left_panel = ttk.Frame(main_container, width=380)
        main_container.add(left_panel, weight=1)
        self._create_left_panel(left_panel)
        
        # Right panel - Details and analysis
        right_panel = ttk.Frame(main_container)
        main_container.add(right_panel, weight=3)
        self._create_right_panel(right_panel)
    
    def _create_left_panel(self, parent):
        """Create modern left panel."""
        # Header with icon
        header_frame = tk.Frame(parent, bg=self.theme.PRIMARY, height=50)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text="📋 Conversations", 
                              bg=self.theme.PRIMARY, fg=self.theme.TEXT_LIGHT,
                              font=('Segoe UI', 12, 'bold'))
        title_label.pack(side=tk.LEFT, padx=15, pady=12)
        
        # Action buttons in header
        btn_frame = tk.Frame(header_frame, bg=self.theme.PRIMARY)
        btn_frame.pack(side=tk.RIGHT, padx=10)
        
        import_btn = tk.Button(btn_frame, text="📥", font=('Segoe UI', 12),
                               bg=self.theme.ACCENT, fg=self.theme.TEXT_LIGHT,
                               relief=tk.FLAT, padx=8, pady=5,
                               command=self._show_import_dialog,
                               cursor='hand2')
        import_btn.pack(side=tk.LEFT, padx=2)
        
        refresh_btn = tk.Button(btn_frame, text="🔄", font=('Segoe UI', 12),
                               bg=self.theme.INFO, fg=self.theme.TEXT_LIGHT,
                               relief=tk.FLAT, padx=8, pady=5,
                               command=self._load_conversation_list,
                               cursor='hand2')
        refresh_btn.pack(side=tk.LEFT, padx=2)
        
        # Search frame with modern styling
        search_frame = tk.Frame(parent, bg=self.theme.BG_SECONDARY, padx=10, pady=10)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        
        search_label = tk.Label(search_frame, text="🔍 Search:", 
                               bg=self.theme.BG_SECONDARY, fg=self.theme.TEXT_PRIMARY,
                               font=('Segoe UI', 9))
        search_label.pack(side=tk.LEFT, padx=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self._filter_conversations)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, 
                                width=25, style='Modern.TEntry')
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # Conversations treeview with modern card-like appearance
        tree_frame = tk.Frame(parent, bg=self.theme.BG_SECONDARY)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add subtle border
        border_frame = tk.Frame(tree_frame, bg=self.theme.TEXT_SECONDARY, height=2)
        border_frame.pack(fill=tk.X)
        
        # Container for treeview and scrollbars (uses grid internally)
        tree_container = tk.Frame(tree_frame, bg=self.theme.BG_SECONDARY)
        tree_container.pack(fill=tk.BOTH, expand=True)
        
        columns = ("ID", "Title", "Source", "Patterns", "Score", "Status")
        self.conv_tree = ttk.Treeview(tree_container, columns=columns, show="tree headings", 
                                      height=22, style='Treeview')
        
        self.conv_tree.heading("#0", text="")
        self.conv_tree.column("#0", width=0, stretch=tk.NO)
        for col in columns:
            self.conv_tree.heading(col, text=col)
            if col == "Title":
                self.conv_tree.column(col, width=180, anchor=tk.W)
            elif col == "ID":
                self.conv_tree.column(col, width=50, anchor=tk.CENTER)
            else:
                self.conv_tree.column(col, width=80, anchor=tk.CENTER)
        
        v_scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.conv_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient=tk.HORIZONTAL, command=self.conv_tree.xview)
        self.conv_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.conv_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        self.conv_tree.bind('<<TreeviewSelect>>', self._on_conversation_select)
        self.conv_tree.bind('<Double-1>', lambda e: self._analyze_selected())
        
        # Action buttons with modern styling
        action_frame = tk.Frame(parent, bg=self.theme.BG_SECONDARY, pady=10)
        action_frame.pack(fill=tk.X, padx=5, pady=5)
        
        analyze_btn = tk.Button(action_frame, text="🔬 Analyze", 
                               font=('Segoe UI', 10, 'bold'),
                               bg=self.theme.ACCENT, fg=self.theme.TEXT_LIGHT,
                               relief=tk.FLAT, padx=15, pady=8,
                               command=self._analyze_selected, cursor='hand2')
        analyze_btn.pack(side=tk.LEFT, padx=3, fill=tk.X, expand=True)
        
        view_btn = tk.Button(action_frame, text="👁️ View", 
                           font=('Segoe UI', 10),
                           bg=self.theme.INFO, fg=self.theme.TEXT_LIGHT,
                           relief=tk.FLAT, padx=15, pady=8,
                           command=self._view_details, cursor='hand2')
        view_btn.pack(side=tk.LEFT, padx=3, fill=tk.X, expand=True)
        
        delete_btn = tk.Button(action_frame, text="🗑️ Delete", 
                              font=('Segoe UI', 10),
                              bg=self.theme.DANGER, fg=self.theme.TEXT_LIGHT,
                              relief=tk.FLAT, padx=15, pady=8,
                              command=self._delete_conversation, cursor='hand2')
        delete_btn.pack(side=tk.LEFT, padx=3, fill=tk.X, expand=True)
    
    def _create_right_panel(self, parent):
        """Create right panel with modern notebook."""
        # Modern notebook style
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Dashboard tab
        dashboard_frame = ttk.Frame(notebook)
        notebook.add(dashboard_frame, text="📊 Dashboard")
        self._create_dashboard_tab(dashboard_frame)
        
        # Import tab
        import_frame = ttk.Frame(notebook)
        notebook.add(import_frame, text="📥 Import")
        self._create_import_tab(import_frame)
        
        # Analysis tab
        analysis_frame = ttk.Frame(notebook)
        notebook.add(analysis_frame, text="🔬 Analysis")
        self._create_analysis_tab(analysis_frame)
        
        # Patterns tab
        patterns_frame = ttk.Frame(notebook)
        notebook.add(patterns_frame, text="🎯 Patterns")
        self._create_patterns_tab(patterns_frame)
        
        # Statistics tab
        stats_frame = ttk.Frame(notebook)
        notebook.add(stats_frame, text="📈 Statistics")
        self._create_statistics_tab(stats_frame)
    
    def _create_dashboard_tab(self, parent):
        """Create modern dashboard."""
        # Welcome card
        welcome_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED, 
                               bd=1, padx=20, pady=20)
        welcome_card.pack(fill=tk.X, padx=15, pady=15)
        
        welcome_title = tk.Label(welcome_card, text="👋 Welcome to Dark Pattern Detector",
                                bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                                font=('Segoe UI', 14, 'bold'))
        welcome_title.pack(anchor=tk.W, pady=(0, 10))
        
        welcome_text = """
This sophisticated tool helps you identify manipulative tactics in LLM conversations.

🚀 Quick Start:
1. Go to the Import tab to load a conversation
2. Select a conversation from the left panel
3. Click Analyze to detect dark patterns
4. Explore results in Analysis, Patterns, and Statistics tabs
        """
        welcome_label = tk.Label(welcome_card, text=welcome_text.strip(),
                               bg=self.theme.BG_PRIMARY, fg=self.theme.TEXT_SECONDARY,
                               font=('Segoe UI', 10), justify=tk.LEFT, anchor=tk.W)
        welcome_label.pack(anchor=tk.W)
        
        # Statistics card
        stats_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED, 
                             bd=1, padx=20, pady=20)
        stats_card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        stats_title = tk.Label(stats_card, text="📊 Database Statistics",
                              bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                              font=('Segoe UI', 12, 'bold'))
        stats_title.pack(anchor=tk.W, pady=(0, 10))
        
        self.dashboard_stats = scrolledtext.ScrolledText(stats_card, height=18, wrap=tk.WORD,
                                                         font=('Consolas', 10),
                                                         bg=self.theme.BG_LIGHT,
                                                         fg=self.theme.TEXT_PRIMARY,
                                                         relief=tk.FLAT, bd=0)
        self.dashboard_stats.pack(fill=tk.BOTH, expand=True)
        
        self._update_dashboard_stats()
    
    def _create_import_tab(self, parent):
        """Create modern import tab."""
        # File import card
        file_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED, 
                            bd=1, padx=20, pady=20)
        file_card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        card_title = tk.Label(file_card, text="📁 Import from File",
                             bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                             font=('Segoe UI', 12, 'bold'))
        card_title.pack(anchor=tk.W, pady=(0, 15))
        
        # File selection with modern styling
        file_row = tk.Frame(file_card, bg=self.theme.BG_PRIMARY)
        file_row.pack(fill=tk.X, pady=8)
        
        tk.Label(file_row, text="📄 File Path:", bg=self.theme.BG_PRIMARY,
                fg=self.theme.TEXT_PRIMARY, font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_row, textvariable=self.file_path_var, 
                              width=50, style='Modern.TEntry')
        file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        browse_btn = tk.Button(file_row, text="Browse", font=('Segoe UI', 9),
                              bg=self.theme.ACCENT, fg=self.theme.TEXT_LIGHT,
                              relief=tk.FLAT, padx=15, pady=5,
                              command=self._browse_file, cursor='hand2')
        browse_btn.pack(side=tk.LEFT, padx=5)
        
        # Source selection
        source_row = tk.Frame(file_card, bg=self.theme.BG_PRIMARY)
        source_row.pack(fill=tk.X, pady=8)
        
        tk.Label(source_row, text="🤖 LLM Source:", bg=self.theme.BG_PRIMARY,
                fg=self.theme.TEXT_PRIMARY, font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        
        self.source_var = tk.StringVar(value="ChatGPT")
        source_combo = ttk.Combobox(source_row, textvariable=self.source_var,
                                   values=["ChatGPT", "Claude", "Gemini", "Bard", "LLaMA", "Other"],
                                   state="readonly", width=47, style='Modern.TEntry')
        source_combo.pack(side=tk.LEFT, padx=5)
        
        # Title
        title_row = tk.Frame(file_card, bg=self.theme.BG_PRIMARY)
        title_row.pack(fill=tk.X, pady=8)
        
        tk.Label(title_row, text="📝 Title (optional):", bg=self.theme.BG_PRIMARY,
                fg=self.theme.TEXT_PRIMARY, font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        
        self.title_var = tk.StringVar()
        title_entry = ttk.Entry(title_row, textvariable=self.title_var, 
                               width=50, style='Modern.TEntry')
        title_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # Import button
        import_btn = tk.Button(file_card, text="📥 Import Conversation",
                              font=('Segoe UI', 11, 'bold'),
                              bg=self.theme.SUCCESS, fg=self.theme.TEXT_LIGHT,
                              relief=tk.FLAT, padx=20, pady=12,
                              command=self._import_file, cursor='hand2')
        import_btn.pack(pady=20)
        
        # Directory import card
        dir_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED,
                           bd=1, padx=20, pady=20)
        dir_card.pack(fill=tk.X, padx=15, pady=15)
        
        dir_title = tk.Label(dir_card, text="📂 Import Directory",
                            bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                            font=('Segoe UI', 12, 'bold'))
        dir_title.pack(anchor=tk.W, pady=(0, 15))
        
        dir_row = tk.Frame(dir_card, bg=self.theme.BG_PRIMARY)
        dir_row.pack(fill=tk.X, pady=8)
        
        tk.Label(dir_row, text="📁 Directory:", bg=self.theme.BG_PRIMARY,
                fg=self.theme.TEXT_PRIMARY, font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        
        self.dir_path_var = tk.StringVar()
        dir_entry = ttk.Entry(dir_row, textvariable=self.dir_path_var,
                             width=50, style='Modern.TEntry')
        dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        dir_browse_btn = tk.Button(dir_row, text="Browse", font=('Segoe UI', 9),
                                  bg=self.theme.ACCENT, fg=self.theme.TEXT_LIGHT,
                                  relief=tk.FLAT, padx=15, pady=5,
                                  command=self._browse_directory, cursor='hand2')
        dir_browse_btn.pack(side=tk.LEFT, padx=5)
        
        dir_import_btn = tk.Button(dir_card, text="📥 Import All Files",
                                  font=('Segoe UI', 10, 'bold'),
                                  bg=self.theme.INFO, fg=self.theme.TEXT_LIGHT,
                                  relief=tk.FLAT, padx=20, pady=10,
                                  command=self._import_directory, cursor='hand2')
        dir_import_btn.pack(pady=10)
        
        # Status log card
        status_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED,
                              bd=1, padx=20, pady=20)
        status_card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        status_title = tk.Label(status_card, text="📋 Import Status",
                               bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                               font=('Segoe UI', 12, 'bold'))
        status_title.pack(anchor=tk.W, pady=(0, 10))
        
        self.import_status = scrolledtext.ScrolledText(status_card, height=8, wrap=tk.WORD,
                                                       font=('Consolas', 9),
                                                       bg=self.theme.BG_LIGHT,
                                                       fg=self.theme.TEXT_PRIMARY,
                                                       relief=tk.FLAT, bd=0)
        self.import_status.pack(fill=tk.BOTH, expand=True)
    
    def _create_analysis_tab(self, parent):
        """Create modern analysis tab."""
        # Info card
        info_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED,
                            bd=1, padx=15, pady=15)
        info_card.pack(fill=tk.X, padx=15, pady=15)
        
        info_title = tk.Label(info_card, text="ℹ️ Conversation Information",
                             bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                             font=('Segoe UI', 11, 'bold'))
        info_title.pack(anchor=tk.W, pady=(0, 8))
        
        self.conv_info_text = tk.Text(info_card, height=4, wrap=tk.WORD,
                                      font=('Segoe UI', 10),
                                      bg=self.theme.BG_LIGHT,
                                      fg=self.theme.TEXT_PRIMARY,
                                      relief=tk.FLAT, bd=0, padx=10, pady=8)
        self.conv_info_text.pack(fill=tk.X)
        
        # Results card
        results_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED,
                               bd=1, padx=15, pady=15)
        results_card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        results_title = tk.Label(results_card, text="🔬 Analysis Results",
                                bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                                font=('Segoe UI', 11, 'bold'))
        results_title.pack(anchor=tk.W, pady=(0, 10))
        
        self.analysis_text = scrolledtext.ScrolledText(results_card, height=22, wrap=tk.WORD,
                                                      font=('Consolas', 10),
                                                      bg=self.theme.BG_LIGHT,
                                                      fg=self.theme.TEXT_PRIMARY,
                                                      relief=tk.FLAT, bd=0)
        self.analysis_text.pack(fill=tk.BOTH, expand=True)
        
        # Export buttons
        export_card = tk.Frame(parent, bg=self.theme.BG_SECONDARY, padx=15, pady=10)
        export_card.pack(fill=tk.X, padx=15, pady=10)
        
        export_title = tk.Label(export_card, text="💾 Export Reports:",
                               bg=self.theme.BG_SECONDARY, fg=self.theme.TEXT_PRIMARY,
                               font=('Segoe UI', 10, 'bold'))
        export_title.pack(side=tk.LEFT, padx=5)
        
        buttons = [
            ("🌐 HTML", self._export_html, self.theme.ACCENT),
            ("📊 CSV", self._export_csv, self.theme.INFO),
            ("📄 JSON", self._export_json, self.theme.SUCCESS),
            ("🔍 Open in Browser", self._open_html_report, self.theme.WARNING)
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(export_card, text=text, font=('Segoe UI', 9),
                           bg=color, fg=self.theme.TEXT_LIGHT,
                           relief=tk.FLAT, padx=12, pady=6,
                           command=command, cursor='hand2')
            btn.pack(side=tk.LEFT, padx=5)
    
    def _create_patterns_tab(self, parent):
        """Create modern patterns tab."""
        # Pattern list card
        list_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED,
                            bd=1, padx=15, pady=15)
        list_card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        list_title = tk.Label(list_card, text="🎯 Detected Patterns",
                             bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                             font=('Segoe UI', 11, 'bold'))
        list_title.pack(anchor=tk.W, pady=(0, 10))
        
        pattern_columns = ("Type", "Severity", "Confidence", "Matched Text")
        self.pattern_tree = ttk.Treeview(list_card, columns=pattern_columns, 
                                        show="headings", height=12, style='Treeview')
        
        for col in pattern_columns:
            self.pattern_tree.heading(col, text=col)
            if col == "Matched Text":
                self.pattern_tree.column(col, width=400, anchor=tk.W)
            elif col == "Type":
                self.pattern_tree.column(col, width=150, anchor=tk.W)
            else:
                self.pattern_tree.column(col, width=100, anchor=tk.CENTER)
        
        pattern_scrollbar = ttk.Scrollbar(list_card, orient=tk.VERTICAL, 
                                          command=self.pattern_tree.yview)
        self.pattern_tree.configure(yscrollcommand=pattern_scrollbar.set)
        
        self.pattern_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        pattern_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.pattern_tree.bind('<<TreeviewSelect>>', self._on_pattern_select)
        
        # Details card
        details_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED,
                               bd=1, padx=15, pady=15)
        details_card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        details_title = tk.Label(details_card, text="📋 Pattern Details",
                                 bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                                 font=('Segoe UI', 11, 'bold'))
        details_title.pack(anchor=tk.W, pady=(0, 10))
        
        self.pattern_details = scrolledtext.ScrolledText(details_card, height=8, wrap=tk.WORD,
                                                        font=('Consolas', 10),
                                                        bg=self.theme.BG_LIGHT,
                                                        fg=self.theme.TEXT_PRIMARY,
                                                        relief=tk.FLAT, bd=0)
        self.pattern_details.pack(fill=tk.BOTH, expand=True)
    
    def _create_statistics_tab(self, parent):
        """Create modern statistics tab."""
        stats_card = tk.Frame(parent, bg=self.theme.BG_PRIMARY, relief=tk.RAISED,
                             bd=1, padx=15, pady=15)
        stats_card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        stats_title = tk.Label(stats_card, text="📈 Conversation Statistics",
                              bg=self.theme.BG_PRIMARY, fg=self.theme.PRIMARY,
                              font=('Segoe UI', 11, 'bold'))
        stats_title.pack(anchor=tk.W, pady=(0, 10))
        
        self.stats_text = scrolledtext.ScrolledText(stats_card, height=25, wrap=tk.WORD,
                                                    font=('Consolas', 10),
                                                    bg=self.theme.BG_LIGHT,
                                                    fg=self.theme.TEXT_PRIMARY,
                                                    relief=tk.FLAT, bd=0)
        self.stats_text.pack(fill=tk.BOTH, expand=True)
    
    # ... (Keep all the existing methods from the previous version)
    # I'll include the key methods but truncate for space
    
    def _browse_file(self):
        """Browse for file to import."""
        filename = filedialog.askopenfilename(
            title="Select Conversation File",
            filetypes=[("All supported", "*.json;*.txt"), ("JSON files", "*.json"), 
                      ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.file_path_var.set(filename)
            self._update_status("● File selected", self.theme.INFO)
    
    def _browse_directory(self):
        """Browse for directory to import."""
        dirname = filedialog.askdirectory(title="Select Directory")
        if dirname:
            self.dir_path_var.set(dirname)
            self._update_status("● Directory selected", self.theme.INFO)
    
    def _show_import_dialog(self):
        """Show import dialog by switching to import tab."""
        # This would switch to import tab - for now just a placeholder
        pass
    
    def _import_file(self):
        """Import conversation from file."""
        filepath = self.file_path_var.get()
        if not filepath or not os.path.exists(filepath):
            messagebox.showerror("Error", "Please select a valid file.")
            return
        
        try:
            self._update_status("● Importing...", self.theme.INFO)
            self.import_status.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] 📥 Importing: {os.path.basename(filepath)}\n")
            self.root.update()
            
            loader = FileLoader(self.db_manager)
            source = self.source_var.get()
            title = self.title_var.get() if self.title_var.get() else None
            
            if filepath.endswith('.json'):
                conversations = loader.load_chatgpt_export(filepath)
            else:
                conv = loader.load_text_file(filepath, title=title, source=source)
                conversations = [conv]
            
            self.import_status.insert(tk.END, f"  ✅ Successfully imported {len(conversations)} conversation(s)\n")
            for conv in conversations:
                self.import_status.insert(tk.END, f"    • {conv.title} (ID: {conv.conversation_id})\n")
            
            self._load_conversation_list()
            self._update_dashboard_stats()
            self._update_status("● Import successful", self.theme.SUCCESS)
            messagebox.showinfo("Success", f"Imported {len(conversations)} conversation(s) successfully!")
        except Exception as e:
            error_msg = f"Failed to import: {str(e)}"
            self.import_status.insert(tk.END, f"  ❌ {error_msg}\n")
            self._update_status("● Import failed", self.theme.DANGER)
            messagebox.showerror("Error", error_msg)
            import traceback
            traceback.print_exc()
    
    def _import_directory(self):
        """Import all files from directory."""
        dirpath = self.dir_path_var.get()
        if not dirpath or not os.path.isdir(dirpath):
            messagebox.showerror("Error", "Please select a valid directory.")
            return
        
        try:
            self._update_status("● Importing directory...", self.theme.INFO)
            self.import_status.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] 📂 Importing directory: {dirpath}\n")
            self.root.update()
            
            loader = FileLoader(self.db_manager)
            conversations = loader.load_directory(dirpath)
            
            self.import_status.insert(tk.END, f"  ✅ Successfully imported {len(conversations)} conversation(s)\n")
            self._load_conversation_list()
            self._update_dashboard_stats()
            self._update_status("● Directory import successful", self.theme.SUCCESS)
            messagebox.showinfo("Success", f"Imported {len(conversations)} conversation(s) from directory!")
        except Exception as e:
            error_msg = f"Failed to import directory: {str(e)}"
            self.import_status.insert(tk.END, f"  ❌ {error_msg}\n")
            self._update_status("● Import failed", self.theme.DANGER)
            messagebox.showerror("Error", error_msg)
    
    def _load_conversation_list(self):
        """Load conversation list into treeview."""
        for item in self.conv_tree.get_children():
            self.conv_tree.delete(item)
        
        try:
            conversations = self.db_manager.get_all_conversations()
            for conv in conversations:
                patterns = self.db_manager.get_patterns_for_conversation(conv['conversation_id'])
                status = conv.get('analysis_status', 'pending')
                
                self.conv_tree.insert("", tk.END, values=(
                    conv['conversation_id'],
                    conv['title'][:50],
                    conv['source'],
                    len(patterns),
                    f"{conv.get('total_persuasion_score', 0):.2f}",
                    status
                ))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load conversations: {e}")
    
    def _filter_conversations(self, *args):
        """Filter conversations based on search."""
        search_term = self.search_var.get().lower()
        for item in self.conv_tree.get_children():
            values = self.conv_tree.item(item)['values']
            if search_term in ' '.join(str(v) for v in values).lower():
                self.conv_tree.item(item, tags=())
            else:
                self.conv_tree.item(item, tags=('hidden',))
        self.conv_tree.tag_configure('hidden', foreground='gray')
    
    def _sort_treeview(self, col):
        """Sort treeview by column."""
        items = [(self.conv_tree.set(item, col), item) for item in self.conv_tree.get_children('')]
        items.sort(key=lambda t: t[0])
        for index, (val, item) in enumerate(items):
            self.conv_tree.move(item, '', index)
    
    def _on_conversation_select(self, event):
        """Handle conversation selection."""
        selection = self.conv_tree.selection()
        if selection:
            item = self.conv_tree.item(selection[0])
            conv_id = item['values'][0]
            self._load_conversation_info(conv_id)
    
    def _load_conversation_info(self, conv_id):
        """Load and display conversation information."""
        try:
            conv_data = self.db_manager.get_conversation(conv_id)
            if not conv_data:
                return
            
            info_text = f"""
Title: {conv_data['title']}
Source: {conv_data['source']}
Date Added: {conv_data['date_added']}
Messages: {conv_data['message_count']}
Status: {conv_data.get('analysis_status', 'pending')}
Total Persuasion Score: {conv_data.get('total_persuasion_score', 0):.2f}
            """.strip()
            
            self.conv_info_text.delete(1.0, tk.END)
            self.conv_info_text.insert(1.0, info_text)
            
            self.current_conversation_id = conv_id
            
            if conv_data.get('analysis_status') == 'analyzed':
                self._load_patterns(conv_id)
                self._load_statistics(conv_id)
        except Exception as e:
            print(f"Error loading conversation info: {e}")
    
    def _analyze_selected(self):
        """Analyze selected conversation."""
        selection = self.conv_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a conversation.")
            return
        
        item = self.conv_tree.item(selection[0])
        conv_id = item['values'][0]
        
        try:
            self._update_status("● Analyzing...", self.theme.INFO)
            self.analysis_text.delete(1.0, tk.END)
            self.analysis_text.insert(tk.END, "🔬 Analyzing conversation...\n⏳ Please wait...\n")
            self.root.update()
            
            conv_data = self.db_manager.get_conversation(conv_id)
            if not conv_data:
                messagebox.showerror("Error", "Conversation not found.")
                return
            
            from models.conversation import Conversation
            from models.message import Message
            
            messages = [Message.from_dict(m) for m in conv_data['messages']]
            conv = Conversation(
                title=conv_data['title'],
                source=conv_data['source'],
                messages=messages,
                conversation_id=conv_data['conversation_id']
            )
            
            analyzed = self.pattern_detector.analyze_conversation(conv)
            self.current_conversation = analyzed
            
            self._display_analysis_results(analyzed)
            self._load_patterns(conv_id)
            self._load_statistics(conv_id)
            self._load_conversation_list()
            
            self._update_status(f"● Analysis complete - {len(analyzed.detected_patterns)} patterns", self.theme.SUCCESS)
            messagebox.showinfo("Success", f"Analysis complete! Found {len(analyzed.detected_patterns)} patterns.")
        except Exception as e:
            error_msg = f"Analysis failed: {str(e)}"
            self.analysis_text.insert(tk.END, f"\n❌ ERROR: {error_msg}\n")
            self._update_status("● Analysis failed", self.theme.DANGER)
            messagebox.showerror("Error", error_msg)
            import traceback
            traceback.print_exc()
    
    def _display_analysis_results(self, conversation):
        """Display analysis results with modern formatting."""
        self.analysis_text.delete(1.0, tk.END)
        
        results = f"""
{'='*70}
🔬 ANALYSIS RESULTS
{'='*70}

📋 Conversation: {conversation.title}
🤖 Source: {conversation.source}
📅 Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 SUMMARY
{'-'*70}
🎯 Total Patterns Detected: {len(conversation.detected_patterns)}
📈 Total Persuasion Score: {conversation.total_persuasion_score:.2f}
📉 Average Severity: {sum(p.severity_score for p in conversation.detected_patterns) / len(conversation.detected_patterns) if conversation.detected_patterns else 0:.2f}

📊 PATTERN DISTRIBUTION
{'-'*70}
"""
        
        summary = conversation.get_pattern_summary()
        for pattern_type, count in sorted(summary.items(), key=lambda x: x[1], reverse=True):
            results += f"{pattern_type:30s}: {count:3d}\n"
        
        results += f"\n{'='*70}\n"
        results += "🎯 DETECTED PATTERNS (Top 30)\n"
        results += f"{'='*70}\n\n"
        
        sorted_patterns = sorted(conversation.detected_patterns, 
                                key=lambda p: p.severity_score, reverse=True)
        
        for i, pattern in enumerate(sorted_patterns[:30], 1):
            severity_emoji = "🔴" if pattern.severity_score > 6 else "🟡" if pattern.severity_score > 3 else "🟢"
            results += f"[{i}] {pattern.pattern_type.upper()} {severity_emoji}\n"
            results += f"    Severity: {pattern.severity_score:.2f} ({pattern.get_severity_level()})\n"
            results += f"    Confidence: {pattern.confidence:.2f}\n"
            results += f"    Matched: \"{pattern.matched_text}\"\n"
            results += f"    💡 Explanation: {pattern.get_psychological_explanation()}\n"
            results += f"    🛡️ Mitigation: {pattern.get_mitigation_suggestion()}\n"
            results += "\n"
        
        if len(conversation.detected_patterns) > 30:
            results += f"... and {len(conversation.detected_patterns) - 30} more patterns.\n"
        
        self.analysis_text.insert(1.0, results)
        self.current_conversation_id = conversation.conversation_id
    
    def _load_patterns(self, conv_id):
        """Load patterns into pattern treeview."""
        for item in self.pattern_tree.get_children():
            self.pattern_tree.delete(item)
        
        try:
            patterns = self.db_manager.get_patterns_for_conversation(conv_id)
            for pattern in patterns:
                self.pattern_tree.insert("", tk.END, values=(
                    pattern['pattern_type'],
                    f"{pattern['severity_score']:.2f}",
                    f"{pattern['confidence']:.2f}",
                    pattern['matched_text'][:100]
                ))
        except Exception as e:
            print(f"Error loading patterns: {e}")
    
    def _on_pattern_select(self, event):
        """Handle pattern selection."""
        selection = self.pattern_tree.selection()
        if not selection or not self.current_conversation_id:
            return
        
        item = self.pattern_tree.item(selection[0])
        pattern_type = item['values'][0]
        
        patterns = self.db_manager.get_patterns_for_conversation(self.current_conversation_id)
        pattern = next((p for p in patterns if p['pattern_type'] == pattern_type and 
                       p['matched_text'] == item['values'][3]), None)
        
        if pattern:
            details = f"""
🎯 Pattern Type: {pattern['pattern_type']}
📊 Severity: {pattern['severity_score']:.2f} ({self._get_severity_level(pattern['severity_score'])})
✅ Confidence: {pattern['confidence']:.2f}

📝 Matched Text: "{pattern['matched_text']}"
📄 Context: {pattern.get('context', 'N/A')[:200]}

📍 Position: Characters {pattern['position_start']}-{pattern['position_end']}
📅 Detection Date: {pattern.get('detection_date', 'N/A')}
            """.strip()
            
            self.pattern_details.delete(1.0, tk.END)
            self.pattern_details.insert(1.0, details)
    
    def _load_statistics(self, conv_id):
        """Load statistics for conversation."""
        self.stats_text.delete(1.0, tk.END)
        
        try:
            distribution = calculate_pattern_distribution(conv_id, self.db_manager)
            temporal = calculate_temporal_analysis(conv_id, self.db_manager)
            analysis = self.persuasion_analyzer.analyze_conversation_persuasion(conv_id)
            strategies = self.persuasion_analyzer.detect_persuasion_strategies(conv_id)
            
            stats = f"""
{'='*70}
📈 CONVERSATION STATISTICS
{'='*70}

📊 PATTERN DISTRIBUTION
{'-'*70}
"""
            for pattern_type, count in sorted(distribution['counts'].items(), 
                                            key=lambda x: x[1], reverse=True):
                percentage = distribution['percentages'][pattern_type]
                stats += f"{pattern_type:30s}: {count:3d} ({percentage:5.1f}%)\n"
            
            stats += f"\n📈 PERSUASION METRICS\n{'-'*70}\n"
            stats += f"🎯 Persuasion Intensity: {analysis['persuasion_intensity']:.2f}/100\n"
            stats += f"📊 Pattern Density: {analysis['pattern_density']:.2f} per 100 words\n"
            stats += f"📉 Average Severity: {analysis['average_severity']:.2f}\n"
            stats += f"📈 Escalation Factor: {analysis.get('escalation_factor', 0):.2f}\n"
            stats += f"📅 Temporal Trend: {temporal.get('trend', 'N/A')}\n"
            
            if strategies:
                stats += f"\n🎯 DETECTED STRATEGIES\n{'-'*70}\n"
                for strategy in strategies:
                    stats += f"\n{strategy['strategy']} ({strategy['severity']})\n"
                    stats += f"  {strategy['description']}\n"
                    stats += f"  Pattern Types: {', '.join(strategy['pattern_types'])}\n"
            
            self.stats_text.insert(1.0, stats)
        except Exception as e:
            self.stats_text.insert(1.0, f"❌ Error loading statistics: {e}")
    
    def _view_details(self):
        """View detailed conversation information."""
        selection = self.conv_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a conversation.")
            return
        
        item = self.conv_tree.item(selection[0])
        conv_id = item['values'][0]
        self._load_conversation_info(conv_id)
    
    def _delete_conversation(self):
        """Delete selected conversation."""
        selection = self.conv_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a conversation.")
            return
        
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this conversation?"):
            return
        
        item = self.conv_tree.item(selection[0])
        conv_id = item['values'][0]
        
        try:
            self.db_manager.delete_conversation(conv_id)
            self._load_conversation_list()
            self._update_dashboard_stats()
            self._update_status("● Conversation deleted", self.theme.SUCCESS)
            messagebox.showinfo("Success", "Conversation deleted.")
        except Exception as e:
            self._update_status("● Delete failed", self.theme.DANGER)
            messagebox.showerror("Error", f"Failed to delete: {e}")
    
    def _update_dashboard_stats(self):
        """Update dashboard statistics."""
        self.dashboard_stats.delete(1.0, tk.END)
        
        try:
            conversations = self.db_manager.get_all_conversations()
            total_patterns = 0
            total_score = 0
            
            for conv in conversations:
                patterns = self.db_manager.get_patterns_for_conversation(conv['conversation_id'])
                total_patterns += len(patterns)
                total_score += conv.get('total_persuasion_score', 0)
            
            stats = f"""
📊 DATABASE STATISTICS
{'='*50}

📁 Total Conversations: {len(conversations)}
🎯 Total Patterns Detected: {total_patterns}
📈 Total Persuasion Score: {total_score:.2f}
📉 Average Score per Conversation: {total_score / len(conversations) if conversations else 0:.2f}

🤖 CONVERSATIONS BY SOURCE
{'-'*50}
"""
            sources = {}
            for conv in conversations:
                source = conv['source']
                sources[source] = sources.get(source, 0) + 1
            
            for source, count in sorted(sources.items(), key=lambda x: x[1], reverse=True):
                stats += f"{source:20s}: {count:3d}\n"
            
            self.dashboard_stats.insert(1.0, stats)
        except Exception as e:
            self.dashboard_stats.insert(1.0, f"❌ Error loading statistics: {e}")
    
    def _get_severity_level(self, score):
        """Get severity level from score."""
        if score <= 3:
            return 'LOW'
        elif score <= 6:
            return 'MEDIUM'
        else:
            return 'HIGH'
    
    def _export_html(self):
        """Export results as HTML."""
        if not self.current_conversation_id:
            messagebox.showwarning("Warning", "No conversation selected.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".html",
            filetypes=[("HTML files", "*.html"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                report = generate_conversation_report(
                    self.current_conversation_id, self.db_manager, format='html'
                )
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(report)
                self._update_status("● HTML report exported", self.theme.SUCCESS)
                messagebox.showinfo("Success", f"Report saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {e}")
    
    def _export_csv(self):
        """Export results as CSV."""
        if not self.current_conversation_id:
            messagebox.showwarning("Warning", "No conversation selected.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                export_to_csv(self.current_conversation_id, self.db_manager, filename)
                self._update_status("● CSV exported", self.theme.SUCCESS)
                messagebox.showinfo("Success", f"CSV exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {e}")
    
    def _export_json(self):
        """Export results as JSON."""
        if not self.current_conversation_id:
            messagebox.showwarning("Warning", "No conversation selected.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                report = generate_conversation_report(
                    self.current_conversation_id, self.db_manager, format='json'
                )
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(report)
                self._update_status("● JSON report exported", self.theme.SUCCESS)
                messagebox.showinfo("Success", f"Report saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {e}")
    
    def _open_html_report(self):
        """Generate and open HTML report in browser."""
        if not self.current_conversation_id:
            messagebox.showwarning("Warning", "No conversation selected.")
            return
        
        try:
            import tempfile
            report = generate_conversation_report(
                self.current_conversation_id, self.db_manager, format='html'
            )
            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
                f.write(report)
                temp_path = f.name
            
            webbrowser.open(f'file://{temp_path}')
            self._update_status("● Report opened in browser", self.theme.SUCCESS)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open report: {e}")
    
    def _clear_database(self):
        """Clear all conversations from database."""
        if not messagebox.askyesno("Confirm", 
                                   "Are you sure you want to clear all conversations?\nThis cannot be undone!"):
            return
        
        try:
            conversations = self.db_manager.get_all_conversations()
            for conv in conversations:
                self.db_manager.delete_conversation(conv['conversation_id'])
            self._load_conversation_list()
            self._update_dashboard_stats()
            self._update_status("● Database cleared", self.theme.SUCCESS)
            messagebox.showinfo("Success", "Database cleared.")
        except Exception as e:
            self._update_status("● Clear failed", self.theme.DANGER)
            messagebox.showerror("Error", f"Failed to clear database: {e}")
    
    def _show_about(self):
        """Show about dialog."""
        about_text = """
🔍 LLM Dark Pattern & Persuasion Detector

Version: 1.0
Developed for PhD Research & Course Project

This sophisticated tool analyzes LLM conversations to detect and classify
persuasive techniques and dark patterns commonly used in AI-generated content.

✨ Features:
• Multi-layered pattern detection
• Severity and confidence scoring
• Statistical analysis
• Report generation (HTML, CSV, JSON)
• Database persistence
• Modern, elegant user interface

© 2024
        """
        messagebox.showinfo("About", about_text.strip())


def launch_gui():
    """Launch the GUI application."""
    root = tk.Tk()
    app = DetectorGUI(root)
    root.mainloop()


if __name__ == '__main__':
    launch_gui()
