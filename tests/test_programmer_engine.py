from core.programmer_engine import ProgrammerEngine


def test_programmer_engine_base_conversion() -> None:
    engine = ProgrammerEngine()
    assert engine.convert_base("FF", 16, 10) == "255"
    assert engine.convert_base("255", 10, 16) == "FF"


def test_programmer_engine_rotate_with_carry() -> None:
    engine = ProgrammerEngine()
    engine.set_word_size(8)
    left = engine.rotate_left_with_carry(0b10000001, 1)
    assert left == 0b00000010
    assert engine.carry_flag == 1
    right = engine.rotate_right_with_carry(left, 1)
    assert right == 0b10000001
