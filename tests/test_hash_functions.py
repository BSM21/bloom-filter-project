from bloom_filter.hash_functions import generate_hashes, hash_item


def test_one_hash_is_inside_range():
    size = 100
    position = hash_item("apple", seed=0, size=size)
    assert position >= 0
    assert position < size


def test_many_hashes_are_inside_range():
    size = 1000
    positions = generate_hashes("apple", number_of_hashes=5, size=size)
    for position in positions:
        assert position >= 0
        assert position < size


def test_number_of_hashes_is_correct():
    positions = generate_hashes("apple", number_of_hashes=7, size=1000)
    assert len(positions) == 7


def test_same_item_gives_same_positions():
    first = generate_hashes("apple", number_of_hashes=5, size=1000)
    second = generate_hashes("apple", number_of_hashes=5, size=1000)
    assert first == second


def test_different_items_give_different_positions():
    positions_a = generate_hashes("apple", number_of_hashes=5, size=1000)
    positions_b = generate_hashes("banana", number_of_hashes=5, size=1000)
    assert positions_a != positions_b
