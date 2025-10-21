"""Tests for image processor functionality."""
import numpy as np
import pytest
from PIL import Image
import io

from src.analyzers.image_processor import ImageProcessor


class TestImageProcessor:
    """Test cases for ImageProcessor class."""
    
    @pytest.fixture
    def sample_image(self):
        """Create a sample RGB image for testing."""
        # Create a 100x100 RGB image with gradient
        image = np.zeros((100, 100, 3), dtype=np.uint8)
        for i in range(100):
            for j in range(100):
                image[i, j] = [i * 2.5, j * 2.5, (i + j)]
        return image
    
    @pytest.fixture
    def image_stream(self, sample_image):
        """Create a binary stream from sample image."""
        pil_image = Image.fromarray(sample_image)
        stream = io.BytesIO()
        pil_image.save(stream, format='PNG')
        stream.seek(0)
        return stream
    
    def test_load_image_from_stream(self, image_stream):
        """Test loading image from binary stream."""
        processor = ImageProcessor()
        loaded_image = processor.load_image_from_stream(image_stream)
        
        assert isinstance(loaded_image, np.ndarray)
        assert len(loaded_image.shape) == 3
        assert loaded_image.shape[2] == 3
    
    def test_calculate_brightness(self, sample_image):
        """Test brightness calculation."""
        processor = ImageProcessor()
        brightness = processor.calculate_brightness(sample_image)
        
        assert isinstance(brightness, float)
        assert 0 <= brightness <= 255
    
    def test_calculate_contrast(self, sample_image):
        """Test contrast calculation."""
        processor = ImageProcessor()
        contrast = processor.calculate_contrast(sample_image)
        
        assert isinstance(contrast, float)
        assert contrast >= 0
    
    def test_calculate_edge_density(self, sample_image):
        """Test edge density calculation."""
        processor = ImageProcessor()
        edge_density = processor.calculate_edge_density(sample_image)
        
        assert isinstance(edge_density, float)
        assert 0 <= edge_density <= 1
    
    def test_get_color_histogram(self, sample_image):
        """Test color histogram calculation."""
        processor = ImageProcessor()
        histogram = processor.get_color_histogram(sample_image)
        
        assert isinstance(histogram, dict)
        assert set(histogram.keys()) == {'red', 'green', 'blue'}
        
        for color_hist in histogram.values():
            assert isinstance(color_hist, list)
            assert len(color_hist) == 256
    
    def test_get_dominant_colors(self, sample_image):
        """Test dominant color extraction."""
        processor = ImageProcessor()
        colors = processor.get_dominant_colors(sample_image, k=3)
        
        assert isinstance(colors, list)
        assert len(colors) == 3
        
        for color in colors:
            assert isinstance(color, tuple)
            assert len(color) == 3
            assert all(0 <= c <= 255 for c in color)