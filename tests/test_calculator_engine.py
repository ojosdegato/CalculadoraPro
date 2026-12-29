from core.calculator_engine import CalculatorEngine, CalculatorMode


def test_press_memory_keys_updates_indicator_and_recall() -> None:
    engine = CalculatorEngine()
    engine.press("9")
    engine.press("MS")
    assert engine.memory_indicator == "M"
    engine.press("C")
    engine.press("MR")
    assert engine.display_text == "9"


def test_press_equals_appends_history() -> None:
    engine = CalculatorEngine()
    engine.press("2")
    engine.press("+")
    engine.press("3")
    engine.press("=")
    assert engine.display_text == "5"
    entries = engine.history_entries
    assert len(entries) == 1
    assert entries[0].expression == "2 + 3"


def test_scientific_mode_evaluates_tokens() -> None:
    engine = CalculatorEngine()
    engine.set_mode(CalculatorMode.SCIENTIFIC)
    engine.press("sin")
    engine.press("π")
    engine.press("÷")
    engine.press("2")
    engine.press(")")
    engine.press("+")
    engine.press("2")
    engine.press("^")
    engine.press("3")
    engine.press("=")
    assert engine.display_text.startswith("9")


def test_scientific_mode_degree_toggle_and_factorial_mod() -> None:
    engine = CalculatorEngine()
    engine.set_mode(CalculatorMode.SCIENTIFIC)
    engine.press("DEG/RAD")
    assert engine.scientific_angle_mode_text == "DEG"
    engine.press("sin")
    engine.press("9")
    engine.press("0")
    engine.press(")")
    engine.press("+")
    engine.press("n!")
    engine.press("5")
    engine.press(")")
    engine.press("%")
    engine.press("7")
    engine.press("=")
    assert engine.display_text == "2"


def test_scientific_mode_inverse_and_hyperbolic() -> None:
    engine = CalculatorEngine()
    engine.set_mode(CalculatorMode.SCIENTIFIC)
    engine.press("DEG/RAD")
    engine.press("asin")
    engine.press("1")
    engine.press(")")
    engine.press("+")
    engine.press("cosh")
    engine.press("0")
    engine.press(")")
    engine.press("=")
    assert engine.display_text == "91"


def test_scientific_mode_ans_and_cursor_navigation() -> None:
    engine = CalculatorEngine()
    engine.set_mode(CalculatorMode.SCIENTIFIC)
    engine.press("2")
    engine.press("+")
    engine.press("3")
    engine.press("=")
    engine.press("C")
    engine.press("1")
    engine.press("0")
    engine.press("←")
    engine.press("+")
    engine.press("Ans")
    engine.press("DEL")
    engine.press("=")
    assert engine.display_text == "6"


def test_scientific_mode_exp_and_precision() -> None:
    engine = CalculatorEngine()
    engine.set_mode(CalculatorMode.SCIENTIFIC)
    engine.set_scientific_display_precision(8)
    engine.press("1")
    engine.press("Exp")
    engine.press("3")
    engine.press("+")
    engine.press("2")
    engine.press("=")
    assert engine.display_text == "1002"


def test_percent_depends_on_pending_operator():
    for keys, expected in (("200×10%=", "20"), ("200÷10%=", "2000"),
                           ("200+10%=", "220"), ("200-10%=", "180")):
        engine = CalculatorEngine()
        for key in keys:
            engine.press(key)
        assert engine.display_text == expected


def test_chaining_preserves_precision_after_equals():
    engine = CalculatorEngine()
    for key in "1÷3=×3=":
        engine.press(key)
    assert engine.display_text == "1"
