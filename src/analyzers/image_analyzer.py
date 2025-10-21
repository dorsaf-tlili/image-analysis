"""Main image analyzer orchestrating the analysis workflow."""
from typing import List
import concurrent.futures
from loguru import logger

from ..storage.azure_client import AzureStorageClient
from ..config.settings import Settings
from ..models.analysis_results import ImageMetrics, DatasetReport
from .image_processor import ImageProcessor


class ImageAnalyzer:
    """Main analyzer class orchestrating image analysis workflow."""
    
    def __init__(self, storage_client: AzureStorageClient, settings: Settings):
        """Initialize analyzer with dependencies."""
        self.storage_client = storage_client
        self.settings = settings
        self.processor = ImageProcessor()
    
    def analyze_single_image(self, blob_name: str) -> ImageMetrics:
        """Analyze a single image and return metrics."""
        try:
            # Download image
            stream = self.storage_client.download_blob(blob_name)
            size_bytes = self.storage_client.get_blob_size(blob_name)
            
            # Load and process image
            image = self.processor.load_image_from_stream(stream)
            height, width, channels = image.shape
            
            # Calculate metrics
            aspect_ratio = width / height
            brightness = self.processor.calculate_brightness(image)
            contrast = self.processor.calculate_contrast(image)
            edge_density = self.processor.calculate_edge_density(image)
            color_histogram = self.processor.get_color_histogram(image)
            dominant_colors = self.processor.get_dominant_colors(image)
            
            return ImageMetrics(
                filename=blob_name,
                size_bytes=size_bytes,
                dimensions=(width, height),
                aspect_ratio=aspect_ratio,
                channels=channels,
                mean_brightness=brightness,
                contrast_score=contrast,
                edge_density=edge_density,
                color_histogram=color_histogram,
                dominant_colors=dominant_colors
            )
            
        except Exception as e:
            logger.error(f"Failed to analyze image {blob_name}: {e}")
            raise
    
    def analyze_dataset(self) -> DatasetReport:
        """Analyze entire dataset and generate comprehensive report."""
        logger.info("Starting dataset analysis")
        
        # Get list of image blobs
        blob_names = list(self.storage_client.list_image_blobs())
        logger.info(f"Found {len(blob_names)} images to analyze")
        
        if not blob_names:
            logger.warning("No images found in container")
            return DatasetReport(0, 0.0, [])
        
        # Process images in batches with concurrent workers
        all_metrics = []
        total_batches = (len(blob_names) + self.settings.batch_size - 1) // self.settings.batch_size
        
        for batch_idx in range(0, len(blob_names), self.settings.batch_size):
            batch_names = blob_names[batch_idx:batch_idx + self.settings.batch_size]
            current_batch = batch_idx // self.settings.batch_size + 1
            
            logger.info(f"Processing batch {current_batch}/{total_batches} ({len(batch_names)} images)")
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=self.settings.max_workers) as executor:
                futures = [executor.submit(self.analyze_single_image, name) for name in batch_names]
                
                for future in concurrent.futures.as_completed(futures):
                    try:
                        metrics = future.result()
                        all_metrics.append(metrics)
                    except Exception as e:
                        logger.error(f"Failed to process image in batch: {e}")
        
        # Calculate total dataset size
        total_size_mb = sum(m.size_bytes for m in all_metrics) / (1024 * 1024)
        
        logger.info(f"Analysis complete: {len(all_metrics)} images processed")
        
        return DatasetReport(
            total_images=len(all_metrics),
            total_size_mb=total_size_mb,
            image_metrics=all_metrics
        )