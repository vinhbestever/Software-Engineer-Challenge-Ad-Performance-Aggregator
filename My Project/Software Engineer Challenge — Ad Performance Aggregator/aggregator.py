import csv
import argparse
import os
from collections import defaultdict
from typing import Dict


class CampaignStats:
    __slots__ = (
        "impressions",
        "clicks",
        "spend",
        "conversions",
    )

    def __init__(self):
        self.impressions = 0
        self.clicks = 0
        self.spend = 0.0
        self.conversions = 0

    def ctr(self) -> float:
        if self.impressions == 0:
            return 0.0
        return self.clicks / self.impressions

    def cpa(self):
        if self.conversions == 0:
            return None
        return self.spend / self.conversions


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Ad Performance Aggregator"
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to ad_data.csv",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Output directory",
    )
    return parser.parse_args()


def aggregate_csv(input_path: str) -> Dict[str, CampaignStats]:
    stats: Dict[str, CampaignStats] = defaultdict(CampaignStats)

    with open(input_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            campaign_id = row["campaign_id"]
            s = stats[campaign_id]

            s.impressions += int(row["impressions"])
            s.clicks += int(row["clicks"])
            s.spend += float(row["spend"])
            s.conversions += int(row["conversions"])

    return stats


def write_csv(filepath, rows):
    header = [
        "campaign_id",
        "total_impressions",
        "total_clicks",
        "total_spend",
        "total_conversions",
        "CTR",
        "CPA",
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    args = parse_arguments()

    input_file = args.input
    output_dir = args.output

    os.makedirs(output_dir, exist_ok=True)

    print("Aggregating data...")
    stats = aggregate_csv(input_file)

    rows = []
    for campaign_id, s in stats.items():
        rows.append(
            {
                "campaign_id": campaign_id,
                "total_impressions": s.impressions,
                "total_clicks": s.clicks,
                "total_spend": round(s.spend, 2),
                "total_conversions": s.conversions,
                "CTR": s.ctr(),
                "CPA": s.cpa(),
            }
        )

    # --- Top 10 CTR ---
    top_ctr = sorted(
        rows,
        key=lambda x: x["CTR"],
        reverse=True,
    )[:10]

    ctr_output = [
        [
            r["campaign_id"],
            r["total_impressions"],
            r["total_clicks"],
            f"{r['total_spend']:.2f}",
            r["total_conversions"],
            f"{r['CTR']:.4f}",
            f"{r['CPA']:.2f}" if r["CPA"] is not None else "",
        ]
        for r in top_ctr
    ]

    write_csv(
        os.path.join(output_dir, "top10_ctr.csv"),
        ctr_output,
    )

    # --- Top 10 CPA ---
    cpa_candidates = [
        r for r in rows if r["CPA"] is not None
    ]

    top_cpa = sorted(
        cpa_candidates,
        key=lambda x: x["CPA"],
    )[:10]

    cpa_output = [
        [
            r["campaign_id"],
            r["total_impressions"],
            r["total_clicks"],
            f"{r['total_spend']:.2f}",
            r["total_conversions"],
            f"{r['CTR']:.4f}",
            f"{r['CPA']:.2f}",
        ]
        for r in top_cpa
    ]

    write_csv(
        os.path.join(output_dir, "top10_cpa.csv"),
        cpa_output,
    )

    print("Done!")
    print(f"Results saved to: {output_dir}")


if __name__ == "__main__":
    main()
