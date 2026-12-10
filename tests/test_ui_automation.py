from pathlib import Path
from pytest import fixture
from playwright.sync_api import Page, expect

BASE_URL = "https://the-internet.herokuapp.com"
@fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "no_viewport": True
    }

@fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {
        **browser_type_launch_args,
        "args": ["--start-maximized"]
    }


# Test Case 1: Homepage
def test_homepage(page: Page):
    page.goto(BASE_URL)

    assert page.title() == "The Internet"
    expect(page.locator("h1")).to_contain_text("Welcome to the-internet")

    links = page.locator("#content ul li a")
    assert links.count() > 0


# Test Case 2: Login with invalid password
def test_invalid_login(page: Page):
    page.goto(BASE_URL + "/login")

    page.locator("#username").fill("tomsmith")
    page.locator("#password").fill("wrong123")
    page.locator("button[type='submit']").click()

    assert "/login" in page.url
    expect(page.locator("#flash")).to_contain_text("Your password is invalid!")


# Test Case 3: Login with valid credentials
def test_valid_login(page: Page):
    page.goto(BASE_URL + "/login")

    page.locator("#username").fill("tomsmith")
    page.locator("#password").fill("SuperSecretPassword!")
    page.locator("button[type='submit']").click()

    assert "/secure" in page.url
    expect(page.locator("#flash")).to_contain_text("You logged into a secure area!")
    expect(page.locator("a[href='/logout']")).to_be_visible()


# Test Case 4: Logout
def test_logout(page: Page):
    page.goto(BASE_URL + "/login")

    page.locator("#username").fill("tomsmith")
    page.locator("#password").fill("SuperSecretPassword!")
    page.locator("button[type='submit']").click()

    page.locator("a[href='/logout']").click()

    assert "/login" in page.url
    expect(page.locator("#flash")).to_contain_text("You logged out of the secure area!")


# Test Case 5: Checkboxes
def test_checkboxes(page: Page):
    page.goto(BASE_URL + "/checkboxes")

    checkbox1 = page.locator("input[type='checkbox']").nth(0)
    checkbox2 = page.locator("input[type='checkbox']").nth(1)


    assert checkbox1.is_checked() is False
    assert checkbox2.is_checked() is True

    checkbox1.click()
    checkbox2.click()

  
    assert checkbox1.is_checked() is True
    assert checkbox2.is_checked() is False


# Test Case 6: Dropdown
def test_dropdown(page: Page):
    page.goto(BASE_URL + "/dropdown")

    dropdown = page.locator("#dropdown")
    dropdown.select_option("2")

    assert dropdown.input_value() == "2"
    assert dropdown.locator("option:checked").inner_text() == "Option 2"

    assert dropdown.locator("option").nth(0).is_disabled()


# Test Case 7: Add and Remove Elements
def test_add_remove_elements(page: Page):
    page.goto(BASE_URL + "/add_remove_elements/")

    add_button = page.locator("button[onclick='addElement()']")
    delete_buttons = page.locator(".added-manually")

    for i in range(5):
        add_button.click()

    assert delete_buttons.count() == 5

    for i in range(2):
        delete_buttons.first.click()

    assert delete_buttons.count() == 3



# Test Case 8: Dynamic Loading
def test_dynamic_loading(page: Page):
    page.goto(BASE_URL + "/dynamic_loading/1")

    page.locator("#start button").click()

    expect(page.locator("#loading")).to_be_visible()

    expect(page.locator("#loading")).to_be_hidden(timeout=15000)

    expect(page.locator("#finish h4")).to_have_text("Hello World!")



# Test Case 9: Dynamic Controls
def test_dynamic_controls(page: Page):
    page.goto(BASE_URL + "/dynamic_controls")

    page.locator("#checkbox-example button").click()

    expect(page.locator("#checkbox")).to_have_count(0)
    expect(page.locator("#message")).to_have_text("It's gone!")


    input_field = page.locator("#input-example input")
    page.locator("#input-example button").click()

    expect(input_field).to_be_enabled()
    expect(page.locator("#message")).to_have_text("It's enabled!")

    input_field.fill("Selenium")

    assert input_field.input_value() == "Selenium"



# Test Case 10: JavaScript Alert
def test_javascript_alert(page: Page):
    page.goto(BASE_URL + "/javascript_alerts")

    def handle_alert(dialog):
        assert dialog.message == "I am a JS Alert"
        dialog.accept()

    page.once("dialog", handle_alert)

    page.locator("button[onclick='jsAlert()']").click()

    expect(page.locator("#result")).to_have_text(
        "You successfully clicked an alert"
    )


# Test Case 11: JavaScript Confirm - Cancel
def test_javascript_confirm(page: Page):
    page.goto(BASE_URL + "/javascript_alerts")

    def handle_confirm(dialog):
        assert dialog.message == "I am a JS Confirm"
        dialog.dismiss()

    page.once("dialog", handle_confirm)

    page.locator("button[onclick='jsConfirm()']").click()

    expect(page.locator("#result")).to_have_text("You clicked: Cancel")


