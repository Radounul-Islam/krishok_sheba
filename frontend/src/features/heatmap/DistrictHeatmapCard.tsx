import { useEffect, useState } from "react";
import { Map, Info } from "lucide-react";
import { fetchHeatmap, type HeatmapEntry } from "../../api";
import type { Translation } from "../../i18n/copy";

interface Props {
  language: "bn" | "en";
  text: Translation;
}

// Bangladesh 8 divisions as simplified SVG bubble positions
// Using a proportional coordinate grid for a schematic map
// Coordinates are on a 200×260 viewBox representing Bangladesh approximately
const DIVISION_POSITIONS: Record<
  string,
  { cx: number; cy: number; label_en: string; label_bn: string }
> = {
  Rangpur:    { cx: 55,  cy: 30,  label_en: "Rangpur",    label_bn: "রংপুর" },
  Dinajpur:   { cx: 32,  cy: 42,  label_en: "Dinajpur",   label_bn: "দিনাজপুর" },
  Mymensingh: { cx: 120, cy: 55,  label_en: "Mymensingh", label_bn: "ময়মনসিংহ" },
  Bogura:     { cx: 65,  cy: 68,  label_en: "Bogura",     label_bn: "বগুড়া" },
  Rajshahi:   { cx: 42,  cy: 95,  label_en: "Rajshahi",   label_bn: "রাজশাহী" },
  Pabna:      { cx: 78,  cy: 100, label_en: "Pabna",      label_bn: "পাবনা" },
  Tangail:    { cx: 108, cy: 92,  label_en: "Tangail",    label_bn: "টাঙ্গাইল" },
  Dhaka:      { cx: 125, cy: 112, label_en: "Dhaka",      label_bn: "ঢাকা" },
  Kushtia:    { cx: 60,  cy: 125, label_en: "Kushtia",    label_bn: "কুষ্টিয়া" },
  Jessore:    { cx: 68,  cy: 148, label_en: "Jessore",    label_bn: "যশোর" },
  Cumilla:    { cx: 155, cy: 135, label_en: "Cumilla",    label_bn: "কুমিল্লা" },
  Sylhet:     { cx: 175, cy: 72,  label_en: "Sylhet",     label_bn: "সিলেট" },
  Khulna:     { cx: 72,  cy: 175, label_en: "Khulna",     label_bn: "খুলনা" },
  Barishal:   { cx: 118, cy: 185, label_en: "Barishal",   label_bn: "বরিশাল" },
  Chattogram: { cx: 162, cy: 175, label_en: "Chattogram", label_bn: "চট্টগ্রাম" },
};

function getColor(count: number, maxCount: number): string {
  if (maxCount === 0 || count === 0) return "#e8f0e1"; // lightest green
  const ratio = count / maxCount;
  if (ratio > 0.75) return "#b91c1c"; // deep red
  if (ratio > 0.5) return "#ef4444";  // red
  if (ratio > 0.25) return "#f97316"; // orange
  return "#fbbf24";                    // amber
}

