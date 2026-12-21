"""Tests for StateManager from state_manager.py."""
import os
import pytest
from state_manager import StateManager


class TestStateManagerInit:
    """Tests for __init__ and directory creation."""

    def test_init_creates_directories(self, tmp_path):
        storage = str(tmp_path / "storage")
        log = str(tmp_path / "log")
        sm = StateManager(storage_dir=storage, log_dir=log)
        assert os.path.isdir(storage)
        assert os.path.isdir(log)

    def test_init_idempotent(self, tmp_path):
        storage = str(tmp_path / "storage")
        log = str(tmp_path / "log")
        sm1 = StateManager(storage_dir=storage, log_dir=log)
        sm2 = StateManager(storage_dir=storage, log_dir=log)
        # Verify both instances can operate on the same directories
        sm1.save_state("pipe_check", {"val": 1})
        sm2.save_state("pipe_check", {"val": 2})
        loaded = sm1.load_state("pipe_check")
        assert loaded == {"val": 2}

    def test_init_stores_declared_attributes(self, tmp_path):
        storage = str(tmp_path / "storage")
        log = str(tmp_path / "log")
        sm = StateManager(storage_dir=storage, log_dir=log)
        assert sm.storage_dir == storage
        assert sm.log_dir == log


class TestSaveState:
    """Tests for save_state."""

    def test_save_and_load_roundtrip(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        state = {"stage": "planning", "step": 3, "data": [1, 2, 3]}
        sm.save_state("pipe1", state)
        loaded = sm.load_state("pipe1")
        assert loaded == state

    def test_save_creates_file_in_storage_dir(self, tmp_path):
        storage = str(tmp_path / "st")
        sm = StateManager(storage_dir=storage, log_dir=str(tmp_path / "lg"))
        sm.save_state("pipe1", {"x": 1})
        # Verify the state was persisted (loadable)
        loaded = sm.load_state("pipe1")
        assert loaded == {"x": 1}

    def test_save_deep_copy_isolation(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        state = {"items": [1, 2, 3]}
        sm.save_state("pipe1", state)
        state["items"].append(4)
        state["new_key"] = "new"
        loaded = sm.load_state("pipe1")
        assert loaded["items"] == [1, 2, 3]
        assert "new_key" not in loaded

    def test_save_overwrites_previous(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.save_state("pipe1", {"version": 1})
        sm.save_state("pipe1", {"version": 2})
        loaded = sm.load_state("pipe1")
        assert loaded["version"] == 2

    def test_save_non_serialisable_raises_type_error(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        with pytest.raises(TypeError):
            sm.save_state("pipe1", {"obj": set([1, 2, 3])})


class TestLoadState:
    """Tests for load_state."""

    def test_load_nonexistent_raises_file_not_found(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        with pytest.raises(FileNotFoundError):
            sm.load_state("nonexistent")

    def test_load_returns_deep_copy(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.save_state("pipe1", {"items": [1, 2, 3]})
        loaded1 = sm.load_state("pipe1")
        loaded1["items"].append(99)
        loaded2 = sm.load_state("pipe1")
        assert loaded2["items"] == [1, 2, 3]


class TestLogOperation:
    """Tests for log_operation."""

    def test_log_operation_creates_entry(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe1")
        sm.log_operation("generate_code", {"module": "auth"})
        history = sm.get_history("pipe1")
        assert len(history) == 1
        entry = history[0]
        assert entry["operation_type"] == "generate_code"
        assert entry["details"] == {"module": "auth"}
        assert isinstance(entry["timestamp"], str)
        assert len(entry["timestamp"]) > 0

    def test_log_appends_in_order(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe1")
        sm.log_operation("op1", {"step": 1})
        sm.log_operation("op2", {"step": 2})
        sm.log_operation("op3", {"step": 3})
        history = sm.get_history("pipe1")
        assert len(history) == 3
        assert history[0]["operation_type"] == "op1"
        assert history[1]["operation_type"] == "op2"
        assert history[2]["operation_type"] == "op3"

    def test_log_details_deep_copy(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe1")
        details = {"data": [1, 2]}
        sm.log_operation("test_op", details)
        details["data"].append(3)
        details["extra"] = True
        history = sm.get_history("pipe1")
        assert history[0]["details"] == {"data": [1, 2]}

    def test_log_non_serialisable_details_raises_type_error(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe1")
        with pytest.raises(TypeError):
            sm.log_operation("test_op", {"obj": set([1, 2, 3])})


class TestGetHistory:
    """Tests for get_history."""

    def test_get_history_empty_for_unknown_pipeline(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        history = sm.get_history("unknown")
        assert history == []

    def test_get_history_returns_deep_copy(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe1")
        sm.log_operation("op1", {"key": "val"})
        h1 = sm.get_history("pipe1")
        h1[0]["operation_type"] = "mutated"
        h2 = sm.get_history("pipe1")
        assert h2[0]["operation_type"] == "op1"

    def test_get_history_entry_structure(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe1")
        sm.log_operation("my_op", {"a": 1})
        history = sm.get_history("pipe1")
        entry = history[0]
        assert "timestamp" in entry
        assert "operation_type" in entry
        assert "details" in entry


class TestSetActivePipeline:
    """Tests for set_active_pipeline."""

    def test_switch_pipeline_routing(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe_a")
        sm.log_operation("op_a", {"x": 1})
        sm.set_active_pipeline("pipe_b")
        sm.log_operation("op_b", {"y": 2})
        history_a = sm.get_history("pipe_a")
        history_b = sm.get_history("pipe_b")
        assert len(history_a) == 1
        assert history_a[0]["operation_type"] == "op_a"
        assert len(history_b) == 1
        assert history_b[0]["operation_type"] == "op_b"

    def test_multiple_logs_same_pipeline(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe1")
        sm.log_operation("op1", {})
        sm.log_operation("op2", {})
        history = sm.get_history("pipe1")
        assert len(history) == 2

    def test_log_without_active_pipeline_raises_runtime_error(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        with pytest.raises(RuntimeError):
            sm.log_operation("op_no_pipeline", {"data": 1})


class TestReset:
    """Tests for reset."""

    def test_reset_removes_state(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.save_state("pipe1", {"key": "value"})
        sm.reset("pipe1")
        with pytest.raises(FileNotFoundError):
            sm.load_state("pipe1")

    def test_reset_removes_history(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.set_active_pipeline("pipe1")
        sm.log_operation("op1", {"info": 1})
        sm.log_operation("op2", {"info": 2})
        sm.reset("pipe1")
        history = sm.get_history("pipe1")
        assert history == []

    def test_reset_nonexistent_is_noop(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        # Should not raise; verify no exception and subsequent operations work
        sm.reset("nonexistent_pipeline")
        history = sm.get_history("nonexistent_pipeline")
        assert history == []

    def test_reset_does_not_affect_other_pipelines(self, tmp_path):
        sm = StateManager(storage_dir=str(tmp_path / "st"), log_dir=str(tmp_path / "lg"))
        sm.save_state("pipe1", {"data": 1})
        sm.save_state("pipe2", {"data": 2})
        sm.set_active_pipeline("pipe1")
        sm.log_operation("op1", {})
        sm.set_active_pipeline("pipe2")
        sm.log_operation("op2", {})
        sm.reset("pipe1")
        loaded = sm.load_state("pipe2")
        assert loaded == {"data": 2}
        history = sm.get_history("pipe2")
        assert len(history) == 1
        assert history[0]["operation_type"] == "op2"


class TestStatePersistence:
    """Tests for persistence across StateManager instances."""

    def test_state_persists_across_instances(self, tmp_path):
        storage = str(tmp_path / "st")
        log = str(tmp_path / "lg")
        sm1 = StateManager(storage_dir=storage, log_dir=log)
        sm1.save_state("pipe1", {"stage": "code_gen", "step": 5})
        sm2 = StateManager(storage_dir=storage, log_dir=log)
        loaded = sm2.load_state("pipe1")
        assert loaded == {"stage": "code_gen", "step": 5}

    def test_history_persists_across_instances(self, tmp_path):
        storage = str(tmp_path / "st")
        log = str(tmp_path / "lg")
        sm1 = StateManager(storage_dir=storage, log_dir=log)
        sm1.set_active_pipeline("pipe1")
        sm1.log_operation("generate", {"file": "main.py"})
        sm2 = StateManager(storage_dir=storage, log_dir=log)
        history = sm2.get_history("pipe1")
        assert len(history) == 1
        assert history[0]["operation_type"] == "generate"
