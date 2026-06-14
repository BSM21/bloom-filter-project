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


def test_hashes_work_for_words():
    words = ["apple", "banana", "computer", "university", "bloom", "filter"]
    for word in words:
        positions = generate_hashes(word, number_of_hashes=4, size=500)
        assert len(positions) == 4
        for p in positions:
            assert p >= 0
            assert p < 500


def test_hashes_work_for_dna_strings():
    dna_strings = ["ATCGTA", "GGGCTA", "TTACGA", "CGTAAA", "AACCTT", "GGTTAC"]
    for dna in dna_strings:
        positions = generate_hashes(dna, number_of_hashes=4, size=500)
        assert len(positions) == 4
        for p in positions:
            assert p >= 0
            assert p < 500


def test_hashes_work_for_random_strings():
    strings = ["x8aKq2", "p9Lm01", "zZ771a", "abcXYZ", "Qr93mP", "Lk72Ws"]
    for text in strings:
        positions = generate_hashes(text, number_of_hashes=4, size=500)
        assert len(positions) == 4
        for p in positions:
            assert p >= 0
            assert p < 500


def test_hash_distribution_is_spread_for_words():
    size = 1000
    all_positions = set()
    words = [
        "apple", "banana", "cherry", "date", "elderberry",
        "fig", "grape", "honeydew", "kiwi", "lemon",
        "mango", "nectarine", "orange", "papaya",
    ]
    for word in words:
        positions = generate_hashes(word, number_of_hashes=5, size=size)
        for p in positions:
            all_positions.add(p)

    assert len(all_positions) > 40


def test_hash_distribution_is_spread_for_dna():
    size = 1000
    all_positions = set()
    dna_strings = [
        "ATCG", "GCTA", "TTAC", "CGTA", "AACG", "TGCA",
        "GATT", "ACGT", "CATG", "TAGC", "ATGC", "CGAT",
    ]
    for dna in dna_strings:
        positions = generate_hashes(dna, number_of_hashes=5, size=size)
        for p in positions:
            all_positions.add(p)

    assert len(all_positions) > 40


def test_hash_distribution_is_spread_for_random_strings():
    size = 1000
    all_positions = set()
    random_strings = [
        "x8aKq2", "p9Lm01", "zZ771a", "abcXYZ",
        "Qr93mP", "Lk72Ws", "nN44vV", "Jh11sS",
        "Rp22xX", "Mm55kK",
    ]
    for text in random_strings:
        positions = generate_hashes(text, number_of_hashes=5, size=size)
        for p in positions:
            all_positions.add(p)

    assert len(all_positions) > 30