export function DistrictHeatmapCard({ language, text }: Props) {
  const [data, setData] = useState<HeatmapEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [tooltip, setTooltip] = useState<{
    name: string;
    count: number;
    x: number;
    y: number;
  } | null>(null);

  useEffect(() => {
    setLoading(true);
    fetchHeatmap()
      .then(setData)
      .catch(() => undefined)
      .finally(() => setLoading(false));
  }, []);

  const maxCount = Math.max(...data.map((d) => d.count), 1);

  // Build a lookup by district_id
  const countMap: Record<string, HeatmapEntry> = {};
  for (const d of data) {
    countMap[d.district_id] = d;
  }

  // For the legend scale steps
  const legendSteps = [
    { label: "0", color: "#e8f0e1" },
    { label: "1-25%", color: "#fbbf24" },
    { label: "26-50%", color: "#f97316" },
    { label: "51-75%", color: "#ef4444" },
    { label: "76-100%", color: "#b91c1c" },
  ];

  return (
    <div id="heatmap" className="soft-card scroll-mt-24 overflow-hidden">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 border-b border-[#ebeee6] px-6 py-5">
        <div>
          <div className="section-label mb-1 flex items-center gap-1.5">
            <Map size={12} />
            {text.heatmapTitle}
          </div>
          <p className="text-xs text-slate-500">{text.heatmapSub}</p>
        </div>
        <div
          title={text.heatmapNote}
          className="mt-0.5 cursor-help text-slate-400"
        >
          <Info size={15} />
        </div>
      </div>

      <div className="px-6 py-5">
        {loading ? (
          <div className="flex h-64 items-center justify-center">
            <div className="h-6 w-6 animate-spin rounded-full border-2 border-leaf-500 border-t-transparent" />
          </div>
        ) : (
          <>
            {/* SVG schematic map */}
            <div className="relative mx-auto w-full max-w-xs">
              <svg
                viewBox="0 0 200 240"
                className="w-full drop-shadow-sm"
                aria-label="Bangladesh district disease heatmap"
              >
                {/* Background shape hint */}
                <ellipse
                  cx="110"
                  cy="130"
                  rx="88"
                  ry="105"
                  fill="#f6f8f2"
                  stroke="#e8ece3"
                  strokeWidth="1"
                />

                {Object.entries(DIVISION_POSITIONS).map(([distId, pos]) => {
                  const entry = countMap[distId];
                  const count = entry?.count ?? 0;
                  const fillColor = getColor(count, maxCount);
                  const name =
                    language === "bn" ? pos.label_bn : pos.label_en;

                  return (
                    <g key={distId}>
                      <circle
                        cx={pos.cx}
                        cy={pos.cy}
                        r={count > 0 ? 12 + (count / maxCount) * 8 : 11}
                        fill={fillColor}
                        stroke="#ffffff"
                        strokeWidth="1.5"
                        className="cursor-pointer transition-all duration-200 hover:opacity-90"
                        onMouseEnter={(e) => {
                          const svg = e.currentTarget.closest("svg");
                          if (!svg) return;
                          const rect = svg.getBoundingClientRect();
                          const svgW = rect.width;
                          const svgH = rect.height;
                          setTooltip({
                            name,
                            count,
                            x: (pos.cx / 200) * svgW,
                            y: (pos.cy / 240) * svgH,
                          });
                        }}
                        onMouseLeave={() => setTooltip(null)}
                        aria-label={`${name}: ${count} diagnoses`}
                      />
                      <text
                        x={pos.cx}
                        y={pos.cy + 1}
                        textAnchor="middle"
                        dominantBaseline="middle"
                        fontSize="6.5"
                        fontWeight="700"
                        fill={count > maxCount * 0.5 ? "#fff" : "#374151"}
                        className="pointer-events-none select-none"
                      >
                        {pos.label_en.slice(0, 4)}
                      </text>
                    </g>
                  );
                })}
              </svg>

              {/* Tooltip */}
              {tooltip && (
                <div
                  className="pointer-events-none absolute z-10 -translate-x-1/2 -translate-y-full rounded-xl border border-[#e8ece3] bg-white px-3 py-2 shadow-lg text-xs"
                  style={{ left: tooltip.x, top: tooltip.y - 8 }}
                >
                  <p className="font-bold text-ink">{tooltip.name}</p>
                  <p className="text-slate-500">
                    {tooltip.count}{" "}
                    {language === "bn" ? "নির্ণয়" : "diagnoses"}
                  </p>
                </div>
              )}
            </div>

            {/* Legend */}
            <div className="mt-4">
              <div className="mb-2 flex items-center justify-between">
                <span className="text-[11px] font-semibold text-slate-500">
                  {text.outbreakLow}
                </span>
                <span className="text-[11px] font-semibold text-slate-500">
                  {text.outbreakHigh}
                </span>
              </div>
              <div className="flex overflow-hidden rounded-lg">
                {legendSteps.map((s) => (
                  <div
                    key={s.label}
                    className="flex-1"
                    style={{ backgroundColor: s.color, height: 8 }}
                    title={s.label}
                  />
                ))}
              </div>
              <p className="mt-3 text-[10px] leading-4 text-slate-400">
                {text.heatmapNote}
              </p>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
