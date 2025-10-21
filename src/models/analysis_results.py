"""Data models for image analysis results."""
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import json


@dataclass
class ImageMetrics:
    """Individual image analysis metrics."""
    
    filename: str
    size_bytes: int
    dimensions: Tuple[int, int]
    aspect_ratio: float
    channels: int
    mean_brightness: float
    contrast_score: float
    edge_density: float
    color_histogram: Dict[str, List[int]]
    dominant_colors: List[Tuple[int, int, int]]


@dataclass
class DatasetReport:
    """Comprehensive dataset analysis report."""
    
    total_images: int
    total_size_mb: float
    image_metrics: List[ImageMetrics]
    
    @property
    def size_distribution(self) -> Dict[str, int]:
        """Get image size distribution statistics."""
        sizes = [m.dimensions for m in self.image_metrics]
        size_counts = {}
        
        for width, height in sizes:
            resolution = f"{width}x{height}"
            size_counts[resolution] = size_counts.get(resolution, 0) + 1
        
        return dict(sorted(size_counts.items(), 
                          key=lambda x: x[1], reverse=True))
    
    @property
    def aspect_ratio_distribution(self) -> Dict[str, int]:
        """Get aspect ratio distribution."""
        ratios = {}
        for metric in self.image_metrics:
            ratio_str = f"{metric.aspect_ratio:.2f}"
            ratios[ratio_str] = ratios.get(ratio_str, 0) + 1
        
        return dict(sorted(ratios.items(), 
                          key=lambda x: float(x[0])))
    
    @property
    def brightness_stats(self) -> Dict[str, float]:
        """Get brightness statistics."""
        brightness_values = [m.mean_brightness for m in self.image_metrics]
        return {
            'min': min(brightness_values),
            'max': max(brightness_values),
            'mean': sum(brightness_values) / len(brightness_values),
            'median': sorted(brightness_values)[len(brightness_values) // 2]
        }
    
    @property
    def contrast_stats(self) -> Dict[str, float]:
        """Get contrast statistics."""
        contrast_values = [m.contrast_score for m in self.image_metrics]
        return {
            'min': min(contrast_values),
            'max': max(contrast_values),
            'mean': sum(contrast_values) / len(contrast_values),
            'median': sorted(contrast_values)[len(contrast_values) // 2]
        }
    
    def summary(self) -> str:
        """Generate a summary report."""
        return f"""
Dataset Analysis Summary:
- Total Images: {self.total_images}
- Total Size: {self.total_size_mb:.2f} MB
- Average Brightness: {self.brightness_stats['mean']:.2f}
- Average Contrast: {self.contrast_stats['mean']:.2f}
- Most Common Resolution: {list(self.size_distribution.keys())[0]} ({list(self.size_distribution.values())[0]} images)
- Resolution Diversity: {len(self.size_distribution)} unique sizes
"""
    
    def to_json(self) -> str:
        """Export report as JSON."""
        data = {
            'total_images': self.total_images,
            'total_size_mb': self.total_size_mb,
            'size_distribution': self.size_distribution,
            'aspect_ratio_distribution': self.aspect_ratio_distribution,
            'brightness_stats': self.brightness_stats,
            'contrast_stats': self.contrast_stats
        }
        return json.dumps(data, indent=2)