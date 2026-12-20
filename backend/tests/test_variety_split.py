import pytest

from scripts.variety_split import DATA, PARTS, audit, partition, read, write_splits


def pair(i, label=1):
    return (f"{i}_front_crop.jpg", f"{i}_back_crop.jpg", str(label))


def test_repository_manifests():
    rows = read(DATA / "labels.csv")
    saved = {k: read(DATA / "splits" / (k + ".csv")) for k in PARTS}
    assert saved == partition(rows)
    result = audit(rows, saved)
    assert not any(result["overlaps"].values())
    assert result["missing"] == result["repeated"] == result["unexpected"] == 0
    assert len(set(result["coverage"][k] for k in PARTS[:3])) == 1


def test_order_independent_and_rare():
    rows = [pair(i) for i in range(3)] + [pair(5, 2), pair(6, 2)]
    parts = partition(rows)
    assert parts == partition(reversed(rows))
    assert [len(parts[k]) for k in PARTS] == [1, 1, 1, 2]


def test_wrong_side_rejected():
    with pytest.raises(ValueError, match="Mismatched"):
        partition([(pair(1)[0], pair(2)[1], "0")])


def test_conflicting_id_rejected():
    with pytest.raises(ValueError, match="Duplicate"):
        partition([pair(4), pair(4, 3)])


def test_no_empty_replacement(tmp_path):
    write_splits([pair(1)], tmp_path)
    with pytest.raises(ValueError, match="Empty"):
        write_splits([], tmp_path)
    assert read(tmp_path / "reserve.csv") == [pair(1)]


def test_detect_old_index_bug():
    rows = [pair(i) for i in range(5)]
    report = audit(rows, {"train": rows[:3], "test": rows[1:3]})
    assert report["overlaps"]["train_test"] == report["missing"] == 2
