def aggregate_by_source(conn, snapshot_id: int, fetched_at, publish_time) -> list:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT source_type,
                   SUM(capacity_mw) AS capacity_mw,
                   SUM(output_mw)   AS output_mw
            FROM power_unit_snapshots
            WHERE snapshot_id = %s
              AND source_type IS NOT NULL
            GROUP BY source_type
        """,
            (snapshot_id,),
        )
        rows = cur.fetchall()

    return [
        (snapshot_id, fetched_at, publish_time, row[0], row[1], row[2]) for row in rows
    ]
