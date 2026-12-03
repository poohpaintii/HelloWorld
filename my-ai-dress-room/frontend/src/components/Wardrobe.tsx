"use client";
import { useState } from "react";
import { CATEGORY_LABELS, imageUrl, type Category, type Wardrobe as W } from "@/services/api";

type Props = {
  wardrobe: W;
  selected: Partial<Record<Category, string>>;
  onToggle: (cat: Category, id: string) => void;
};

export default function Wardrobe({ wardrobe, selected, onToggle }: Props) {
  const cats = Object.keys(CATEGORY_LABELS) as Category[];
  const [tab, setTab] = useState<Category>("dresses");
  const items = wardrobe.categories[tab] ?? [];

  return (
    <div className="flex flex-col gap-3">
      <div className="flex gap-2 overflow-x-auto pb-1">
        {cats.map((c) => (
          <button key={c} onClick={() => setTab(c)}
            className={`shrink-0 rounded-full px-4 py-1.5 text-sm transition ${
              tab === c ? "bg-ink text-white" : "bg-white hover:bg-white/70"}`}>
            {CATEGORY_LABELS[c]}{selected[c] ? " •" : ""}
          </button>
        ))}
      </div>
      {items.length === 0 ? (
        <p className="rounded-xl bg-white p-6 text-center text-sm opacity-60">ยังไม่มีรูปในหมวดนี้</p>
      ) : (
        <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
          {items.map((it) => (
            <button key={it.id} onClick={() => onToggle(tab, it.id)}
              className={`aspect-square overflow-hidden rounded-xl bg-white ring-2 transition ${
                selected[tab] === it.id ? "ring-rose" : "ring-transparent hover:ring-ink/20"}`}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={imageUrl(it.id)} alt={it.name} loading="lazy" className="h-full w-full object-contain p-1" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
