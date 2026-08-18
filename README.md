# Databricks Medallion Lakehouse

A portfolio-safe lakehouse reference project that organizes healthcare-style events across Bronze, Silver, and Gold layers with quality expectations, schema evolution, lineage-ready metadata, and analytics outputs.

## Architecture

```text
JSON / Parquet landing
        |
        v
BRONZE  raw + metadata + rescued data
        |
        v
SILVER  typed + deduplicated + validated + de-identified
        |
        v
GOLD    daily operational metrics + quality KPIs
```

## Highlights

- Medallion architecture with clear layer contracts
- PHI-conscious tokenization of patient identifiers
- Deduplication and late-arriving event handling
- Data-quality expectations with quarantine semantics
- Delta Live Tables-compatible pipeline definition
- Unity Catalog-oriented naming and governance configuration
- Databricks Asset Bundle configuration for repeatable deployment
- Dependency-free reference engine and automated unit tests

## Run locally

```bash
python -m lakehouse.demo
python -m unittest discover -s tests -v
```

## Deploy to Databricks

```bash
databricks bundle validate
databricks bundle deploy -t dev
```

## Privacy

All healthcare-style events are synthetic. Patient identifiers are deliberately tokenized to demonstrate privacy-aware transformations without exposing regulated information.

## Author

[Sai Mahesh Potharla](https://www.linkedin.com/in/sai-potharla-097764422/) · [Portfolio](https://sai-mahesh-potharla.maheshsai425.chatgpt.site)
