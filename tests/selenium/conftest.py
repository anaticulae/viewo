# =============================================================================
# C O P Y R I G H T
# -----------------------------------------------------------------------------
# Copyright (c) 2021-2023 by Helmut Konrad Schewe. All rights reserved.
# This file is property of Helmut Konrad Schewe. Any unauthorized copy,
# use or distribution is an offensive act against international law and may
# be prosecuted under federal law. Its content is company confidential.
# =============================================================================

import contextlib
import threading
import time

import pytest
import utilo
from viewvisitor import base_url  # pylint: disable=unused-import
from viewvisitor import driver  # pylint: disable=unused-import


def viewo_start(port):
    cmd = f'viewo --host localhost --port {port}'
    completed = utilo.run(cmd, expect=143)
    assert completed.returncode == 143


def viewo_shutdown():
    content = utilo.run('ps -W').stdout
    for line in content.splitlines():
        if 'viewo' not in line:
            continue
        pid = line.split()[0]
        # TODO: WINDOWS
        utilo.run(f'KILL -f {pid}')


LOCK = threading.Lock()
COUNTER = 4300


@contextlib.contextmanager
def newport():
    with LOCK:
        global COUNTER  # pylint:disable=global-statement
        COUNTER += 1
        yield COUNTER


@pytest.fixture(scope='session')
def webview():
    with newport() as port:
        runner = threading.Thread(target=viewo_start, args=(port,))
        runner.start()
    try:
        # wait for startup
        time.sleep(1)
        yield f'http://localhost:{port}/'
    except Exception as error:
        raise error from None


@pytest.mark.usefixtures('session')
def pytest_sessionstart():
    # remove old running instances
    viewo_shutdown()
