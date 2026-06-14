import pytest

from bloom_filter import (
    create_bloom_filter,
    add_item,
    check_item,
    get_info,
    estimate_false_positive_rate,
)


def test_inserted_item_is_found():
    bloom = create_bloom_filter(100, 0.01)
    add_item(bloom, "apple")
    assert check_item(bloom, "apple") is True


def test_many_inserted_items_are_found():
    bloom = create_bloom_filter(1000, 0.01)
    words = ["apple", "banana", "orange", "grape", "mango"]

    for word in words:
        add_item(bloom, word)

    for word in words:
        assert check_item(bloom, word) is True


def test_no_false_negatives():
    bloom = create_bloom_filter(500, 0.01)

    words = []
    for i in range(300):
        words.append("word_" + str(i))

    for word in words:
        add_item(bloom, word)

    for word in words:
        assert check_item(bloom, word) is True


def test_empty_filter_returns_false():
    bloom = create_bloom_filter(100, 0.01)
    assert check_item(bloom, "not_inserted") is False


def test_get_info_returns_correct_values():
    bloom = create_bloom_filter(100, 0.01)
    info = get_info(bloom)

    assert info["expected_items"] == 100
    assert info["false_positive_rate"] == 0.01
    assert info["size_bits"] > 0
    assert info["number_of_hashes"] > 0


def test_items_added_counter():
    bloom = create_bloom_filter(100, 0.01)
    add_item(bloom, "a")
    add_item(bloom, "b")
    assert bloom["items_added"] == 2


def test_wrong_expected_items_gives_error():
    with pytest.raises(ValueError):
        create_bloom_filter(0, 0.01)
