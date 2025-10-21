"""Visualization utilities for analysis results."""
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from typing import List

from ..models.analysis_results import DatasetReport


class AnalysisVisualizer:
    """Generate visualizations for dataset analysis results."""
    
    def __init__(self, output_dir: str):
        """Initialize visualizer with output directory."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Set style
        plt.style.use('default')
    
    def create_size_distribution_plot(self, report: DatasetReport) -> str:
        """Create size distribution visualization."""
        size_dist = report.size_distribution
        
        # Limit to top 20 for readability
        top_sizes = dict(list(size_dist.items())[:20])
        
        fig, ax = plt.subplots(figsize=(12, 6))
        sizes = list(top_sizes.keys())
        counts = list(top_sizes.values())
        
        bars = ax.bar(range(len(sizes)), counts)
        ax.set_xlabel('Image Resolution')
        ax.set_ylabel('Number of Images')
        ax.set_title('Image Size Distribution (Top 20)')
        ax.set_xticks(range(len(sizes)))
        ax.set_xticklabels(sizes, rotation=45, ha='right')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom')
        
        plt.tight_layout()
        output_path = self.output_dir / 'size_distribution.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(output_path)
    
    def create_brightness_contrast_plot(self, report: DatasetReport) -> str:
        """Create brightness vs contrast scatter plot."""
        brightness_values = [m.mean_brightness for m in report.image_metrics]
        contrast_values = [m.contrast_score for m in report.image_metrics]
        
        fig, ax = plt.subplots(figsize=(10, 8))
        scatter = ax.scatter(brightness_values, contrast_values, alpha=0.6, s=20)
        
        ax.set_xlabel('Mean Brightness')
        ax.set_ylabel('Contrast Score (RMS)')
        ax.set_title('Brightness vs Contrast Distribution')
        ax.grid(True, alpha=0.3)
        
        # Add trend line
        z = np.polyfit(brightness_values, contrast_values, 1)
        p = np.poly1d(z)
        ax.plot(brightness_values, p(brightness_values), "r--", alpha=0.8, linewidth=1)
        
        plt.tight_layout()
        output_path = self.output_dir / 'brightness_contrast.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(output_path)
    
    def create_aspect_ratio_plot(self, report: DatasetReport) -> str:
        """Create aspect ratio distribution plot."""
        aspect_ratios = [m.aspect_ratio for m in report.image_metrics]
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Histogram
        ax1.hist(aspect_ratios, bins=30, alpha=0.7, edgecolor='black')
        ax1.set_xlabel('Aspect Ratio')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Aspect Ratio Distribution')
        ax1.grid(True, alpha=0.3)
        
        # Box plot
        ax2.boxplot(aspect_ratios)
        ax2.set_ylabel('Aspect Ratio')
        ax2.set_title('Aspect Ratio Box Plot')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_path = self.output_dir / 'aspect_ratio_distribution.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(output_path)
    
    def create_edge_density_plot(self, report: DatasetReport) -> str:
        """Create edge density distribution plot."""
        edge_densities = [m.edge_density for m in report.image_metrics]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Create histogram with KDE
        ax.hist(edge_densities, bins=50, alpha=0.7, density=True, edgecolor='black')
        
        # Add KDE curve
        from scipy.stats import gaussian_kde
        kde = gaussian_kde(edge_densities)
        x_range = np.linspace(min(edge_densities), max(edge_densities), 200)
        ax.plot(x_range, kde(x_range), 'r-', linewidth=2, label='KDE')
        
        ax.set_xlabel('Edge Density')
        ax.set_ylabel('Density')
        ax.set_title('Edge Density Distribution')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_path = self.output_dir / 'edge_density_distribution.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(output_path)
    
    def generate_all_plots(self, report: DatasetReport) -> List[str]:
        """Generate all visualization plots."""
        plot_paths = []
        
        plot_paths.append(self.create_size_distribution_plot(report))
        plot_paths.append(self.create_brightness_contrast_plot(report))
        plot_paths.append(self.create_aspect_ratio_plot(report))
        plot_paths.append(self.create_edge_density_plot(report))
        
        return plot_paths