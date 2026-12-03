# =============================================================================
# C O P Y R I G H T
# -----------------------------------------------------------------------------
# Copyright (c) 2021-2023 by Helmut Konrad Schewe. All rights reserved.
# This file is property of Helmut Konrad Schewe. Any unauthorized copy,
# use or distribution is an offensive act against international law and may
# be prosecuted under federal law. Its content is company confidential.
# =============================================================================

from selenium.webdriver.common.by import By


def text_inclass(text, class_, driver):
    components = driver.find_elements(By.CLASS_NAME, class_)
    selected = [text in item.text for item in components]
    return any(selected)
