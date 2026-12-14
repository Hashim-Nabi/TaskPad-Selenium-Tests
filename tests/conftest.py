"""Shared fixtures: one headless Chrome per test (clean cookies/session), helpers for the TaskPad UI."""
import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000").rstrip("/")
PASSWORD = "Secret#123"


@pytest.fixture
def driver():
    opts = Options()
    opts.binary_location = os.environ.get("CHROME_BIN", "/usr/bin/chromium")
    for a in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage",
              "--disable-gpu", "--window-size=1280,900"):
        opts.add_argument(a)
    drv = webdriver.Chrome(service=Service(os.environ.get("CHROMEDRIVER", "/usr/bin/chromedriver")),
                           options=opts)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, 10)


def unique_email():
    return f"user_{uuid.uuid4().hex[:10]}@test.com"


class App:
    """Small page-object wrapper around the TaskPad pages."""

    def __init__(self, driver):
        self.d = driver
        self.w = WebDriverWait(driver, 10)

    def open(self, path=""):
        self.d.get(f"{BASE_URL}/{path}")

    def fill(self, element_id, value):
        el = self.d.find_element(By.ID, element_id)
        el.clear()
        el.send_keys(value)

    def register(self, name="Test User", email=None, password=PASSWORD, confirm=None):
        email = email or unique_email()
        self.open("register.php")
        self.fill("name", name)
        self.fill("email", email)
        self.fill("password", password)
        self.fill("confirm", password if confirm is None else confirm)
        self.d.find_element(By.ID, "register-btn").click()
        return email

    def login(self, email, password=PASSWORD):
        self.open("index.php")
        self.fill("email", email)
        self.fill("password", password)
        self.d.find_element(By.ID, "login-btn").click()

    def new_user_logged_in(self, name="Test User"):
        email = self.register(name=name)
        self.w.until(EC.presence_of_element_located((By.ID, "success")))
        self.login(email)
        self.w.until(EC.presence_of_element_located((By.ID, "welcome")))
        return email

    def add_task(self, title):
        before = len(self.d.find_elements(By.CSS_SELECTOR, "#task-list li.task"))
        self.fill("task-title", title)
        self.d.find_element(By.ID, "add-btn").click()
        # wait for the page reload that shows the new task (avoids stale-element races)
        self.w.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "#task-list li.task")) == before + 1)

    def task_titles(self):
        return [t.text for t in self.d.find_elements(By.CSS_SELECTOR, "#task-list .title")]


@pytest.fixture
def app(driver):
    return App(driver)
