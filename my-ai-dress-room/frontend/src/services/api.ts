export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Item = { id: string; name: string };
export type Category = "dresses" | "tops" | "pants" | "skirts" | "shoes" | "bags" | "accessories";
export type Wardrobe = {
  source: "drive" | "local";
  models: Item[];
  categories: Record<Category, Item[]>;
};

export const CATEGORY_LABELS: Record<Category, string> = {
  dresses: "เดรส", tops: "เสื้อ", pants: "กางเกง", skirts: "กระโปรง",
  shoes: "รองเท้า", bags: "กระเป๋า", accessories: "เครื่องประดับ",
};

export const imageUrl = (id: string) => `${API}/api/image/${encodeURIComponent(id)}`;

export async function getWardrobe(): Promise<Wardrobe> {
  const r = await fetch(`${API}/api/wardrobe`);
  if (!r.ok) throw new Error("โหลดคลังเสื้อผ้าไม่สำเร็จ");
  return r.json();
}

export async function finishLook(
  modelId: string,
  garments: { id: string; category: Category }[],
): Promise<Blob> {
  const r = await fetch(`${API}/api/finish-look`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ model_id: modelId, garments }),
  });
  if (!r.ok) throw new Error((await r.json()).detail ?? "AI ประมวลผลไม่สำเร็จ");
  return r.blob();
}
