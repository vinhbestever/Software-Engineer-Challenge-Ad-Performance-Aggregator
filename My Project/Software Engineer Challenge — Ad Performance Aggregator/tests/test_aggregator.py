import csv
import os
import tempfile

from aggregator import (
    CampaignStats,
    aggregate_csv,
    write_csv,
)


def create_temp_csv(rows):
    tmp = tempfile.NamedTemporaryFile(
        delete=False,
        mode="w",
        newline="",
        encoding="utf-8",
    )
    writer = csv.writer(tmp)
    writer.writerow([
        "campaign_id",
        "date",
        "impressions",
        "clicks",
        "spend",
        "conversions",
    ])
    writer.writerows(rows)
    tmp.close()
    return tmp.name


# CampaignStats unit tests
def test_ctr_calculation():
    s = CampaignStats()
    s.impressions = 1000
    s.clicks = 50
    assert s.ctr() == 0.05


def test_ctr_zero_impressions():
    s = CampaignStats()
    s.impressions = 0
    s.clicks = 10
    assert s.ctr() == 0.0


def test_cpa_calculation():
    s = CampaignStats()
    s.spend = 200.0
    s.conversions = 10
    assert s.cpa() == 20.0


def test_cpa_zero_conversions():
    s = CampaignStats()
    s.spend = 200.0
    s.conversions = 0
    assert s.cpa() is None


# Aggregation tests
def test_aggregate_csv_basic():
    rows = [
        ["CMP001", "2025-01-01", 1000, 50, 20.0, 5],
        ["CMP001", "2025-01-02", 2000, 70, 30.0, 10],
        ["CMP002", "2025-01-01", 500, 10, 5.0, 1],
    ]

    csv_path = create_temp_csv(rows)

    stats = aggregate_csv(csv_path)

    os.unlink(csv_path)

    assert len(stats) == 2

    cmp1 = stats["CMP001"]
    assert cmp1.impressions == 3000
    assert cmp1.clicks == 120
    assert cmp1.spend == 50.0
    assert cmp1.conversions == 15

    cmp2 = stats["CMP002"]
    assert cmp2.impressions == 500
    assert cmp2.clicks == 10
    assert cmp2.spend == 5.0
    assert cmp2.conversions == 1


# CSV output tests
def test_write_csv_creates_file():
    rows = [
        ["CMP001", 3000, 120, "50.00", 15, "0.0400", "3.33"],
        ["CMP002", 500, 10, "5.00", 1, "0.0200", "5.00"],
    ]

    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "output.csv")
        write_csv(path, rows)

        assert os.path.exists(path)

        with open(path, newline="", encoding="utf-8") as f:
            reader = list(csv.reader(f))
            assert reader[0][0] == "campaign_id"
            assert reader[1][0] == "CMP001"
            assert reader[2][0] == "CMP002"


# Ranking logic tests
def test_top_ctr_sorting():
    data = [
        {"campaign_id": "A", "CTR": 0.01},
        {"campaign_id": "B", "CTR": 0.05},
        {"campaign_id": "C", "CTR": 0.03},
    ]

    sorted_data = sorted(
        data,
        key=lambda x: x["CTR"],
        reverse=True,
    )

    assert sorted_data[0]["campaign_id"] == "B"
    assert sorted_data[-1]["campaign_id"] == "A"


def test_top_cpa_excludes_zero_conversions():
    data = [
        {"campaign_id": "A", "CPA": None},
        {"campaign_id": "B", "CPA": 10.0},
        {"campaign_id": "C", "CPA": 5.0},
    ]

    filtered = [d for d in data if d["CPA"] is not None]
    sorted_data = sorted(filtered, key=lambda x: x["CPA"])

    assert len(sorted_data) == 2
    assert sorted_data[0]["campaign_id"] == "C"
