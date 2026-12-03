import { imageUrl } from "@/services/api";

type Props = { modelId?: string; resultUrl?: string; loading: boolean };

export default function Mannequin({ modelId, resultUrl, loading }: Props) {
  const src = resultUrl ?? (modelId ? imageUrl(modelId) : undefined);
  return (
    <div className="relative aspect-[3/4] w-full overflow-hidden rounded-2xl bg-white shadow-sm">
      {src ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={src} alt="หุ่นลองชุด" className="h-full w-full object-contain" />
      ) : (
        <p className="grid h-full place-items-center p-6 text-center text-sm opacity-60">
          ใส่รูปถ่ายเต็มตัวไว้ในโฟลเดอร์ 07_MY_MODEL
        </p>
      )}
      {loading && (
        <div className="absolute inset-0 grid place-items-center bg-white/70 text-sm">
          AI กำลังแต่งตัวให้…
        </div>
      )}
    </div>
  );
}
