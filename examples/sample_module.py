"""
Example Python module for testing the document generator.

This module demonstrates various Python constructs that should be documented:
- Classes with inheritance
- Methods with different types (regular, class, static, property)
- Functions with type hints
- Constants and variables
- Docstrings in different formats
"""

from typing import List, Optional, Dict, Any
from abc import ABC, abstractmethod
import logging

# Module-level constants
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3
SUPPORTED_FORMATS = ["json", "xml", "yaml"]

# Module-level variable
logger = logging.getLogger(__name__)


class BaseProcessor(ABC):
    """
    Abstract base class for data processors.
    
    This class defines the interface that all processors must implement.
    It provides common functionality and enforces the implementation
    of essential methods.
    
    Attributes:
        name (str): The name of the processor
        version (str): The version of the processor
    """
    
    def __init__(self, name: str, version: str = "1.0.0"):
        """
        Initialize the base processor.
        
        Args:
            name: The name of the processor
            version: The version string (default: "1.0.0")
        """
        self.name = name
        self.version = version
        self._initialized = True
    
    @property
    def is_initialized(self) -> bool:
        """Check if the processor is initialized."""
        return getattr(self, '_initialized', False)
    
    @abstractmethod
    def process(self, data: Any) -> Any:
        """
        Process the input data.
        
        Args:
            data: Input data to process
            
        Returns:
            Processed data
            
        Raises:
            NotImplementedError: If not implemented by subclass
        """
        pass
    
    @classmethod
    def get_supported_formats(cls) -> List[str]:
        """Get list of supported formats."""
        return SUPPORTED_FORMATS.copy()
    
    @staticmethod
    def validate_input(data: Any) -> bool:
        """
        Validate input data.
        
        Args:
            data: Data to validate
            
        Returns:
            True if valid, False otherwise
        """
        return data is not None
    
    def __str__(self) -> str:
        """String representation of the processor."""
        return f"<{self.__class__.__name__}: {self.name} v{self.version}>"


class JSONProcessor(BaseProcessor):
    """
    JSON data processor implementation.
    
    This processor handles JSON data parsing, validation, and transformation.
    It extends the BaseProcessor to provide JSON-specific functionality.
    """
    
    def __init__(self, name: str = "JSONProcessor", strict_mode: bool = False):
        """
        Initialize JSON processor.
        
        Args:
            name: Processor name (default: "JSONProcessor")
            strict_mode: Enable strict validation mode
        """
        super().__init__(name)
        self.strict_mode = strict_mode
        self._cache: Dict[str, Any] = {}
    
    def process(self, data: str) -> Dict[str, Any]:
        """
        Process JSON string data.
        
        Args:
            data: JSON string to process
            
        Returns:
            Parsed JSON data as dictionary
            
        Raises:
            ValueError: If JSON is invalid
            TypeError: If data is not a string
        """
        if not isinstance(data, str):
            raise TypeError("Input data must be a string")
        
        try:
            import json
            result = json.loads(data)
            
            if self.strict_mode:
                self._validate_strict(result)
            
            return result
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON: {e}")
    
    def _validate_strict(self, data: Dict[str, Any]) -> None:
        """Private method for strict validation."""
        required_keys = ["id", "type", "data"]
        for key in required_keys:
            if key not in data:
                raise ValueError(f"Missing required key: {key}")
    
    @property
    def cache_size(self) -> int:
        """Get current cache size."""
        return len(self._cache)
    
    def clear_cache(self) -> None:
        """Clear the internal cache."""
        self._cache.clear()


def create_processor(processor_type: str, **kwargs) -> Optional[BaseProcessor]:
    """
    Factory function to create processors.
    
    Args:
        processor_type: Type of processor to create ("json", "xml", etc.)
        **kwargs: Additional arguments for processor initialization
        
    Returns:
        Processor instance or None if type is not supported
        
    Example:
        >>> processor = create_processor("json", strict_mode=True)
        >>> isinstance(processor, JSONProcessor)
        True
    """
    processors = {
        "json": JSONProcessor,
        # "xml": XMLProcessor,  # Not implemented in this example
        # "yaml": YAMLProcessor,  # Not implemented in this example
    }
    
    processor_class = processors.get(processor_type.lower())
    if processor_class:
        return processor_class(**kwargs)
    
    logger.warning(f"Unsupported processor type: {processor_type}")
    return None


async def async_process_batch(
    processors: List[BaseProcessor], 
    data_batch: List[Any],
    timeout: int = DEFAULT_TIMEOUT
) -> List[Any]:
    """
    Asynchronously process a batch of data with multiple processors.
    
    Args:
        processors: List of processors to use
        data_batch: Batch of data to process
        timeout: Maximum time to wait for processing
        
    Returns:
        List of processed results
        
    Raises:
        TimeoutError: If processing takes longer than timeout
        ValueError: If processors or data_batch is empty
    """
    if not processors:
        raise ValueError("At least one processor is required")
    
    if not data_batch:
        raise ValueError("Data batch cannot be empty")
    
    # This is a simplified async example
    # In real implementation, you would use asyncio
    results = []
    for data in data_batch:
        for processor in processors:
            if processor.validate_input(data):
                result = processor.process(data)
                results.append(result)
    
    return results


def get_processor_info(processor: BaseProcessor) -> Dict[str, Any]:
    """
    Get information about a processor.
    
    This function extracts metadata and status information
    from a processor instance.
    
    Args:
        processor: The processor to inspect
        
    Returns:
        Dictionary containing processor information
    """
    return {
        "name": processor.name,
        "version": processor.version,
        "type": processor.__class__.__name__,
        "initialized": processor.is_initialized,
        "supported_formats": processor.get_supported_formats()
    }


# Private helper function (should be excluded if include_private=False)
def _internal_helper(value: str) -> str:
    """Internal helper function (private)."""
    return value.strip().lower()


# Magic method example (should be excluded unless include_magic_methods=True)
def __special_function__():
    """Special function with magic method naming."""
    pass