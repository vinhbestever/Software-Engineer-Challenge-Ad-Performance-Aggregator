# FV-SEC001 – Ad Performance Aggregator

## 📂 Project Structure

```text
ad_aggregator/
├── aggregator.py           # Main CLI application
├── ad_data.csv             # Input dataset (~995 MB)
├── Dockerfile
├── requirements.txt
├── benchmark.log           # Performance benchmark output
├── results/
│   ├── top10_ctr.csv       # Top 10 campaigns by CTR
│   └── top10_cpa.csv       # Top 10 campaigns by CPA (lowest cost)
└── tests/
    └── test_aggregator.py  # Unit tests
```

---

## 📥 Input Data

### CSV Schema

| Column      | Type    | Description            |
| ----------- | ------- | ---------------------- |
| campaign_id | string  | Campaign identifier    |
| date        | string  | Date (YYYY-MM-DD)      |
| impressions | integer | Number of impressions  |
| clicks      | integer | Number of clicks       |
| spend       | float   | Advertising cost (USD) |
| conversions | integer | Number of conversions  |

### Notes

- The file is processed **line-by-line** using streaming.
- The entire dataset is **never loaded into memory**.
- Aggregation is performed incrementally per campaign.

---

## How to Run (Local)

### Requirements

- Python **3.10+**
- pip

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
python aggregator.py --input ad_data.csv --output results/
```

### Output

Two CSV files will be generated in the output directory:

```text
results/
├── top10_ctr.csv      # Top 10 campaigns with highest Click-Through Rate
└── top10_cpa.csv      # Top 10 campaigns with lowest Cost Per Acquisition
```

Each output file contains the following columns:

- `campaign_id` - Campaign identifier
- `total_impressions` - Sum of all impressions
- `total_clicks` - Sum of all clicks
- `total_spend` - Sum of all spend (USD)
- `total_conversions` - Sum of all conversions
- `CTR` - Click-Through Rate (clicks/impressions)
- `CPA` - Cost Per Acquisition (spend/conversions, empty if no conversions)

---

## Running Unit Tests

Unit tests are written using `pytest` and focus on business logic correctness.

```bash
pytest -v
```

Test coverage includes:

- CTR and CPA calculation
- Edge cases (zero impressions, zero conversions)
- Aggregation correctness
- CSV output validation
- Ranking logic

---

## Running with Docker

### Build Docker image

```bash
docker build -t ad-aggregator .
```

### Run container

```bash
docker run --rm \
  -v $(pwd)/ad_data.csv:/data/ad_data.csv \
  -v $(pwd)/results:/results \
  ad-aggregator \
  --input /data/ad_data.csv \
  --output /results
```

---

## Performance Benchmark

Benchmarking was performed using `/usr/bin/time -v` on macOS.

### Environment

- OS: macOS
- Runtime: Python 3.11
- Test file: ad_data.csv

### Dataset

- File size: ~995 MB
- Total rows: ~26,843,545

### Results

```text
Elapsed time (wall clock): ~50.83 seconds
Peak memory usage: ~31.9 MB (maximum resident set size)
Memory footprint: ~14.2 MB (peak memory footprint)
```

The low memory footprint is achieved through streaming CSV processing and lightweight in-memory aggregation structures.

---

## Technical Design Decisions

- `csv.DictReader` is used for streaming input
- Aggregation uses `defaultdict` keyed by `campaign_id`
- `__slots__` is applied to reduce object memory overhead
- Derived metrics (CTR, CPA) are computed only after aggregation
- CPA is excluded for campaigns with zero conversions
- Sorting is performed only once after all data is processed