# Test Case 12: JavaScript Prompt
def test_javascript_prompt(page: Page):
    page.goto(BASE_URL + "/javascript_alerts")

    def handle_prompt(dialog):
        assert dialog.message == "I am a JS prompt"
        dialog.accept("Selenium")

    page.once("dialog", handle_prompt)

    page.locator("button[onclick='jsPrompt()']").click()

    expect(page.locator("#result")).to_have_text("You entered: Selenium")



# Test Case 13: Nested Frames
def test_nested_frames(page: Page):
    page.goto(BASE_URL + "/nested_frames")

    middle_frame = page.frame_locator("frame[name='frame-bottom']").frame_locator("body")

    top_frame = page.frame_locator("frame[name='frame-top']")
    middle_text = top_frame.frame_locator("frame[name='frame-middle']").locator("body")

    expect(middle_text).to_have_text("MIDDLE")

    bottom_frame = page.frame_locator("frame[name='frame-bottom']").locator("body")

    expect(bottom_frame).to_have_text("BOTTOM")



# Test Case 14: Multiple Windows
def test_multiple_windows(page: Page):
    page.goto(BASE_URL + "/windows")


    with page.expect_popup() as popup_info:
        page.locator("a[href='/windows/new']").click()

    new_page = popup_info.value

    expect(new_page.locator("h3")).to_have_text("New Window")
    assert len(page.context.pages) == 2

    new_page.close()

    assert len(page.context.pages) == 1
    expect(page.locator("h3")).to_have_text("Opening a new window")


# Test Case 15: Mouse Hover
def test_mouse_hover(page: Page):
    page.goto(BASE_URL + "/hovers")

    first_avatar = page.locator(".figure").nth(0)

    expect(first_avatar.locator(".figcaption")).to_be_hidden()

    first_avatar.hover()

    expect(first_avatar.locator(".figcaption")).to_be_visible()
    expect(first_avatar.locator("h5")).to_have_text("name: user1")
    expect(first_avatar.get_by_role("link", name="View profile")).to_be_visible()


# Test Case 16: Drag and Drop
def test_drag_and_drop(page: Page):
    page.goto(BASE_URL + "/drag_and_drop")

    block_a = page.locator("#column-a")
    block_b = page.locator("#column-b")

    block_a.drag_to(block_b)

    expect(page.locator("#column-a header")).to_have_text("B")
    expect(page.locator("#column-b header")).to_have_text("A")


# Test Case 17: Keyboard Presses
def test_key_presses(page: Page):
    page.goto(BASE_URL + "/key_presses")

    input_field = page.locator("#target")
    input_field.click()

    input_field.press("Escape")
    expect(page.locator("#result")).to_have_text("You entered: ESCAPE")

    input_field.press("Tab")
    expect(page.locator("#result")).to_have_text("You entered: TAB")


# Test Case 18: Table Sorting
def test_table_sorting(page: Page):
    page.goto(BASE_URL + "/tables")

    table = page.locator("#table1")
    conway_row = table.locator("tbody tr").filter(
        has=page.get_by_role("cell", name="Conway", exact=True)
    )

    assert conway_row.locator("td").nth(1).inner_text() == "Tim"
    assert conway_row.locator("td").nth(2).inner_text() == "tconway@earthlink.net"
    assert conway_row.locator("td").nth(3).inner_text() == "$50.00"

    table.locator("th").filter(has_text="Last Name").click()

    last_names = table.locator("tbody tr td:first-child").all_inner_texts()

    assert last_names == ["Bach", "Conway", "Doe", "Smith"]


# Test Case 19: File Upload
def test_file_upload(page: Page):
    page.goto(BASE_URL + "/upload")

    file_path = Path(__file__).resolve().parent.parent / "test_upload.txt"

    page.locator("#file-upload").set_input_files(str(file_path))
    page.locator("#file-submit").click()

    expect(page.locator("h3")).to_have_text("File Uploaded!")
    expect(page.locator("#uploaded-files")).to_have_text("test_upload.txt")


# Test Case 20: Broken Images
def test_broken_images(page: Page):
    page.goto(BASE_URL + "/broken_images")

    images = page.locator("img")

    image_results = images.evaluate_all(
        "(imgs) => imgs.map(img => ({src: img.src, broken: img.naturalWidth === 0}))"
    )

    broken_images = [img for img in image_results if img["broken"]]
    valid_images = [img for img in image_results if not img["broken"]]

    assert len(image_results) == 4
    assert len(broken_images) == 2
    assert len(valid_images) == 2

    print("Broken images:", broken_images)

    screenshot_folder = Path(__file__).resolve().parent.parent / "screenshots"
    screenshot_folder.mkdir(exist_ok=True)

    page.screenshot(
        path=str(screenshot_folder / "broken_images.png"),
        full_page=True
    )