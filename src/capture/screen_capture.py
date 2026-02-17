"""Screen capture module for capturing screenshots and processing them for vision model."""

import base64
import io
from typing import Optional, Tuple

import pyautogui
from PIL import Image


class ScreenCapture:
    """Handles screen capture and image processing for the agent."""
    
    def __init__(self, max_size: int = 1024, quality: int = 85):
        """
        Initialize screen capture.
        
        Args:
            max_size: Maximum width/height for captured images
            quality: JPEG quality (1-100)
        """
        self.max_size = max_size
        self.quality = quality
        # Disable pyautogui failsafe for continuous operation
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        
    def get_screen_size(self) -> Tuple[int, int]:
        """Get the current screen size."""
        return pyautogui.size()
    
    def capture(self, region: Optional[Tuple[int, int, int, int]] = None) -> str:
        """
        Capture screenshot and return as base64 encoded PNG.
        
        Args:
            region: Optional (x, y, width, height) to capture specific region
            
        Returns:
            Base64 encoded PNG string
        """
        # Capture screenshot
        if region:
            screenshot = pyautogui.screenshot(region=region)
        else:
            screenshot = pyautogui.screenshot()
        
        # Process image
        processed_image = self._process_image(screenshot)
        
        # Convert to base64
        return self._to_base64(processed_image)
    
    def capture_active_window(self) -> str:
        """
        Capture the active window. Falls back to full screen if not supported.
        
        Returns:
            Base64 encoded PNG string
        """
        # Try macOS specific active window capture
        try:
            region = self._get_active_window_region_macos()
            if region:
                return self.capture(region=region)
        except Exception:
            pass  # Fall back to full screen
        
        # Fall back to full screen capture
        return self.capture()
    
    def _get_active_window_region_macos(self) -> Optional[Tuple[int, int, int, int]]:
        """
        Get active window region on macOS using Quartz.
        
        Returns:
            (x, y, width, height) or None if not available
        """
        try:
            from Quartz import (
                CGWindowListCopyWindowInfo,
                kCGWindowListOptionOnScreenOnly,
                kCGNullWindowID,
                kCGWindowLayer,
                kCGWindowBounds
            )
            
            # Get list of windows
            window_list = CGWindowListCopyWindowInfo(
                kCGWindowListOptionOnScreenOnly,
                kCGNullWindowID
            )
            
            # Find frontmost window (layer 0)
            for window in window_list:
                if window.get(kCGWindowLayer, -1) == 0:
                    bounds = window.get(kCGWindowBounds)
                    if bounds:
                        x = int(bounds['X'])
                        y = int(bounds['Y'])
                        width = int(bounds['Width'])
                        height = int(bounds['Height'])
                        return (x, y, width, height)
        except ImportError:
            pass  # Quartz not available
        except Exception:
            pass  # Other error
        
        return None
    
    def _process_image(self, image: Image.Image) -> Image.Image:
        """
        Resize and optimize image for vision model.
        
        Args:
            image: PIL Image to process
            
        Returns:
            Processed PIL Image
        """
        # Get original size
        width, height = image.size
        
        # Calculate new size maintaining aspect ratio
        if width > self.max_size or height > self.max_size:
            if width > height:
                new_width = self.max_size
                new_height = int(height * (self.max_size / width))
            else:
                new_height = self.max_size
                new_width = int(width * (self.max_size / height))
            
            # Resize with high-quality resampling
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Convert to RGB if necessary (remove alpha channel)
        if image.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1] if image.mode in ('RGBA', 'LA') else None)
            image = background
        
        return image
    
    def _to_base64(self, image: Image.Image) -> str:
        """
        Convert PIL Image to base64 encoded PNG string.
        
        Args:
            image: PIL Image to convert
            
        Returns:
            Base64 encoded string
        """
        buffer = io.BytesIO()
        image.save(buffer, format='PNG', optimize=True)
        buffer.seek(0)
        
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
