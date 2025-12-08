"""
Logging configuration for the STL to GCode Converter application.

This module provides a centralized way to configure logging for the application,
including file and console handlers with appropriate formatting and daily log rotation.
All log files are stored in the logs directory at the project root.
"""
import logging
import os
import sys
from pathlib import Path
from datetime import datetime
from logging.handlers import TimedRotatingFileHandler
from typing import Optional

# Flag to track if logging has been configured
_logging_configured = False

# Define log directory name (relative to the project root)
LOG_DIR = Path("logs")

class DailyRotatingFileHandler(TimedRotatingFileHandler):
    """Custom handler that creates a new log file each day with the date in the filename."""
    def __init__(self, filename: str, **kwargs):
        # Ensure the logs directory exists
        LOG_DIR.mkdir(exist_ok=True, parents=True)
        
        # Get current date in YYYY-MM-DD format
        date_str = datetime.now().strftime("%Y-%m-%d")
        
        # Create the log file with date in the name
        log_file = LOG_DIR / f"{filename}-{date_str}.log"
        
        # Initialize the parent class with daily rotation at midnight
        # Set backupCount to 0 since we're handling the date in the filename
        super().__init__(
            filename=str(log_file.absolute()),
            when='midnight',
            interval=1,
            backupCount=0,  # We don't need backup files since we have date in the filename
            encoding='utf-8',
            **kwargs
        )
        
        # Set the current log file name
        self.baseFilename = str(log_file.absolute())
    
    def doRollover(self):
        """Override to create a new log file with the current date."""
        # Close the old file
        if self.stream:
            self.stream.close()
            self.stream = None
        
        # Get current date in YYYY-MM-DD format
        date_str = datetime.now().strftime("%Y-%m-%d")
        
        # Create new log file with current date
        log_file = LOG_DIR / f"{self.baseFilename.rsplit('-', 1)[0].rsplit(os.sep, 1)[-1]}-{date_str}.log"
        self.baseFilename = str(log_file.absolute())
        
        # Open the new log file
        if not self.delay:
            self.stream = self._open()
        
        # Update the modification time for the next rollover check
        self.rolloverAt = self.rolloverAt + self.interval

def setup_logging() -> Optional[str]:
    """
    Set up logging configuration for the application with daily rotation.
    
    Returns:
        str: Absolute path to the current log file or None if not applicable
    """
    global _logging_configured
    
    if _logging_configured:
        return None
    
    try:
        # Ensure the logs directory exists
        LOG_DIR.mkdir(exist_ok=True, parents=True)
        
        # Get current date for log filename
        date_str = datetime.now().strftime("%Y-%m-%d")
        log_file = LOG_DIR / f"stl2gcode-{date_str}.log"
        
        # Create formatters
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        
        # Set up file handler with daily rotation
        file_handler = DailyRotatingFileHandler("stl2gcode")
        file_handler.setFormatter(file_formatter)
        file_handler.setLevel(logging.DEBUG)
        
        # Set up console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(console_formatter)
        console_handler.setLevel(logging.INFO)
        
        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)
        
        # Set log level for some noisy libraries
        logging.getLogger('matplotlib').setLevel(logging.WARNING)
        logging.getLogger('PIL').setLevel(logging.WARNING)
        logging.getLogger('PyQt6').setLevel(logging.WARNING)
        
        _logging_configured = True
        
        logger = logging.getLogger(__name__)
        logger.info("Logging initialized")
        
        return str(log_file.absolute())
        
    except Exception as e:
        print(f"Error setting up logging: {e}", file=sys.stderr)
        # Fall back to basic config if file logging fails
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        _logging_configured = True
        return None

def get_logger(name: str = None) -> logging.Logger:
    """
    Get a logger instance with the specified name.
    
    Args:
        name: Name of the logger (usually __name__ of the module).
              If None, returns the root logger.
              
    Returns:
        Configured logger instance with the specified name
    """
    # If logging hasn't been configured yet, set it up with defaults
    if not _logging_configured:
        setup_logging()
    
    # Get the logger with the specified name
    logger = logging.getLogger("STLtoGCode" + (f".{name}" if name else ""))
    
    # Ensure the logger has at least one handler
    if not logger.handlers:
        logger.addHandler(logging.NullHandler())
    
    return logger

# Initialize logging when this module is imported
if not _logging_configured:
    setup_logging()
