export async function GET() {
  const res = await fetch(
    "https://www.taipower.com.tw/d006/loadGraph/loadGraph/data/loadpara.txt",
    {
      headers: {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
      },
    }
  );
  const text = await res.text();

  const loadInfo = [...text.matchAll(/loadInfo = \[\n([\s\S]*?)\];/g)][0][1]
    .match(/"([^"]+)"/g)
    .map((s) => s.replace(/"/g, ""));

  const loadInfoYday = [...text.matchAll(/loadInfoYday = \[\n([\s\S]*?)\];/g)][0][1]
    .match(/"([^"]+)"/g)
    .map((s) => s.replace(/"/g, ""));

  return Response.json({
    current_load: loadInfo[0],
    peak_load: loadInfo[1],
    max_supply: loadInfo[2],
    updated_at: loadInfo[3],
    reserve_rate: loadInfoYday[2],
  });
}
