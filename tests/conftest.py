# =============================================================================
# C O P Y R I G H T
# -----------------------------------------------------------------------------
# Copyright (c) 2019-2023 by Helmut Konrad Schewe. All rights reserved.
# This file is property of Helmut Konrad Schewe. Any unauthorized copy,
# use or distribution is an offensive act against international law and may
# be prosecuted under federal law. Its content is company confidential.
# =============================================================================

import os

import configos
import hoverpower
import pytest
import qvlink
import utilo
import utilotest
import viewo_api.user.create
import viewo_helpdesk
# pylint:disable=W0611
from utilotest import mp
from utilotest import td

import tests
import viewo
import viewo.api.documents
import viewo.app
import viewo.config

pytest_plugins = ['pytester', 'xdist', 'localserver']  # pylint: disable=invalid-name


def pytest_configure():
    tmpdir = utilo.tmpdir(viewo.ROOT)
    shared = utilo.join(tmpdir, 'shared')
    configos.export(
        shared,
        utilo.join(shared, 'todo'),
        utilo.join(shared, 'ready'),
    )
    # TODO: MOVE AFTER UPGRADING CONFIGS
    os.environ['SHARED_TMP'] = utilo.join(shared, 'tmp')
    os.environ[viewo_helpdesk.VIEWO_HELPDESK] = utilo.join(tmpdir, 'helpdesk')
    configos.makedirs()


PACKAGE = viewo.PROCESS

RESOURCES_READY = [
    hoverpower.HOME018_PDF,
    hoverpower.HOME025_PDF,
    hoverpower.MASTER075_PDF,
]
RESOURCES_TODO = [
    hoverpower.DOCU007_PDF,
]

utilotest.setup(viewo.config.API_PREFIX)


@pytest.mark.usefixtures('session')
def pytest_sessionstart():
    hoverpower.run()


def extract_ready(files):
    readypath = hoverpower.generated(folder='ready')
    os.makedirs(readypath, exist_ok=True)
    with utilo.GeorgFork() as fork:
        for path in files:
            fork.fork(
                method=run_queuemo,
                source=path,
                generated=readypath,
            )
    utilo.directory_lock(readypath)


def extract_todo(files):
    todopath = hoverpower.generated(folder='todo')
    os.makedirs(todopath, exist_ok=True)
    with utilo.GeorgFork() as fork:
        for path in files:
            fork.fork(
                method=run_queuemo,
                source=path,
                generated=todopath,
                owner=qvlink.PUBLIC_OWNER,
            )
    utilo.directory_lock(todopath)


def run_queuemo(source, generated, owner=None):
    """Run queuemo to analyze document.

    Keep attentation to valid document/todo-name.
    """
    # 16 accepted document id length, disabled for testing
    todoname = utilo.file_name(utilo.path_parent(source))
    todoname += '_' + utilo.file_name(source)
    workpath = os.path.join(generated, todoname)
    if os.path.exists(workpath):
        return utilo.SUCCESS
    utilo.log(f'generate {workpath}')
    workspace = qvlink.create_todo(
        source,
        todopath=generated,
        todoname=todoname,
        owner=owner,
    )
    # run single queuemo instance in workspace, write output to same workspace
    cmd = f'queuemo_single -i {workspace} -V'
    completed = utilo.run(cmd)
    if completed.returncode:
        utilo.log(utilo.format_completed(completed))
    return completed.returncode


def zfill(text, width, char='0') -> str:
    fillme = max(width - len(text), 0)
    fillme = fillme * char
    return fillme + text


@pytest.fixture
def app(td):  # pylint:disable=W0621
    """Create and configure a new app instance for each test."""
    todo = td.tmpdir.join('todo')
    ready = td.tmpdir.join('ready')
    # create folder
    os.makedirs(todo)
    os.makedirs(ready)
    assert os.path.exists(todo), todo
    assert os.path.exists(ready), ready
    # create the app with common test config
    test_config = {
        'TESTING': True,
        'COMMON': td.tmpdir,
        'TODO': todo,
        'READY': ready,
    }
    # disable tracking in test run # TODO: MOVE TO CONFIG
    viewo.config.VISITORS_TRACKING = False
    application = viewo.app.create_app(config=test_config)
    # ensure to create app context: TODO: THINK ABOUT IT
    with application.app_context():
        yield application


@pytest.fixture
def client(app):  # pylint:disable=W0621
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def test_client(client):  # pylint:disable=W0621
    """A test client for the app."""
    viewo_api.user.create.create_user(
        userid=tests.TEST_USER,
        password=tests.TEST_PASSWORD,
    )
    return client


@pytest.fixture
def user_client(test_client):  # pylint:disable=W0621
    result = tests.post(
        test_client,
        '/login',
        {
            'user': tests.TEST_USER,
            'password': tests.TEST_PASSWORD,
        },
    )
    assert 'Login erfolgreich' in result, result
    # add users email
    tests.api.email_change(test_client)
    return test_client


@pytest.fixture
def payed_client(test_client):  # pylint:disable=W0621
    tests.post(test_client, '/payment', data={
        'choice': 2,
    })


@pytest.fixture
def docclient(client):  # pylint:disable=W0621
    if not utilo.exists(tests.MINIMAL):
        pytest.skip(reason=f'missing: {tests.MINIMAL}')
    result = utilotest.apiupload(client, '/documents', 'file', tests.MINIMAL)
    doc = result['document']
    return client, doc


@pytest.fixture
def findingclient(client):  # pylint:disable=W0621
    if not utilo.exists(hoverpower.generated()):
        pytest.skip(reason='generate data')
    test_config = {
        'COMMON': hoverpower.generated(),
        'TODO': hoverpower.generated(folder='todo'),
        'READY': hoverpower.generated(folder='ready'),
    }
    client.application.config.update(test_config)
    return client


@pytest.fixture
def runner(app):  # pylint:disable=W0621
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()
