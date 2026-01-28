import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from data_aggregator import GolfDataAggregator


class GolfAnalyzerGUI:
    """GUI application for golf data visualization"""
    
    # Available metrics for visualization
    METRICS = [
        'Carry Distance',
        'Total Distance',
        'Ball Speed',
        'Club Speed',
        'Smash Factor',
        'Launch Angle',
        'Launch Direction',
        'Apex',
        'Side Carry',
        'Spin Rate',
        'Descent Angle',
        'Attack Angle'
    ]
    
    def __init__(self, root, data_folder='data'):
        self.root = root
        self.root.title("Golf Analyzer - Data Visualization")
        self.root.geometry("1200x800")
        
        self.aggregator = None
        self.current_metric = None
        self.selected_clubs = []
        
        # Load data
        try:
            self.aggregator = GolfDataAggregator(data_folder)
            if self.aggregator.all_swings is None or self.aggregator.all_swings.empty:
                messagebox.showerror("Error", "No data loaded. Please check the data folder.")
                return
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")
            return
        
        # Create home page
        self.show_home_page()
    
    def show_home_page(self):
        """Display the home page with metric selection"""
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="Golf Analyzer - Data Visualization",
            font=('Arial', 24, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#ecf0f1')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Instructions
        instructions = tk.Label(
            content_frame,
            text="Select a metric to visualize:",
            font=('Arial', 16),
            bg='#ecf0f1'
        )
        instructions.pack(pady=20)
        
        # Metric buttons frame
        buttons_frame = tk.Frame(content_frame, bg='#ecf0f1')
        buttons_frame.pack(pady=20)
        
        # Create metric buttons in a grid
        row = 0
        col = 0
        for metric in self.METRICS:
            btn = tk.Button(
                buttons_frame,
                text=metric,
                font=('Arial', 12),
                width=20,
                height=2,
                bg='#3498db',
                fg='white',
                activebackground='#2980b9',
                command=lambda m=metric: self.show_metric_page(m)
            )
            btn.grid(row=row, column=col, padx=10, pady=10)
            col += 1
            if col >= 3:
                col = 0
                row += 1
    
    def show_metric_page(self, metric):
        """Display the metric visualization page with club selection"""
        self.current_metric = metric
        
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title bar with back button
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        back_btn = tk.Button(
            title_frame,
            text="← Back to Home",
            font=('Arial', 12),
            bg='#34495e',
            fg='white',
            activebackground='#2c3e50',
            command=self.show_home_page
        )
        back_btn.pack(side=tk.LEFT, padx=10, pady=10)
        
        title_label = tk.Label(
            title_frame,
            text=f"Visualizing: {metric}",
            font=('Arial', 18, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        # Main content frame
        main_frame = tk.Frame(self.root, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel for club selection
        left_panel = tk.Frame(main_frame, bg='#bdc3c7', width=250)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        left_panel.pack_propagate(False)
        
        # Club selection label
        club_label = tk.Label(
            left_panel,
            text="Select Clubs:",
            font=('Arial', 14, 'bold'),
            bg='#bdc3c7'
        )
        club_label.pack(pady=10)
        
        # Scrollable frame for checkboxes
        canvas = tk.Canvas(left_panel, bg='#bdc3c7')
        scrollbar = ttk.Scrollbar(left_panel, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#bdc3c7')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Get available clubs from data
        available_clubs = sorted(self.aggregator.club_data.keys())
        
        # Create checkboxes for each club
        self.club_vars = {}
        for club in available_clubs:
            var = tk.BooleanVar()
            self.club_vars[club] = var
            
            checkbox = tk.Checkbutton(
                scrollable_frame,
                text=club,
                variable=var,
                font=('Arial', 11),
                bg='#bdc3c7',
                activebackground='#bdc3c7',
                command=self.update_visualization
            )
            checkbox.pack(anchor=tk.W, padx=10, pady=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Select all / Deselect all buttons
        button_frame = tk.Frame(left_panel, bg='#bdc3c7')
        button_frame.pack(pady=10)
        
        select_all_btn = tk.Button(
            button_frame,
            text="Select All",
            command=self.select_all_clubs,
            bg='#27ae60',
            fg='white',
            font=('Arial', 10)
        )
        select_all_btn.pack(side=tk.LEFT, padx=5)
        
        deselect_all_btn = tk.Button(
            button_frame,
            text="Deselect All",
            command=self.deselect_all_clubs,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10)
        )
        deselect_all_btn.pack(side=tk.LEFT, padx=5)
        
        # Right panel for visualization
        right_panel = tk.Frame(main_frame, bg='white')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create initial visualization
        self.visualization_frame = tk.Frame(right_panel, bg='white')
        self.visualization_frame.pack(fill=tk.BOTH, expand=True)
        
        # Update visualization
        self.update_visualization()
    
    def select_all_clubs(self):
        """Select all club checkboxes"""
        for var in self.club_vars.values():
            var.set(True)
        self.update_visualization()
    
    def deselect_all_clubs(self):
        """Deselect all club checkboxes"""
        for var in self.club_vars.values():
            var.set(False)
        self.update_visualization()
    
    def update_visualization(self):
        """Update the visualization based on selected clubs"""
        # Get selected clubs
        selected_clubs = [club for club, var in self.club_vars.items() if var.get()]
        
        if not selected_clubs:
            # Clear visualization if no clubs selected
            for widget in self.visualization_frame.winfo_children():
                widget.destroy()
            
            no_selection_label = tk.Label(
                self.visualization_frame,
                text="Please select at least one club to visualize",
                font=('Arial', 16),
                bg='white',
                fg='gray'
            )
            no_selection_label.pack(expand=True)
            return
        
        # Clear existing visualization
        for widget in self.visualization_frame.winfo_children():
            widget.destroy()
        
        # Filter data for selected clubs
        filtered_data = []
        club_names = []
        
        for club in selected_clubs:
            if club in self.aggregator.club_data:
                club_df = self.aggregator.club_data[club]
                if self.current_metric in club_df.columns:
                    metric_data = club_df[self.current_metric].dropna()
                    if len(metric_data) > 0:
                        filtered_data.append(metric_data)
                        club_names.append(club)
        
        if not filtered_data:
            no_data_label = tk.Label(
                self.visualization_frame,
                text=f"No data available for {self.current_metric}",
                font=('Arial', 16),
                bg='white',
                fg='gray'
            )
            no_data_label.pack(expand=True)
            return
        
        # Create matplotlib figure
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Create box plot
        bp = ax.boxplot(filtered_data, patch_artist=True, labels=club_names)
        
        # Color the boxes
        colors = plt.cm.Set3(np.linspace(0, 1, len(bp['boxes'])))
        for patch, color in zip(bp['boxes'], colors):
            patch.set_facecolor(color)
        
        ax.set_title(f'{self.current_metric} by Club Type', fontsize=14, fontweight='bold')
        ax.set_xlabel('Club Type', fontsize=12)
        ax.set_ylabel(self.current_metric, fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        plt.xticks(rotation=45, ha='right')
        
        plt.tight_layout()
        
        # Embed matplotlib figure in tkinter
        canvas = FigureCanvasTkAgg(fig, self.visualization_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)


def main():
    """Main entry point for the GUI application"""
    root = tk.Tk()
    app = GolfAnalyzerGUI(root, data_folder='data')
    root.mainloop()


if __name__ == "__main__":
    main()
