"""Integration tests for the Streamlit UI using AppTest."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_dashboard_loads_sample_portfolio_without_errors() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception
    assert len(at.dataframe) >= 1


def test_navigation_across_all_pages() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    for page_name in [
        "Add Stock",
        "Manage Holdings",
        "Export & Reports",
        "Market Prices & Guide",
        "Dashboard",
    ]:
        at.sidebar.radio[0].set_value(page_name).run()
        assert not at.exception


def test_add_custom_stock_edit_and_delete_flow() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Navigate to Add Stock -> Custom Stock
    at.sidebar.radio[0].set_value("Add Stock").run()
    at.main.radio[0].set_value("Custom Stock").run()

    # Fill custom stock form inputs
    at.main.text_input[0].set_value("IBM")
    at.main.text_input[1].set_value("10")
    at.main.text_input[2].set_value("International Business Machines")
    at.main.text_input[3].set_value("210.00")
    at.main.text_input[4].set_value("225.00")
    at.main.button[0].click().run()
    assert not at.exception
    assert any("IBM" in msg.value for msg in at.success)

    # Verify invalid input triggers clean validation error without crashing
    at.main.text_input[0].set_value("IBM")
    at.main.text_input[1].set_value("-5")
    at.main.text_input[2].set_value("IBM")
    at.main.text_input[3].set_value("200")
    at.main.button[0].click().run()
    assert not at.exception
    assert len(at.error) >= 1

    # Navigate to Manage Holdings, verify IBM is selectable, edit it, and delete it
    at.sidebar.radio[0].set_value("Manage Holdings").run()
    assert not at.exception
    assert "IBM" in at.main.selectbox[0].options

    at.main.selectbox[0].set_value("IBM").run()
    at.main.text_input[1].set_value("15")  # Update quantity
    at.main.button[2].click().run()  # Save Changes form submit button
    assert not at.exception
    assert any("Updated **IBM**" in msg.value for msg in at.success)

    # Confirm and delete IBM
    at.main.checkbox[0].check().run()
    at.main.button[1].click().run()
    assert not at.exception
    assert any("Removed **IBM**" in msg.value for msg in at.success)
    assert "IBM" not in at.main.selectbox[0].options
