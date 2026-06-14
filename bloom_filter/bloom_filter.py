"""Bloom filter implemented with plain functions and a plain dict."""

import math

from .hash_functions import generate_hashes


def calculate_size(expected_items, false_positive_rate):
    numerator = -expected_items * math.log(false_positive_rate)
    denominator = math.log(2) ** 2
    return math.ceil(numerator / denominator)


def calculate_number_of_hashes(size, expected_items):
    value = (size / expected_items) * math.log(2)
    return max(1, round(value))


def create_bloom_filter(expected_items, false_positive_rate):
    if expected_items <= 0:
        raise ValueError("expected_items must be greater than 0")
    if false_positive_rate <= 0 or false_positive_rate >= 1:
        raise ValueError("false_positive_rate must be between 0 and 1")

    size = calculate_size(expected_items, false_positive_rate)
    number_of_hashes = calculate_number_of_hashes(size, expected_items)

    bloom = {
        "expected_items": expected_items,
        "false_positive_rate": false_positive_rate,
        "size": size,
        "number_of_hashes": number_of_hashes,
        "bit_array": [0] * size,
        "items_added": 0,
    }

    return bloom
