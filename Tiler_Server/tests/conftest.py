"""테스트용 설정: 앱 import 전에 데이터 디렉터리를 임시 폴더로 지정한다."""
import os
import sys
import tempfile
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="tiler-test-"))
os.environ.setdefault("APP_BASE_DIR", str(_TMP))
os.environ.setdefault("DATA_DIR", str(_TMP / "data"))

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402


@pytest.fixture()
def client():
    from app.main import app

    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client
