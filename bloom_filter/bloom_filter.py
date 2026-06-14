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


def add_item(bloom, item):
    positions = generate_hashes(item, bloom["number_of_hashes"], bloom["size"])

    for position in positions:
        bloom["bit_array"][position] = 1

    bloom["items_added"] = bloom["items_added"] + 1


def check_item(bloom, item):
    positions = generate_hashes(item, bloom["number_of_hashes"], bloom["size"])

    for position in positions:
        if bloom["bit_array"][position] == 0:
            return False

    return True


def count_set_bits(bloom):
    return sum(bloom["bit_array"])


def estimate_false_positive_rate(bloom):
    k = bloom["number_of_hashes"]
    m = bloom["size"]
    n = bloom["items_added"]

    return (1 - math.exp((-k * n) / m)) ** k


def memory_bits(bloom):
    return bloom["size"]


def memory_bytes(bloom):
    return bloom["size"] / 8


def get_info(bloom):
    return {
        "expected_items": bloom["expected_items"],
        "false_positive_rate": bloom["false_positive_rate"],
        "size_bits": bloom["size"],
        "number_of_hashes": bloom["number_of_hashes"],
        "items_added": bloom["items_added"],
        "set_bits": count_set_bits(bloom),
    }
