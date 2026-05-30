import psycopg2.extras


def insert_source_snapshots(conn, rows: list):
    """
    寫入能源別彙總（DWH）
    rows 是 list of tuple：
    (snapshot_id, fetched_at, publish_time, source_type, capacity_mw, output_mw)
    """
    with conn.cursor() as cur:
        psycopg2.extras.execute_values(
            cur,
            """
            INSERT INTO power_source_snapshots (
                snapshot_id, fetched_at, publish_time,
                source_type, capacity_mw, output_mw
            ) VALUES %s
        """,
            rows,
        )
        conn.commit()

    print(f"power_source_snapshots 寫入成功，{len(rows)} 筆能源別")
