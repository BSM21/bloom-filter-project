"""Hash helper functions for the Bloom filter."""

import hashlib


def hash_item(item, seed, size):
    """Return one hash position for one item."""
    text = str(item) + "_" + str(seed)
    text_as_bytes = text.encode("utf-8")

    # sha256 gives a stable hash value on every run
    digest = hashlib.sha256(text_as_bytes).hexdigest()
    number = int(digest, 16)

    return number % size


def generate_hashes(item, number_of_hashes, size):
    """Return all hash positions for one item."""
    positions = []

    for seed in range(number_of_hashes):
        position = hash_item(item, seed, size)
        positions.append(position)

    return positions
