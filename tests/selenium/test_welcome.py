# =============================================================================
# C O P Y R I G H T
# -----------------------------------------------------------------------------
# Copyright (c) 2021-2023 by Helmut Konrad Schewe. All rights reserved.
# This file is property of Helmut Konrad Schewe. Any unauthorized copy,
# use or distribution is an offensive act against international law and may
# be prosecuted under federal law. Its content is company confidential.
# =============================================================================

import pytest
import utilotest

from selenium.webdriver.common.by import By
from tests.selenium.utils import text_inclass

FORM = 'form-group'


@pytest.mark.xfail(reason='investigate later')
@utilotest.displayed
def test_upload_switch(driver, base_url):
    """Ensure that changing user source works. First selenium test ;)."""
    driver.get(base_url)
    driver.find_element(By.LINK_TEXT, 'Home').click()
    assert not text_inclass('Webadresse oder Cloudspeicher:', FORM, driver)
    # URL
    driver.find_element(By.ID, 'profile-tab').click()
    assert text_inclass('Webadresse oder Cloudspeicher:', FORM, driver)

    driver.find_element(By.PARTIAL_LINK_TEXT, 'Lokale Datei').click()
    assert text_inclass('Wählen Sie Ihr PDF Dokument aus:', FORM, driver)
