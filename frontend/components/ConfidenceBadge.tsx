import clsx from "clsx";

export function ConfidenceBadge({ confidence }: { confidence?: number | null }) {
  const label =
    confidence == null
      ? "Unverified"
      : confidence >= 0.9
        ? "High Confidence"
        : confidence >= 0.75
          ? "Medium Confidence"
          : confidence >= 0.5
            ? "Low Confidence"
            : "Unverified";

  const tone =
    label === "High Confidence"
      ? "bg-emerald-500/15 text-emerald-300"
      : label === "Medium Confidence"
        ? "bg-indigo-500/15 text-indigo-300"
        : label === "Low Confidence"
          ? "bg-amber-500/15 text-amber-300"
          : "bg-slate-700/50 text-slate-300";

  return (
    <span className={clsx("rounded-full px-2 py-1 text-xs font-medium", tone)}>{label}</span>
  );
}
