"""Core image processing utilities."""
import numpy as np
from PIL import Image
import cv2
from typing import Tuple, List, Dict, BinaryIO
from skimage.feature import canny
from skimage.color import rgb2gray
from sklearn.cluster import KMeans


class ImageProcessor:
    """Core image processing operations."""
    
    @staticmethod
    def load_image_from_stream(stream: BinaryIO) -> np.ndarray:
        """Load image from binary stream."""
        image = Image.open(stream)
        return np.array(image.convert('RGB'))
    
    @staticmethod
    def calculate_brightness(image: np.ndarray) -> float:
        """Calculate mean brightness of image."""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        return float(np.mean(gray))
    
    @staticmethod
    def calculate_contrast(image: np.ndarray) -> float:
        """Calculate RMS contrast of image."""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        return float(np.std(gray))
    
    @staticmethod
    def calculate_edge_density(image: np.ndarray, threshold: float = 0.1) -> float:
        """Calculate edge density using Canny edge detection."""
        gray = rgb2gray(image)
        edges = canny(gray, sigma=1.0, low_threshold=threshold, high_threshold=threshold*3)
        return float(np.sum(edges) / edges.size)
    
    @staticmethod
    def get_color_histogram(image: np.ndarray, bins: int = 256) -> Dict[str, List[int]]:
        """Calculate color histograms for RGB channels."""
        histograms = {}
        colors = ['red', 'green', 'blue']
        
        for i, color in enumerate(colors):
            hist, _ = np.histogram(image[:, :, i], bins=bins, range=(0, 256))
            histograms[color] = hist.tolist()
        
        return histograms
    
    @staticmethod
    def get_dominant_colors(image: np.ndarray, k: int = 5) -> List[Tuple[int, int, int]]:
        """Extract dominant colors using K-means clustering."""
        pixels = image.reshape(-1, 3)
        
        # Sample pixels for performance
        if len(pixels) > 10000:
            indices = np.random.choice(len(pixels), 10000, replace=False)
            pixels = pixels[indices]
        
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        colors = kmeans.cluster_centers_.astype(int)
        return [tuple(color) for color in colors]