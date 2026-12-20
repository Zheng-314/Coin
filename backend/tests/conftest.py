"""测试配置和共享 fixtures"""
import os
import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# 确保 backend 在 sys.path 中
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# 加载环境变量
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault("SECRET_KEY", "test-secret-key")


@pytest.fixture(scope="session", autouse=True)
def isolated_catalog(tmp_path_factory):
    """Avoid writing test users to a real project database."""
    import sqlite3
    import config
    from database_setup import setup_database
    from init_local import ROOT, seed_catalog

    folder = tmp_path_factory.mktemp("coin")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "ITEM_DB_PATH", str(folder / "item.db"))
        mp.setattr(config, "USER_DB_PATH", str(folder / "user.db"))
        setup_database(config.USER_DB_PATH)
        with sqlite3.connect(config.ITEM_DB_PATH) as db:
            with (ROOT / "data" / "metadata.csv").open(encoding="utf-8-sig") as stream:
                seed_catalog(db, stream)
        yield


@pytest.fixture
def app():
    """创建测试用 Flask 应用

    必须通过 create_app() 构造：app_new 的蓝图并非在模块导入时注册，
    直接 `from app_new import app` 拿到的是没有 /api 路由的空应用。
    """
    from app_new import create_app

    app = create_app()
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "test-secret-key")
    return app


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture
def auth_headers():
    """生成认证请求头（用于需要登录的端点）"""
    import jwt
    from datetime import datetime, timedelta, timezone

    secret = os.getenv("SECRET_KEY", "test-secret-key")
    token = jwt.encode(
        {"username": "testuser", "exp": datetime.now(timezone.utc) + timedelta(hours=1)},
        secret,
        algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}
