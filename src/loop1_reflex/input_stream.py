import cv2
import threading
import time
from typing import Optional, Tuple

class WebcamStream:
    def __init__(self, src: int = 0, width: int = 640, height: int = 480):
        self.src = src
        self.width = width
        self.height = height
        self.cap = cv2.VideoCapture(self.src)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        
        self.grabbed = False
        self.frame = None
        self.stopped = False
        self.read_lock = threading.Lock()
        
        # Check initial open
        if self.cap.isOpened():
            self.grabbed, self.frame = self.cap.read()
        else:
            print(f"[ERROR] Could not open webcam at index {self.src}")

    def start(self):
        """Starts the thread to read frames from the video stream."""
        if self.stopped:
            return self
        
        self.stopped = False
        t = threading.Thread(target=self.update, args=(), daemon=True)
        t.start()
        return self

    def update(self):
        """Keeps looping infinitely until the thread is stopped."""
        while not self.stopped:
            if not self.cap.isOpened():
                break
                
            grabbed, frame = self.cap.read()
            with self.read_lock:
                self.grabbed = grabbed
                self.frame = frame
            time.sleep(0.005) # Small sleep to prevent CPU hogging

    def read(self) -> Tuple[bool, Optional[object]]:
        """Return the most recently read frame."""
        with self.read_lock:
            if self.frame is not None:
                return self.grabbed, self.frame.copy()
            return self.grabbed, None

    def stop(self):
        """Indicate that the thread should be stopped."""
        self.stopped = True
        if self.cap.isOpened():
            self.cap.release()
