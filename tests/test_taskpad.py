"""20 Selenium UI tests for TaskPad (PHP + MySQL).  Student: FA23-BDS-057"""
import json

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import BASE_URL, PASSWORD, unique_email


# ---------------------------------------------------------------- login page
def test_01_login_page_title(app):
    app.open("index.php")
    assert "Login" in app.d.title


def test_02_login_form_elements_present(app):
    app.open("index.php")
    for element_id in ("email", "password", "login-btn"):
        assert app.d.find_element(By.ID, element_id).is_displayed()


def test_03_roll_number_visible_on_login_page(app):
    app.open("index.php")
    assert "FA23-BDS-057" in app.d.find_element(By.ID, "roll-no").text


def test_04_register_link_opens_registration_page(app):
    app.open("index.php")
    app.d.find_element(By.ID, "register-link").click()
    assert app.d.current_url.endswith("register.php")
    assert app.d.find_element(By.ID, "page-title").text == "Create account"


def test_05_login_with_unknown_user_shows_error(app):
    app.login(unique_email(), "wrong-pass")
    assert "Invalid email or password" in app.d.find_element(By.ID, "error").text


def test_06_login_with_empty_fields_is_blocked(app):
    app.open("index.php")
    app.d.find_element(By.ID, "login-btn").click()     # HTML5 'required' stops the submit
    assert app.d.current_url.endswith("index.php")
    assert not app.d.find_elements(By.ID, "welcome")


# ------------------------------------------------------------- registration
def test_07_register_new_user_success(app):
    app.register()
    app.w.until(EC.presence_of_element_located((By.ID, "success")))
    assert "Account created" in app.d.find_element(By.ID, "success").text


def test_08_register_password_mismatch(app):
    app.register(confirm="different")
    assert "Passwords do not match" in app.d.find_element(By.ID, "error").text


def test_09_register_short_password(app):
    app.register(password="123", confirm="123")
    assert "at least 6 characters" in app.d.find_element(By.ID, "error").text


def test_10_register_missing_name(app):
    app.register(name="")
    assert "All fields are required" in app.d.find_element(By.ID, "error").text


def test_11_register_duplicate_email(app):
    email = app.register()
    app.w.until(EC.presence_of_element_located((By.ID, "success")))
    app.register(email=email)
    assert "already registered" in app.d.find_element(By.ID, "error").text


# ---------------------------------------------------------------- dashboard
def test_12_dashboard_requires_login(app):
    app.open("dashboard.php")
    assert app.d.current_url.endswith("index.php")


def test_13_valid_login_shows_welcome_with_name(app):
    app.new_user_logged_in(name="Hashim")
    assert app.d.current_url.endswith("dashboard.php")
    assert "Welcome, Hashim" in app.d.find_element(By.ID, "welcome").text


def test_14_add_task_appears_in_list(app):
    app.new_user_logged_in()
    app.add_task("Write Jenkinsfile")
    assert app.task_titles() == ["Write Jenkinsfile"]


def test_15_add_multiple_tasks_updates_counter(app):
    app.new_user_logged_in()
    for t in ("one", "two", "three"):
        app.add_task(t)
    assert app.d.find_element(By.ID, "total").text == "3"
    assert app.task_titles() == ["one", "two", "three"]


def test_16_empty_task_is_rejected(app):
    app.new_user_logged_in()
    app.d.find_element(By.ID, "add-btn").click()
    assert "cannot be empty" in app.d.find_element(By.ID, "error").text
    assert app.task_titles() == []


def test_17_mark_task_done(app):
    app.new_user_logged_in()
    app.add_task("finish report")
    app.d.find_element(By.CSS_SELECTOR, ".toggle-btn").click()
    app.w.until(EC.text_to_be_present_in_element((By.ID, "done-count"), "1"))
    assert "done" in app.d.find_element(By.CSS_SELECTOR, "li.task").get_attribute("class")


def test_18_delete_task(app):
    app.new_user_logged_in()
    app.add_task("temporary")
    app.d.find_element(By.CSS_SELECTOR, ".delete-btn").click()
    app.w.until(EC.text_to_be_present_in_element((By.ID, "total"), "0"))
    assert app.task_titles() == []


def test_19_tasks_persist_in_database_after_relogin(app):
    email = app.new_user_logged_in()
    app.add_task("stored in MySQL")
    app.d.find_element(By.ID, "logout-link").click()
    app.login(email)
    app.w.until(EC.presence_of_element_located((By.ID, "task-list")))
    assert app.task_titles() == ["stored in MySQL"]


def test_20_logout_ends_session(app):
    app.new_user_logged_in()
    app.d.find_element(By.ID, "logout-link").click()
    assert "logged out" in app.d.find_element(By.ID, "loggedout").text
    app.open("dashboard.php")
    assert app.d.current_url.endswith("index.php")


def test_21_health_endpoint_reports_db_up(app):
    app.open("health.php")
    body = json.loads(app.d.find_element(By.TAG_NAME, "body").text)
    assert body["status"] == "ok" and body["db"] == "up"
