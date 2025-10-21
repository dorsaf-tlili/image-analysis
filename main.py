"""Main application entry point for image analysis."""
import sys
from pathlib import Path
from loguru import logger

from src.config.settings import Settings
from src.storage.azure_client import AzureStorageClient
from src.analyzers.image_analyzer import ImageAnalyzer
from src.analyzers.visualizer import AnalysisVisualizer


def setup_logging(settings: Settings) -> None:
    """Configure logging for the application."""
    logger.remove()
    logger.add(
        sys.stderr,
        level=settings.log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
        colorize=True
    )
    
    # Add file logging
    log_path = Path(settings.output_dir) / "analysis.log"
    logger.add(
        log_path,
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        rotation="10 MB",
        retention="7 days"
    )


def main() -> None:
    """Main application function."""
    try:
        # Load configuration
        settings = Settings()
        
        # Setup logging
        setup_logging(settings)
        logger.info("Starting image analysis application")
        
        # Initialize components with dependency injection
        storage_client = AzureStorageClient(settings)
        analyzer = ImageAnalyzer(storage_client, settings)
        visualizer = AnalysisVisualizer(settings.output_dir)
        
        # Run analysis
        logger.info("Beginning dataset analysis")
        report = analyzer.analyze_dataset()
        
        # Generate visualizations
        logger.info("Generating visualizations")
        plot_paths = visualizer.generate_all_plots(report)
        
        # Save results
        output_dir = Path(settings.output_dir)
        
        # Save JSON report
        json_path = output_dir / "analysis_report.json"
        with open(json_path, 'w') as f:
            f.write(report.to_json())
        
        # Save summary
        summary_path = output_dir / "summary.txt"
        with open(summary_path, 'w') as f:
            f.write(report.summary())
        
        # Print results
        print(report.summary())
        print(f"\nDetailed report saved to: {json_path}")
        print(f"Summary saved to: {summary_path}")
        print(f"Visualizations saved to: {', '.join(plot_paths)}")
        
        logger.info("Analysis completed successfully")
        
    except Exception as e:
        logger.error(f"Application failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()