"""Selenium tests for the Notes web app (CSC336 Assignment 3).

Runs inside the `tests` container on the same Compose network as the
deployed app. The app is reached at APP_URL (http://web:5000) and the
browser is the `selenium` service (standalone Chrome) at SELENIUM_URL.
Run: pytest -v --junitxml=/reports/report.xml
"""
import os
import time
import urllib.request
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

APP_URL = os.environ.get("APP_URL", "http://web:5000")
SELENIUM_URL = os.environ.get("SELENIUM_URL", "http://selenium:4444/wd/hub")


def wait_for_app(timeout=60):
    """Wait until the deployed app answers /health before testing."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(APP_URL + "/health", timeout=5) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(2)
    raise RuntimeError(f"App did not become healthy at {APP_URL}")


@pytest.fixture(scope="session", autouse=True)
def app_ready():
    wait_for_app()


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    drv = webdriver.Remote(command_executor=SELENIUM_URL, options=options)
    yield drv
    drv.quit()


def test_home_page_loads(driver):
    """Test 1: the home page loads and shows the Notes App with its form."""
    driver.get(APP_URL)
    WebDriverWait(driver, 15).until(EC.title_contains("Notes App"))
    assert "Notes App" in driver.title
    assert driver.find_element(By.CSS_SELECTOR, "form.add")
    assert driver.find_element(By.NAME, "title")
    assert driver.find_element(By.NAME, "content")
    assert driver.find_element(By.XPATH, "//button[text()='Add Note']")


def test_add_note(driver):
    """Test 2: adding a note through the form shows it on the home page."""
    title = "JenkinsTest-" + uuid.uuid4().hex[:8]
    driver.get(APP_URL)
    WebDriverWait(driver, 15).until(EC.title_contains("Notes App"))
    driver.find_element(By.NAME, "title").send_keys(title)
    driver.find_element(By.NAME, "content").send_keys("Added by the Selenium test.")
    driver.find_element(By.XPATH, "//button[text()='Add Note']").click()
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.XPATH, f"//h3[text()='{title}']")))
    assert title in driver.page_source


def test_health_endpoint():
    """Test 3: the /health endpoint answers OK (app + database reachable)."""
    with urllib.request.urlopen(APP_URL + "/health", timeout=10) as r:
        assert r.status == 200
        assert r.read().decode().strip() == "OK"
