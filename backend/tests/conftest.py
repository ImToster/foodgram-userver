import pytest
import pytest_userver.config

from pytest_userver import s3api
from testsuite.databases.pgsql import control, discover

from tests.api import Api
from tests.config import MEDIA_BUCKET, MEDIA_PUBLIC_URL
from tests.factories import DEFAULT_RECIPE, DEFAULT_USER, OTHER_USER
from tests.models import AuthorizedUser, Recipe, User

# The backend talks to S3 in path-style (``/mds-s3/<bucket>/<key>``), matching
# MinIO behind nginx. The stock mock derives the bucket from the Host header and
# assumes virtual-host style, so teach it to read the bucket from the path.
def _bucket_from_path(self, request):
    path = request.path[len(self._base_url) + 1 :]
    return path.partition("/")[0]


def _key_from_path(self, request):
    path = request.path[len(self._base_url) + 1 :]
    return path.partition("/")[2]


s3api.S3HandleMock._get_bucket_name = _bucket_from_path
s3api.S3HandleMock._extract_key = _key_from_path

pytest_plugins = [
    "pytest_userver.plugins.core",
    "pytest_userver.plugins.postgresql",
    "pytest_userver.plugins.s3api",
]

# testsuite creates test databases with LC_COLLATE=C, while production runs
# en_US.utf8. Patch the template so case-insensitive search and sorting behave
# the same way in tests.
control.CREATE_DATABASE_TEMPLATE = """
CREATE DATABASE "{}" WITH TEMPLATE = template0
ENCODING='UTF8' LC_COLLATE='en_US.utf8' LC_CTYPE='en_US.utf8'
"""


@pytest.fixture(scope="session")
def initial_data_path(service_source_dir):
    return [service_source_dir / "tests" / "data"]


@pytest.fixture(scope="session")
@pytest_userver.config.patch
def userver_s3_mock(mockserver_info):
    def _do_patch(config_yaml, config_vars):
        components = config_yaml["components_manager"]["components"]
        storage = components["media-storage"]
        storage["url"] = mockserver_info.url("/mds-s3")
        storage["bucket"] = MEDIA_BUCKET
        storage["public-url"] = MEDIA_PUBLIC_URL

    return _do_patch


@pytest.fixture(scope="session")
def pgsql_local(service_source_dir, pgsql_local_create):
    databases = discover.find_schemas(
        "test",
        [service_source_dir / "postgresql" / "schemas"],
    )
    return pgsql_local_create(list(databases.values()))


@pytest.fixture
def api(service_client):
    return Api(service_client)


@pytest.fixture
def create_user(api):
    async def _create(**overrides):
        payload = {**DEFAULT_USER, **overrides}
        response = await api.register(payload)
        assert response.status == 201, response

        login = await api.login(
            {"email": payload["email"], "password": payload["password"]}
        )
        assert login.status == 200, login

        return AuthorizedUser.from_user(
            User.from_json(response.json),
            password=payload["password"],
            token=login.json["auth_token"],
        )

    return _create


@pytest.fixture
async def user(create_user):
    return await create_user()


@pytest.fixture
async def other_user(create_user):
    return await create_user(**OTHER_USER)


@pytest.fixture
def create_recipe(api):
    async def _create(author, **overrides):
        payload = {**DEFAULT_RECIPE, **overrides}
        response = await api.create_recipe(author.token, payload)
        assert response.status == 201, response
        return Recipe.from_json(response.json)

    return _create
