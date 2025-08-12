"""
Custom Loading Manager for Chess 3D OpenGL
Equivalent to LoadingManager.ts but adapted for Python/OpenGL
"""

from typing import Optional, Callable, Dict, Any
import os
import time


class CustomLoadingManager:
    """
    Custom loading manager equivalent to Three.js LoadingManager
    Tracks loading progress and provides callbacks
    """
    
    def __init__(self):
        # Loading state
        self.loaded: bool = False
        self.error: bool = False
        self.items_loaded: int = 0
        self.items_total: int = 0
        
        # Timing
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        
        # Callbacks (equivalent to Three.js callbacks)
        self.on_start_callback: Optional[Callable[[str, int, int], None]] = None
        self.on_progress_callback: Optional[Callable[[str, int, int], None]] = None
        self.on_load_callback: Optional[Callable[[], None]] = None
        self.on_error_callback: Optional[Callable[[str], None]] = None
        
        # Internal tracking
        self._loading_items: Dict[str, bool] = {}
        self._errors: list = []
    
    # Callback properties (equivalent to TypeScript properties)
    
    @property
    def on_start(self) -> Optional[Callable]:
        return self.on_start_callback
    
    @on_start.setter
    def on_start(self, callback: Callable[[str, int, int], None]):
        self.on_start_callback = callback
    
    @property
    def on_progress(self) -> Optional[Callable]:
        return self.on_progress_callback
    
    @on_progress.setter  
    def on_progress(self, callback: Callable[[str, int, int], None]):
        self.on_progress_callback = callback
    
    @property
    def on_load(self) -> Optional[Callable]:
        return self.on_load_callback
    
    @on_load.setter
    def on_load(self, callback: Callable[[], None]):
        self.on_load_callback = callback
    
    @property
    def on_error(self) -> Optional[Callable]:
        return self.on_error_callback
    
    @on_error.setter
    def on_error(self, callback: Callable[[str], None]):
        self.on_error_callback = callback
    
    # Loading management methods
    
    def item_start(self, url: str) -> None:
        """
        Register that an item has started loading
        Equivalent to Three.js LoadingManager.itemStart()
        """
        if not self.start_time:
            self.start_time = time.time()
            self.loaded = False
            self.error = False
        
        if url not in self._loading_items:
            self._loading_items[url] = False
            self.items_total += 1
        
        # Trigger on_start callback
        if self.on_start_callback and self.items_total == 1:
            self.on_start_callback(url, self.items_loaded, self.items_total)
        
        self._log_progress(f"Started loading: {os.path.basename(url)}")
    
    def item_end(self, url: str) -> None:
        """
        Register that an item has finished loading
        Equivalent to Three.js LoadingManager.itemEnd()
        """
        if url in self._loading_items and not self._loading_items[url]:
            self._loading_items[url] = True
            self.items_loaded += 1
        
        # Trigger on_progress callback
        if self.on_progress_callback:
            self.on_progress_callback(url, self.items_loaded, self.items_total)
        
        self._log_progress(f"Loaded: {os.path.basename(url)} ({self.items_loaded}/{self.items_total})")
        
        # Check if all items are loaded
        if self.items_loaded >= self.items_total and self.items_total > 0:
            self._complete_loading()
    
    def item_error(self, url: str, error_msg: str = "") -> None:
        """
        Register that an item failed to load
        Equivalent to Three.js LoadingManager.itemError()
        """
        self.error = True
        self._errors.append(f"{url}: {error_msg}")
        
        # Still count as "loaded" to prevent hanging
        if url in self._loading_items and not self._loading_items[url]:
            self._loading_items[url] = True
            self.items_loaded += 1
        
        # Trigger on_error callback
        if self.on_error_callback:
            self.on_error_callback(f"Failed to load {url}: {error_msg}")
        
        print(f"❌ Loading error: {os.path.basename(url)} - {error_msg}")
        
        # Check if loading is complete (even with errors)
        if self.items_loaded >= self.items_total and self.items_total > 0:
            self._complete_loading()
    
    def _complete_loading(self) -> None:
        """Complete the loading process"""
        self.loaded = True
        self.end_time = time.time()
        
        # Trigger on_load callback
        if self.on_load_callback:
            self.on_load_callback()
        
        # Log completion
        loading_time = self.end_time - (self.start_time or self.end_time)
        if self.error:
            print(f"⚠️  Loading completed with errors in {loading_time:.2f}s")
            print(f"   Errors: {len(self._errors)}")
        else:
            print(f"✅ All assets loaded successfully in {loading_time:.2f}s")
    
    def _log_progress(self, message: str) -> None:
        """Log loading progress"""
        if self.items_total > 0:
            percentage = (self.items_loaded / self.items_total) * 100
            print(f"📦 [{percentage:5.1f}%] {message}")
    
    # Utility methods
    
    def get_loading_progress(self) -> float:
        """Get loading progress as percentage (0.0 to 1.0)"""
        if self.items_total == 0:
            return 1.0
        return self.items_loaded / self.items_total
    
    def get_loading_time(self) -> float:
        """Get total loading time in seconds"""
        if not self.start_time:
            return 0.0
        end_time = self.end_time or time.time()
        return end_time - self.start_time
    
    def has_errors(self) -> bool:
        """Check if there were any loading errors"""
        return self.error or len(self._errors) > 0
    
    def get_errors(self) -> list:
        """Get list of error messages"""
        return self._errors.copy()
    
    def reset(self) -> None:
        """Reset the loading manager for reuse"""
        self.loaded = False
        self.error = False
        self.items_loaded = 0
        self.items_total = 0
        self.start_time = None
        self.end_time = None
        self._loading_items.clear()
        self._errors.clear()