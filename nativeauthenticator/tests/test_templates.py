from pathlib import Path
from types import SimpleNamespace

import jupyterhub.app as jh_app
import pytest
from jinja2 import ChoiceLoader, Environment, FileSystemLoader

from ..handlers import TEMPLATE_DIR


@pytest.fixture
def jinja_env():
    jh_data_dir = str(Path(jh_app.DATA_FILES_PATH).resolve())
    return Environment(
        loader=ChoiceLoader(
            [FileSystemLoader([TEMPLATE_DIR]), FileSystemLoader([jh_data_dir])]
        )
    )


def _render_page(jinja_env, user, parsed_scopes):
    template = jinja_env.get_template("page.html")
    return template.render(
        base_url="/hub/",
        prefix="/hub/",
        user=user,
        login_url="/hub/login",
        login_service="login",
        logout_url="/hub/logout",
        static_url=lambda path, **kw: f"/hub/static/{path}",
        version_hash="test",
        services=[],
        parsed_scopes=parsed_scopes,
        expanded_scopes={},
        xsrf="token",
        xsrf_token="token",
        announcement="",
    )


@pytest.mark.parametrize(
    "user,parsed_scopes,expected",
    [
        (
            SimpleNamespace(
                admin=False,
                name="rbac-user",
                spawner=SimpleNamespace(options_form=False),
            ),
            {"admin:users": set()},
            True,
        ),
        (
            SimpleNamespace(
                admin=False,
                name="regular-user",
                spawner=SimpleNamespace(options_form=False),
            ),
            {},
            False,
        ),
        (
            SimpleNamespace(
                admin=True,
                name="admin-user",
                spawner=SimpleNamespace(options_form=False),
            ),
            {},
            True,
        ),
        (None, {}, False),
    ],
)
def test_authorize_users_nav_link_visibility(jinja_env, user, parsed_scopes, expected):
    html = _render_page(jinja_env, user, parsed_scopes)
    assert ('href="/hub/authorize">Authorize Users</a>' in html) is expected
