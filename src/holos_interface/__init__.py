"""
Holos Model Interface

This module provides interfaces for communicating with the Holos model
both via CLI and GUI interfaces.
"""

from .holos_cli import HolosCLI
# from .holos_gui import HolosGUI  # Disabled for CLI-only mode
from .model_wrapper import HolosModelWrapper
from .batch_processor import HolosBatchProcessor

__all__ = ['HolosCLI', 'HolosModelWrapper', 'HolosBatchProcessor']




