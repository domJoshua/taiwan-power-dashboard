import sys
from fetcher.taipower import fetch_loadpara, fetch_genary
from fetcher.db import (
    get_connection,
    insert_power_snapshot,
    insert_power_unit_snapshots,
)
from transforms.aggregate import aggregate_by_source
from transforms.db import insert_source_snapshots


def run():
    conn = None
    try:
        conn = get_connection()
        print("資料庫連線成功")

        # 1. 打台電 API
        print("抓取 loadpara...")
        loadpara_raw = fetch_loadpara()

        print("抓取 genary...")
        genary_raw = fetch_genary()

        # 2. 寫入 ODS
        snapshot_id, fetched_at = insert_power_snapshot(
            conn, loadpara_raw["records"], loadpara_raw
        )
        print(f"power_snapshots 寫入成功，id={snapshot_id}")

        publish_time = genary_raw.get("")
        insert_power_unit_snapshots(
            conn, snapshot_id, publish_time, genary_raw["aaData"]
        )
        print("power_unit_snapshots 寫入成功")
        # DWH：能源別彙總
        rows = aggregate_by_source(conn, snapshot_id, fetched_at, publish_time)
        insert_source_snapshots(conn, rows)

    except Exception as e:
        print(f"錯誤：{e}", file=sys.stderr)
        raise
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    run()
