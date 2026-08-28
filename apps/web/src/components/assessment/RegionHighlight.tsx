import { BBox } from "@/types/answer";

interface RegionHighlightProps {
  bbox: BBox;
  active?: boolean;
}

export function RegionHighlight({ bbox, active = true }: RegionHighlightProps) {
  return (
    <div
      className={`absolute rounded-md border-2 transition-all pointer-events-none ${
        active
          ? "border-green-500 bg-green-400/10 shadow-[0_0_0_2px_rgba(34,197,94,0.25)]"
          : "border-neutral-300 bg-transparent"
      }`}
      style={{
        left: `${bbox.x * 100}%`,
        top: `${bbox.y * 100}%`,
        width: `${bbox.width * 100}%`,
        height: `${bbox.height * 100}%`,
      }}
    />
  );
}