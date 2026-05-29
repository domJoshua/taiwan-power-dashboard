"use client";
import { useEffect, useState } from "react";
import { RadialBarChart, RadialBar, PolarAngleAxis } from "recharts";

const INDICATOR_MAP = {
  G: { label: "供電充裕", color: "#22c55e", bg: "bg-green-50", text: "text-green-700" },
  Y: { label: "供電吃緊", color: "#eab308", bg: "bg-yellow-50", text: "text-yellow-700" },
  O: { label: "供電警戒", color: "#f97316", bg: "bg-orange-50", text: "text-orange-700" },
  R: { label: "限電警戒", color: "#ef4444", bg: "bg-red-50", text: "text-red-700" },
  B: { label: "停電警戒", color: "#1f2937", bg: "bg-gray-50", text: "text-gray-700" },
};

const getUtilColor = (rate) => {
  if (rate < 80) return "#22c55e";
  if (rate < 90) return "#eab308";
  if (rate < 94) return "#f97316";
  return "#ef4444";
};

export default function Home() {
  const [data, setData] = useState(null);

  useEffect(() => {
    fetch("/api/power")
      .then((res) => res.json())
      .then((json) => setData(json));
  }, []);

  const utilRate = data ? parseFloat(data.util_rate) : 0;
  const indicator = data ? (INDICATOR_MAP[data.reserve_indicator] || INDICATOR_MAP.G) : INDICATOR_MAP.G;

  return (
    <main className="min-h-screen bg-gray-100 p-8">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">台灣電力即時儀表板</h1>
      {data ? (
        <div className="flex flex-col gap-4 max-w-xl">

          {/* 燈號 */}
          <div className={`rounded-xl p-4 shadow flex items-center gap-3 ${indicator.bg}`}>
            <div className="w-4 h-4 rounded-full" style={{ backgroundColor: indicator.color }}></div>
            <p className={`text-lg font-bold ${indicator.text}`}>{indicator.label}</p>
          </div>

          {/* Gauge - 即時使用率 */}
          <div className="bg-white rounded-xl p-6 shadow flex flex-col items-center">
            <p className="text-sm text-gray-500 mb-2">即時用電使用率</p>
            <RadialBarChart
              width={200} height={120}
              cx={100} cy={110}
              innerRadius={80} outerRadius={110}
              startAngle={180} endAngle={0}
              data={[{ value: utilRate }]}
            >
              <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
              <RadialBar dataKey="value" fill={getUtilColor(utilRate)} cornerRadius={5} />
            </RadialBarChart>
            <p className="text-3xl font-bold mt-2" style={{ color: getUtilColor(utilRate) }}>
              {data.util_rate}%
            </p>
            <p className="text-sm text-gray-400 mt-1">{data.current_load} 萬瓩 / {data.real_max_supply} 萬瓩</p>
          </div>

          {/* 數據卡片 */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="bg-white rounded-xl p-4 shadow col-span-1 sm:col-span-2">
              <p className="text-sm text-gray-500">今日預估尖峰備轉容量率</p>
              <div className="flex items-center gap-2 mt-1">
                <p className="text-2xl font-bold" style={{ color: indicator.color }}>{data.reserve_rate}%</p>
                <span className={`text-sm font-medium px-2 py-0.5 rounded-full ${indicator.bg} ${indicator.text}`}>{indicator.label}</span>
              </div>
              <p className="text-sm text-gray-400 mt-1">尖峰時段 {data.peak_hour_range}</p>
            </div>
            <div className="bg-white rounded-xl p-4 shadow">
              <p className="text-sm text-gray-500">今日最大供電能力</p>
              <p className="text-2xl font-bold text-gray-800">{data.max_supply} 萬瓩</p>
            </div>
            <div className="bg-white rounded-xl p-4 shadow">
              <p className="text-sm text-gray-500">今日預估尖峰用電</p>
              <p className="text-2xl font-bold text-gray-800">{data.peak_load} 萬瓩</p>
            </div>
            <div className="bg-white rounded-xl p-4 shadow col-span-1 sm:col-span-2">
              <p className="text-sm text-gray-500">更新時間</p>
              <p className="text-lg text-gray-700">{data.updated_at}</p>
            </div>
          </div>
        </div>
      ) : (
        <p className="text-gray-500">載入中...</p>
      )}
    </main>
  );
}
