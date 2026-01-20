from threading import Lock
from typing import Optional
from .schemas import AsanaDef, FeedbackConfig

class ConfigStore:
    _instance = None
    _lock = Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(ConfigStore, cls).__new__(cls)
                    cls._instance._init_data()
        return cls._instance

    def _init_data(self):
        self._current_asana: Optional[AsanaDef] = None
        self._feedback_config: FeedbackConfig = FeedbackConfig()
        self._data_lock = Lock()

    def set_asana(self, asana: AsanaDef):
        with self._data_lock:
            self._current_asana = asana

    def get_asana(self) -> Optional[AsanaDef]:
        with self._data_lock:
            # Return a copy if mutation is a concern, but Pydantic models are mutable. 
            # For read-only Loop 1 access, direct reference is okay for now mostly.
            # If Deep Copy needed, can add it.
            return self._current_asana

    def update_config(self, config: FeedbackConfig):
        with self._data_lock:
            self._feedback_config = config

    def get_config(self) -> FeedbackConfig:
        with self._data_lock:
            return self._feedback_config

# Global instance
config_store = ConfigStore()
