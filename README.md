# Image Analysis Repository

A containerized Python application for preliminary data analysis on images before training, with Azure container integration.

## Features

- **Comprehensive Image Metrics**: Size distribution, aspect ratios, brightness, contrast
- **Advanced Analysis**: Edge detection, color histograms, dominant color extraction
- **Azure Integration**: Direct loading from Azure Blob Storage containers
- **Batch Processing**: Concurrent processing with configurable batch sizes
- **Visualization**: Automated generation of analysis charts and plots
- **Containerized**: Docker-based deployment for consistent environments
- **Production Ready**: Proper logging, error handling, and monitoring

## Quick Start with Docker

1. **Setup the project**:
   ```bash
   git clone <repository-url>
   cd image-analysis
   make setup
   ```

2. **Configure Azure credentials** in `.env`:
   ```bash
   AZURE_STORAGE_ACCOUNT_NAME=your_account_name
   AZURE_STORAGE_CONTAINER_NAME=your_container_name
   AZURE_STORAGE_CONNECTION_STRING=your_connection_string  # optional
   ```

3. **Run the analysis**:
   ```bash
   make run
   ```

## Docker Commands

| Command | Description |
|---------|-------------|
| `make setup` | Initial project setup |
| `make run` | Run image analysis |
| `make dev` | Start development environment |
| `make test` | Run tests |
| `make lint` | Code quality checks |
| `make format` | Format code |
| `make clean` | Clean Docker resources |

## Development Workflow

1. **Start development container**:
   ```bash
   make dev
   make shell  # Access container shell
   ```

2. **Run tests and linting**:
   ```bash
   make test
   make lint
   ```

3. **Format code**:
   ```bash
   make format
   ```

## Configuration

All settings are configured via environment variables in `.env`:

- `AZURE_STORAGE_ACCOUNT_NAME`: Azure storage account name
- `AZURE_STORAGE_CONTAINER_NAME`: Container with images
- `AZURE_STORAGE_CONNECTION_STRING`: Connection string (optional, uses Azure CLI auth if not provided)
- `OUTPUT_DIR`: Directory for results and visualizations
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

## Output

The analysis generates:
- **JSON Report**: Detailed metrics for all images
- **Summary Report**: High-level statistics
- **Visualizations**: Distribution plots, histograms, scatter plots
- **Logs**: Comprehensive application logs

## Architecture

```
src/
├── config/          # Configuration management
├── storage/         # Azure storage client
├── analyzers/       # Core analysis logic
├── models/          # Data models and schemas
└── __init__.py

tests/               # Comprehensive test suite
```

## Usage Examples

### Programmatic Usage

```python
from src.analyzers.image_analyzer import ImageAnalyzer
from src.storage.azure_client import AzureStorageClient
from src.config.settings import Settings

# Initialize components
settings = Settings()
storage_client = AzureStorageClient(settings)
analyzer = ImageAnalyzer(storage_client, settings)

# Run analysis
report = analyzer.analyze_dataset()

# Access results
print(f"Analyzed {report.total_images} images")
print(f"Average brightness: {report.brightness_stats['mean']:.2f}")
print(f"Most common resolution: {list(report.size_distribution.keys())[0]}")
```

### Batch Processing Configuration

Adjust processing parameters in your `.env`:
```bash
BATCH_SIZE=50        # Images per batch
MAX_WORKERS=4        # Concurrent workers
LOG_LEVEL=INFO       # Logging verbosity
```