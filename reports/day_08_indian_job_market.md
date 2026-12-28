# Hirly — Day 08: Indian Job Market Integration

## Objective

Expand Hirly into a multi-provider career intelligence
platform focused on the Indian job market.

## Engineering Achievements

- Centralized job source registry.
- Greenhouse, Lever and Ashby API connectors.
- Unified 20-field job normalization schema.
- India-specific location classification.
- City name and alias normalization.
- Persistent CSV datasets.
- Source-level error handling.
- Duplicate detection and data validation.
- Automated tests using mocked API responses.

## Data Collection Results

| Company | Provider | Total Jobs | Indian Jobs |
|---|---|---:|---:|
| Groww | Greenhouse | 8 | 8 |
| InMobi | Greenhouse | 55 | 34 |
| CRED | Lever | 15 | 15 |
| Meesho | Lever | 63 | 63 |
| Sarvam AI | Ashby | 47 | 46 |
| Composio | Ashby | 18 | 0 |
| Atlan | Ashby | 6 | 5 |
| Total | 3 Providers | 212 | 171 |

## Data Quality

- Total standardized fields: 23
- Successful sources: 7
- Failed sources: 0
- Duplicate source IDs: 0
- Indian jobs: 171
- International jobs: 40
- Unknown locations: 1
- Indian location coverage: 80.66%

## Generated Datasets

- all_market_jobs.csv
- india_jobs.csv
- location_review.csv
- ingestion_summary.json

## Skills Learned

- Multi-provider API integration
- Modular software architecture
- Adapter design pattern
- Configuration-driven ingestion
- Schema normalization
- UTC timestamp standardization
- Geographic classification
- API mocking and regression testing

## Limitations

- Commercial data reuse permissions remain unverified.
- Location classification is rule-based.
- Cross-provider vacancy deduplication is not implemented.
- Automated refresh and historical tracking are pending.
- Production database integration is pending.
- 120 automated tests passed in 2.59 seconds, including 36 new tests.

## Next Milestone

Production database architecture, job lifecycle tracking
and automated data refresh.


