"use client";
import { useEffect, useState } from "react";
import Mannequin from "@/components/Mannequin";
import Wardrobe from "@/components/Wardrobe";
import { finishLook, getWardrobe, type Category, type Wardrobe as W } from "@/services/api";

export default function Home() {
  const [wardrobe, setWardrobe] = useState<W>();
  const [selected, setSelected] = useState<Partial<Record<Category, string>>>({});
  const [result, setResult] = useState<string>();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>();

  useEffect(() => { getWardrobe().then(setWardrobe).catch((e) => setError(e.message)); }, []);

  const modelId = wardrobe?.models[0]?.id;

  // One item per category; pants and skirts are mutually exclusive.
  const toggle = (cat: Category, id: string) => {
    setResult(undefined);
    setSelected((s) => {
      const next = { ...s, [cat]: s[cat] === id ? undefined : id };
      if (next[cat] && cat === "pants") delete next.skirts;
      if (next[cat] && cat === "skirts") delete next.pants;
      // A dress replaces top + bottom, and vice versa.
      if (next[cat] && cat === "dresses") { delete next.tops; delete next.pants; delete next.skirts; }
      if (next[cat] && ["tops", "pants", "skirts"].includes(cat)) delete next.dresses;
      return next;
    });
  };

  const onFinish = async () => {
    if (!modelId) return;
    setLoading(true); setError(undefined);
    try {
      const garments = Object.entries(selected)
        .filter(([, id]) => id)
        .map(([category, id]) => ({ id: id!, category: category as Category }));
      const blob = await finishLook(modelId, garments);
      setResult(URL.createObjectURL(blob));
    } catch (e) { setError((e as Error).message); }
    finally { setLoading(false); }
  };

  const onSave = () => {
    if (!result) return;
    const a = document.createElement("a");
    a.href = result;
    a.download = `my-look-${Date.now()}.png`;
    a.click();
  };

  const hasSelection = Object.values(selected).some(Boolean);

  return (
    <main className="mx-auto max-w-5xl px-4 py-6">
      <h1 className="mb-6 text-center text-2xl font-semibold tracking-wide">MY AI DRESS ROOM</h1>
      {error && <p className="mb-4 rounded-lg bg-red-100 p-3 text-sm text-red-800">{error}</p>}
      <div className="grid gap-6 md:grid-cols-[2fr_3fr]">
        <section className="flex flex-col gap-3">
          <Mannequin modelId={modelId} resultUrl={result} loading={loading} />
          <div className="grid grid-cols-2 gap-3">
            <button onClick={onFinish} disabled={!modelId || !hasSelection || loading}
              className="rounded-xl bg-ink py-3 font-medium text-white disabled:opacity-40">
              Finish Look
            </button>
            <button onClick={onSave} disabled={!result}
              className="rounded-xl bg-rose py-3 font-medium text-white disabled:opacity-40">
              Save
            </button>
          </div>
        </section>
        <section>
          {wardrobe ? <Wardrobe wardrobe={wardrobe} selected={selected} onToggle={toggle} />
            : !error && <p className="text-sm opacity-60">กำลังโหลดคลังเสื้อผ้า…</p>}
        </section>
      </div>
    </main>
  );
}
