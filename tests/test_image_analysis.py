"""Basic tests for the image analysis package."""
import pytest
from unittest.mock import Mock, patch, MagicMock
import numpy as np
from PIL import Image
import io

from src.config.settings import Settings
from src.storage.azure_client import AzureStorageClient
from src.analyzers.image_processor import ImageProcessor
from src.analyzers.image_analyzer import ImageAnalyzer
from src.models.analysis_results import ImageMetrics, DatasetReport


class TestSettings:
    """Test settings configuration."""
    
    def test_settings_creation(self):
        """Test basic settings creation."""
        with patch.dict('os.environ', {
            'AZURE_STORAGE_ACCOUNT_NAME': 'testaccount',
            'AZURE_STORAGE_CONTAINER_NAME': 'testcontainer'
        }):
            settings = Settings()
            assert settings.azure_storage_account_name == 'testaccount'
            assert settings.azure_storage_container_name == 'testcontainer'


class TestImageProcessor:
    """Test image processing functions."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.processor = ImageProcessor()
        
        # Create a simple test image
        self.test_image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    
    def test_calculate_brightness(self):
        """Test brightness calculation."""
        brightness = self.processor.calculate_brightness(self.test_image)
        assert isinstance(brightness, float)
        assert 0 <= brightness <= 255
    
    def test_calculate_contrast(self):
        """Test contrast calculation."""
        contrast = self.processor.calculate_contrast(self.test_image)
        assert isinstance(contrast, float)
        assert contrast >= 0
    
    def test_calculate_edge_density(self):
        """Test edge density calculation."""
        edge_density = self.processor.calculate_edge_density(self.test_image)
        assert isinstance(edge_density, float)
        assert 0 <= edge_density <= 1
    
    def test_get_color_histogram(self):
        """Test color histogram generation."""
        histogram = self.processor.get_color_histogram(self.test_image)
        
        assert isinstance(histogram, dict)
        assert 'red' in histogram
        assert 'green' in histogram
        assert 'blue' in histogram
        assert len(histogram['red']) == 256
    
    def test_get_dominant_colors(self):
        """Test dominant color extraction."""
        colors = self.processor.get_dominant_colors(self.test_image, k=3)
        
        assert isinstance(colors, list)
        assert len(colors) == 3
        for color in colors:
            assert len(color) == 3
            assert all(0 <= c <= 255 for c in color)


class TestImageMetrics:
    """Test image metrics data model."""
    
    def test_image_metrics_creation(self):
        """Test ImageMetrics creation."""
        metrics = ImageMetrics(
            filename="test.jpg",
            size_bytes=1024,
            dimensions=(100, 200),
            aspect_ratio=0.5,
            channels=3,
            mean_brightness=128.0,
            contrast_score=50.0,
            edge_density=0.1,
            color_histogram={"red": [1, 2, 3], "green": [4, 5, 6], "blue": [7, 8, 9]},
            dominant_colors=[(255, 0, 0), (0, 255, 0)]
        )
        
        assert metrics.filename == "test.jpg"
        assert metrics.dimensions == (100, 200)
        assert metrics.aspect_ratio == 0.5


class TestDatasetReport:
    """Test dataset report functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.sample_metrics = [
            ImageMetrics(
                filename=f"test{i}.jpg",
                size_bytes=1024 * i,
                dimensions=(100 * i, 200),
                aspect_ratio=0.5 * i,
                channels=3,
                mean_brightness=100.0 + i * 10,
                contrast_score=50.0 + i * 5,
                edge_density=0.1 * i,
                color_histogram={"red": [1], "green": [2], "blue": [3]},
                dominant_colors=[(255, 0, 0)]
            )
            for i in range(1, 4)
        ]
        
        self.report = DatasetReport(
            total_images=3,
            total_size_mb=6.0,
            image_metrics=self.sample_metrics
        )
    
    def test_size_distribution(self):
        """Test size distribution calculation."""
        size_dist = self.report.size_distribution
        assert isinstance(size_dist, dict)
        assert "100x200" in size_dist
        assert "200x200" in size_dist
        assert "300x200" in size_dist
    
    def test_brightness_stats(self):
        """Test brightness statistics."""
        stats = self.report.brightness_stats
        assert isinstance(stats, dict)
        assert 'min' in stats
        assert 'max' in stats
        assert 'mean' in stats
        assert 'median' in stats
    
    def test_summary(self):
        """Test summary generation."""
        summary = self.report.summary()
        assert isinstance(summary, str)
        assert "Total Images: 3" in summary
        assert "Total Size: 6.00 MB" in summary


@pytest.fixture
def mock_azure_client():
    """Mock Azure storage client."""
    client = Mock(spec=AzureStorageClient)
    client.list_image_blobs.return_value = iter(["test1.jpg", "test2.png"])
    
    # Mock image data
    test_image_data = io.BytesIO()
    test_image = Image.new('RGB', (100, 100), color='red')
    test_image.save(test_image_data, format='JPEG')
    test_image_data.seek(0)
    
    client.download_blob.return_value = test_image_data
    client.get_blob_size.return_value = 1024
    
    return client


class TestImageAnalyzer:
    """Test image analyzer functionality."""
    
    def test_analyzer_initialization(self, mock_azure_client):
        """Test analyzer initialization."""
        settings = Mock()
        settings.batch_size = 10
        settings.max_workers = 2
        
        analyzer = ImageAnalyzer(mock_azure_client, settings)
        
        assert analyzer.storage_client == mock_azure_client
        assert analyzer.settings == settings
        assert isinstance(analyzer.processor, ImageProcessor)


if __name__ == "__main__":
    pytest.main([__file__])