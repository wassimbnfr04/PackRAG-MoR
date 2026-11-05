"""Do not spend a native call outside the owner's bounded untouched window."""
import json
from pathlib import Path
import pytest
import scripts.lfm3_phone_confirmation as confirmation
from product.packrag.config import file_sha


def setup_window(tmp_path,monkeypatch,deadline):
    monkeypatch.setattr(confirmation,'OUT',tmp_path)
    monkeypatch.setattr(confirmation.time,'time',lambda:1000)
    monkeypatch.setattr(confirmation.perf,'run',lambda *a,**k:pytest.fail('Native call must not launch'))
    (tmp_path/'frozen.json').write_text(json.dumps(dict(deadline_unix=deadline,
        harness_sha256=file_sha(Path(confirmation.perf.__file__)),
        wrapper_sha256=file_sha(Path(confirmation.__file__)))))


def test_expired_or_insufficient_window_never_launches_native(tmp_path,monkeypatch):
    setup_window(tmp_path,monkeypatch,1064)
    with pytest.raises(RuntimeError,match='approved untouched window'):
        confirmation.run('cpu4')


def test_previously_attempted_config_cannot_repeat_within_window(tmp_path,monkeypatch):
    setup_window(tmp_path,monkeypatch,1180)
    (tmp_path/'native-calls.jsonl').write_text(json.dumps(dict(config='cpu4'))+'\n')
    with pytest.raises(RuntimeError,match='duplicate'):
        confirmation.run('cpu4')
