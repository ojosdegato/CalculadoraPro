from core.scientific_engine import ScientificEngine


def test_scientific_engine_evaluates_expression() -> None:
    engine = ScientificEngine()
    engine.append_token("sin(pi/2)+2^3")
    result = engine.evaluate_current()
    assert result.startswith("9")


def test_scientific_engine_backspace() -> None:
    engine = ScientificEngine()
    engine.append_token("12")
    engine.backspace()
    assert engine.display_text == "1"


def test_scientific_engine_degree_mode() -> None:
    engine = ScientificEngine()
    engine.toggle_angle_mode()
    engine.append_token("sin(90)")
    result = engine.evaluate_current()
    assert result.startswith("1")


def test_scientific_engine_ans_token() -> None:
    engine = ScientificEngine()
    engine.append_token("2+3")
    engine.evaluate_current()
    engine.clear_all()
    engine.append_token("ans*2")
    result = engine.evaluate_current()
    assert result == "10"


def test_scientific_engine_cursor_editing() -> None:
    engine = ScientificEngine()
    engine.append_token("13")
    engine.move_cursor_left()
    engine.append_token("2")
    engine.move_cursor_right()
    engine.delete()
    assert engine.display_text == "123"


def test_scientific_engine_precision_configuration() -> None:
    engine = ScientificEngine()
    engine.set_display_precision(8)
    engine.append_token("1÷3")
    result = engine.evaluate_current()
    assert result.startswith("0.33333333")


def test_scientific_engine_dms_conversion() -> None:
    engine = ScientificEngine()
    engine.append_token("12.5")
    dms = engine.convert_current_to_dms()
    assert dms == "12°30'00.00\""
