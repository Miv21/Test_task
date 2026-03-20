CREATE TABLE TestTaskDB.RAW_TABLE
(

    `raw_data` String,

    `_inserted_at` DateTime64(3) DEFAULT now64()
)
ENGINE = ReplacingMergeTree(_inserted_at)
ORDER BY raw_data
SETTINGS index_granularity = 8192;

CREATE TABLE TestTaskDB.PARSED_TABLE
(

    `name` String,

    `craft` String,

    `_inserted_at` DateTime64(3)
)
ENGINE = ReplacingMergeTree(_inserted_at)
ORDER BY (craft,
 name)
SETTINGS index_granularity = 8192;

CREATE MATERIALIZED VIEW TestTaskDB.MV TO TestTaskDB.PARSED_TABLE
(

    `craft` String,

    `name` String,

    `_inserted_at` DateTime64(3)
)
AS SELECT
    JSONExtractString(array_element,
 'craft') AS craft,

    JSONExtractString(array_element,
 'name') AS name,

    _inserted_at
FROM TestTaskDB.RAW_TABLE
ARRAY JOIN JSONExtractArrayRaw(raw_data,
 'people') AS array_element;