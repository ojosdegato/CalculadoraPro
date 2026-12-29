from core.standard_engine import StandardEngine


def test_memory_store_and_recall() -> None:
    engine = StandardEngine()
    engine.input_digit("4")
    engine.input_digit("2")
    engine.memory_store()
    engine.clear_all()
    engine.memory_recall()
    assert engine.display_text == "42"


def test_memory_add_and_subtract() -> None:
    engine = StandardEngine()
    engine.input_digit("8")
    engine.memory_store()
    engine.input_digit("2")
    engine.memory_add()
    engine.memory_recall()
    assert engine.display_text == "10"
    engine.input_digit("3")
    engine.memory_subtract()
    engine.memory_recall()
    assert engine.display_text == "7"
