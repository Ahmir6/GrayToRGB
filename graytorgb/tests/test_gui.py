from types import SimpleNamespace

from graytorgb.gui import normalize_mousewheel_delta, should_scroll_pool


def test_normalize_mousewheel_delta_returns_negative_step_for_positive_delta() -> None:
    event = SimpleNamespace(delta=120, num=None)

    assert normalize_mousewheel_delta(event) == -1


def test_normalize_mousewheel_delta_returns_positive_step_for_negative_delta() -> None:
    event = SimpleNamespace(delta=-120, num=None)

    assert normalize_mousewheel_delta(event) == 1


def test_normalize_mousewheel_delta_supports_button4_and_button5_events() -> None:
    assert normalize_mousewheel_delta(SimpleNamespace(delta=0, num=4)) == -1
    assert normalize_mousewheel_delta(SimpleNamespace(delta=0, num=5)) == 1


def test_should_scroll_pool_returns_false_when_scroll_region_is_missing() -> None:
    assert should_scroll_pool(None, 180) is False


def test_should_scroll_pool_returns_false_when_content_fits_viewport() -> None:
    assert should_scroll_pool((0, 0, 100, 180), 180) is False


def test_should_scroll_pool_returns_true_when_content_exceeds_viewport() -> None:
    assert should_scroll_pool((0, 0, 100, 320), 180) is True
