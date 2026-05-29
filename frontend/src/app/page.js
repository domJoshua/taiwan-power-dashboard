"use client";
import { useEffect, useState } from "react";

export default function Home() {
  const [data, setData] = useState(null);

  useEffect(() => {
    fetch("/api/power")
      .then((res) => res.json())
      .then((json) => setData(json));
  }, []);

  return (
    <main className="min-h-screen bg-gray-100 p-8">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">台灣電力即時儀表板</h1>
      {data ? (
        <div className="grid grid-cols-2 gap-4 max-w-xl">
          <div className="bg-white rounded-xl p-4 shadow">
            <p className="text-sm text-gray-500">目前用電量</p>
            <p className="text-2xl font-bold text-gray-800">{data.current_load} 萬瓩</p>
          </div>
          <div className="bg-white rounded-xl p-4 shadow">
            <p className="text-sm text-gray-500">備轉容量率</p>
            <p className="text-2xl font-bold text-green-600">{data.reserve_rate}%</p>
          </div>
          <div className="bg-white rounded-xl p-4 shadow">
            <p className="text-sm text-gray-500">最大供電能力</p>
            <p className="text-2xl font-bold text-gray-800">{data.max_supply} 萬瓩</p>
          </div>
          <div className="bg-white rounded-xl p-4 shadow col-span-2">
            <p className="text-sm text-gray-500">更新時間</p>
            <p className="text-lg text-gray-700">{data.updated_at}</p>
          </div>
        </div>
      ) : (
        <p className="text-gray-500">載入中...</p>
      )}
    </main>
  );
}
