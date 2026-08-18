import dlt
from pyspark.sql import functions as F


@dlt.table(comment="Immutable raw healthcare-style events with ingestion metadata")
def bronze_events():
    return (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json")
            .option("cloudFiles.schemaEvolutionMode", "rescue")
            .load("/Volumes/portfolio/healthcare/landing")
            .withColumn("_loaded_at", F.current_timestamp())
            .withColumn("_source_file", F.input_file_name()))


@dlt.table(comment="Validated, deduplicated, and tokenized events")
@dlt.expect_or_drop("valid_event_id", "event_id IS NOT NULL")
@dlt.expect_or_drop("valid_event_type", "event_type IN ('ADMISSION', 'DISCHARGE', 'CLAIM')")
def silver_events():
    return (dlt.read_stream("bronze_events")
            .withColumn("patient_token", F.sha2(F.concat_ws(":", F.lit("secret-scope-salt"), "patient_id"), 256))
            .drop("patient_id").withWatermark("event_time", "1 day").dropDuplicates(["event_id"]))


@dlt.table(comment="Daily operational event metrics")
def gold_daily_metrics():
    return dlt.read("silver_events").groupBy(F.to_date("event_time").alias("event_date"), "event_type").count()
