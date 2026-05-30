export async function GET() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;

  // 從 Supabase 查最新一筆 power_snapshots
  const res = await fetch(
    `${url}/rest/v1/power_snapshots?order=fetched_at.desc&limit=1`,
    {
      headers: {
        apikey: key,
        Authorization: `Bearer ${key}`,
      },
    }
  );

  const rows = await res.json();
  const r = rows[0];

  return Response.json({
    current_load: r.curr_load,
    util_rate: r.curr_util_rate,
    max_supply: r.fore_maxi_sply_capacity,
    peak_load: r.fore_peak_dema_load,
    reserve_rate: r.fore_peak_resv_rate,
    reserve_indicator: r.fore_peak_resv_indicator,
    peak_hour_range: r.fore_peak_hour_range,
    updated_at: r.publish_time,
    real_max_supply: r.real_hr_maxi_sply_capacity,
  });
}