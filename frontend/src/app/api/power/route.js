export async function GET() {
  const res = await fetch(
    "https://www.taipower.com.tw/d006/loadGraph/loadGraph/data/loadpara.json",
    {
      headers: {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
      },
    }
  );
  const data = await res.json();
  const records = data.records;

  return Response.json({
    current_load: records[0].curr_load,
    util_rate: records[0].curr_util_rate,
    max_supply: records[1].fore_maxi_sply_capacity,
    peak_load: records[1].fore_peak_dema_load,
    reserve_rate: records[1].fore_peak_resv_rate,
    reserve_indicator: records[1].fore_peak_resv_indicator,
    peak_hour_range: records[1].fore_peak_hour_range,
    updated_at: records[1].publish_time,
    real_max_supply: records[3].real_hr_maxi_sply_capacity,
  });
}
