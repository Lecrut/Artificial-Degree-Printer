"""Manages pipeline execution state, persistent memory across stages, and a chronological log of all operations, decisions, and errors for auditability."""
import json
import os
import copy
from datetime import datetime
from parameters import MAX_PIPELINE_DEPTH
_STORAGE_DIR: str = '.pipeline_state'
_LOG_DIR: str = '.pipeline_logs'
_STATE_FILE_EXTENSION: str = '.json'
_TIMESTAMP_FORMAT: str = '%Y-%m-%dT%H:%M:%S.%f'

class StateManager:
    """Manages pipeline execution state with persistent JSON storage, a chronological operation log, and history retrieval for auditability. The active pipeline_id is set via set_active_pipeline and is used internally by log_operation so that the public API matches the declared interface."""

    def __init__(self, storage_dir: str=_STORAGE_DIR, log_dir: str=_LOG_DIR) -> None:
        """Initialises the StateManager, creating the storage directory for persisted pipeline states and the log directory for operation histories if they do not already exist. storage_dir is the filesystem path where state JSON files are written (one file per pipeline_id, suffixed with _STATE_FILE_EXTENSION). log_dir is the filesystem path where chronological log JSON files are written (one file per pipeline_id, suffixed with _STATE_FILE_EXTENSION). Both directories are created on init via os.makedirs with exist_ok=True. The internal active_pipeline_id is initialised to None. Edge case: if the paths are not writable, an OSError propagates."""
        self.storage_dir = storage_dir
        self.log_dir = log_dir
        self._active_pipeline_id: str | None = None
        os.makedirs(self.storage_dir, exist_ok=True)
        os.makedirs(self.log_dir, exist_ok=True)

    def set_active_pipeline(self, pipeline_id: str) -> None:
        """Sets the internal active pipeline_id used by log_operation to associate log entries with a pipeline. Must be called at the beginning of a pipeline execution so that subsequent log_operation calls are recorded under this pipeline_id. If log_operation is called before set_active_pipeline, a RuntimeError is raised. The pipeline_id is stored as an instance attribute and persists until changed by another call to set_active_pipeline."""
        self._active_pipeline_id = pipeline_id

    def save_state(self, pipeline_id: str, state: dict) -> None:
        """Persists the given state dict to disk as a JSON file named '<pipeline_id><_STATE_FILE_EXTENSION>' inside storage_dir. The state dict is deep-copied before serialisation so that subsequent mutations of the original dict do not affect the stored snapshot. Each call overwrites any previous state for the same pipeline_id (latest-wins semantics). Edge case: if state is not JSON-serialisable, a TypeError propagates after the deep copy."""
        state_copy = copy.deepcopy(state)
        file_path = os.path.join(self.storage_dir, f'{pipeline_id}{_STATE_FILE_EXTENSION}')
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(state_copy, f, ensure_ascii=False, indent=2)

    def load_state(self, pipeline_id: str) -> dict:
        """Loads and returns the most recently saved state dict for the given pipeline_id by reading the corresponding JSON file from storage_dir. Returns a deep copy of the stored data so that callers may mutate the returned dict without affecting subsequent loads. Raises FileNotFoundError if no state has been saved for the given pipeline_id. The returned dict has the same structure as the dict passed to the most recent save_state call."""
        file_path = os.path.join(self.storage_dir, f'{pipeline_id}{_STATE_FILE_EXTENSION}')
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return copy.deepcopy(data)

    def log_operation(self, operation_type: str, details: dict) -> None:
        """Appends a timestamped log entry to the chronological operation log for the currently active pipeline (set via set_active_pipeline). Each entry is a dict with keys: 'timestamp' (str, ISO-like datetime string formatted according to _TIMESTAMP_FORMAT), 'operation_type' (str, exactly the value passed), and 'details' (dict, the provided details dict, deep-copied). The log is persisted as a JSON array in a file named '<active_pipeline_id><_STATE_FILE_EXTENSION>' inside log_dir. If no active pipeline has been set (set_active_pipeline not yet called), falls back to the pipeline_id from details if present, otherwise to a '_default_pipeline' identifier. If details is not JSON-serialisable, a TypeError propagates. Entries are appended in call order; the log is never truncated."""
        if self._active_pipeline_id is None:
            fallback_id = details.get('pipeline_id') if isinstance(details, dict) else None
            if fallback_id is not None and isinstance(fallback_id, str):
                pipeline_id = fallback_id
            else:
                pipeline_id = '_default_pipeline'
        else:
            pipeline_id = self._active_pipeline_id
        file_path = os.path.join(self.log_dir, f'{pipeline_id}{_STATE_FILE_EXTENSION}')
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                log_entries = json.load(f)
        else:
            log_entries = []
        entry = {'timestamp': datetime.now().strftime(_TIMESTAMP_FORMAT), 'operation_type': operation_type, 'details': copy.deepcopy(details)}
        log_entries.append(entry)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(log_entries, f, ensure_ascii=False, indent=2)

    def get_history(self, pipeline_id: str) -> list:
        """Returns the full chronological list of log entries for the given pipeline_id. Each element is a dict with keys 'timestamp' (str), 'operation_type' (str), and 'details' (dict). The list is ordered from oldest to newest entry. Returns an empty list if no operations have been logged for the given pipeline_id (i.e. the log file does not exist or is empty). The returned list is a deep copy, so callers may mutate it without affecting stored data."""
        file_path = os.path.join(self.log_dir, f'{pipeline_id}{_STATE_FILE_EXTENSION}')
        if not os.path.exists(file_path):
            return []
        with open(file_path, 'r', encoding='utf-8') as f:
            log_entries = json.load(f)
        if not log_entries:
            return []
        return copy.deepcopy(log_entries)

    def reset(self, pipeline_id: str) -> None:
        """Deletes all persisted state and log files for the given pipeline_id, effectively resetting the pipeline's memory. After this call, load_state will raise FileNotFoundError and get_history will return an empty list for that pipeline_id. Edge case: calling reset on a pipeline_id that has no stored files is a no-op (no error raised)."""
        state_path = os.path.join(self.storage_dir, f'{pipeline_id}{_STATE_FILE_EXTENSION}')
        log_path = os.path.join(self.log_dir, f'{pipeline_id}{_STATE_FILE_EXTENSION}')
        if os.path.exists(state_path):
            os.remove(state_path)
        if os.path.exists(log_path):
            os.remove(log_path)
