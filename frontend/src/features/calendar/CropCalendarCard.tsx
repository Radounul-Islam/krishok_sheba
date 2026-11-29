import { useEffect, useState } from "react";
import {
  CalendarDays,
  ChevronDown,
  Leaf,
  Volume2,
  Sprout,
  Scissors,
} from "lucide-react";
import {
  fetchCalendar,
  fetchCalendarCrops,
  type CalendarCrop,
  type CalendarEntry,
} from "../../api";
import { speak } from "../../lib/speech";
import type { Translation } from "../../i18n/copy";

interface Props {
  language: "bn" | "en";
  text: Translation;
}

const ACTIVITY_STYLES = {
  sow: {
    bg: "bg-emerald-500",
    light: "bg-emerald-100",
    text: "text-emerald-700",
    border: "border-emerald-200",
    label: (t: Translation) => t.sow,
    icon: Sprout,
  },
  grow: {
    bg: "bg-sky-500",
    light: "bg-sky-100",
    text: "text-sky-700",
    border: "border-sky-200",
    label: (t: Translation) => t.grow,
    icon: Leaf,
  },
  harvest: {
    bg: "bg-amber-500",
    light: "bg-amber-100",
    text: "text-amber-700",
    border: "border-amber-200",
    label: (t: Translation) => t.harvest,
    icon: Scissors,
  },
  idle: {
    bg: "bg-slate-200",
    light: "bg-slate-50",
    text: "text-slate-400",
    border: "border-slate-100",
    label: (t: Translation) => t.idle,
    icon: CalendarDays,
  },
} as const;

export function CropCalendarCard({ language, text }: Props) {
  const [crops, setCrops] = useState<CalendarCrop[]>([]);
  const [selectedCrop, setSelectedCrop] = useState("rice_boro");
  const [entry, setEntry] = useState<CalendarEntry | null>(null);
  const [loading, setLoading] = useState(false);

  // Load crop list once
  useEffect(() => {
    fetchCalendarCrops()
      .then(setCrops)
      .catch(() => undefined);
  }, []);

  // Load calendar whenever crop or language changes
  useEffect(() => {
    setLoading(true);
    fetchCalendar(selectedCrop, language)
      .then(setEntry)
      .catch(() => undefined)
      .finally(() => setLoading(false));
  }, [selectedCrop, language]);

  const currentMonth = new Date().getMonth() + 1; // 1-indexed

  return (
    <div id="calendar" className="soft-card scroll-mt-24 overflow-hidden">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#ebeee6] px-6 py-5">
        <div>
          <div className="section-label mb-1 flex items-center gap-1.5">
            <CalendarDays size={12} />
            {text.calendarTitle}
          </div>
          <p className="text-xs text-slate-500">{text.calendarSub}</p>
        </div>
        {/* Crop selector */}
        <div className="relative">
          <select
            id="calendar-crop-select"
            value={selectedCrop}
            onChange={(e) => setSelectedCrop(e.target.value)}
            className="appearance-none rounded-xl border border-[#e8ece3] bg-white py-2 pl-3 pr-8 text-sm font-semibold text-ink outline-none focus:border-leaf-500"
          >
            {crops.map((c) => (
              <option key={c.id} value={c.id}>
                {language === "bn" ? c.name_bn : c.name_en}
              </option>
            ))}
          </select>
          <ChevronDown
            size={14}
            className="pointer-events-none absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400"
          />
        </div>
      </div>

      <div className="px-6 py-5">
        {loading || !entry ? (
          <div className="flex h-28 items-center justify-center">
            <div className="h-6 w-6 animate-spin rounded-full border-2 border-leaf-500 border-t-transparent" />
          </div>
        ) : (
          <>
            {/* Month timeline */}
            <div className="mb-5">
              <p className="mb-3 text-xs font-bold text-slate-500 uppercase tracking-wider">
                {language === "bn" ? entry.name_bn : entry.name_en}
              </p>
              <div className="grid grid-cols-12 gap-1">
                {entry.months.map((m) => {
                  const style = ACTIVITY_STYLES[m.activity];
                  const isCurrent = m.month === currentMonth;
                  return (
                    <div key={m.month} className="flex flex-col items-center gap-1">
                      <div
                        className={`relative h-10 w-full rounded-lg transition-all duration-200 ${style.bg} ${isCurrent ? "ring-2 ring-offset-1 ring-ink shadow-md scale-105" : "opacity-80"}`}
                        title={`${m.label} — ${style.label(text)}`}
                      >
                        {isCurrent && (
                          <span className="absolute -top-1 left-1/2 h-2 w-2 -translate-x-1/2 rounded-full bg-white shadow" />
                        )}
                      </div>
                      <span className="text-[9px] font-semibold text-slate-500">
                        {m.label}
                      </span>
                    </div>
                  );
                })}
              </div>

              {/* Legend */}
              <div className="mt-4 flex flex-wrap items-center gap-3">
                {(["sow", "grow", "harvest", "idle"] as const).map((act) => {
                  const style = ACTIVITY_STYLES[act];
                  return (
                    <div key={act} className="flex items-center gap-1.5">
                      <div className={`h-3 w-3 rounded-sm ${style.bg}`} />
                      <span className="text-[11px] font-semibold text-slate-500">
                        {style.label(text)}
                      </span>
                    </div>
                  );
                })}
                <div className="ml-auto flex items-center gap-1 text-[11px] text-slate-400">
                  <div className="h-3 w-3 rounded-full bg-white ring-2 ring-ink" />
                  {language === "bn" ? "এখন" : "Now"}
                </div>
              </div>
            </div>

            {/* Care reminders */}
            {entry.care_reminders.length > 0 && (
              <div className="rounded-2xl border border-[#ebeee6] bg-[#f9fbf7] p-4">
                <div className="mb-3 flex items-center justify-between">
                  <p className="text-xs font-bold uppercase tracking-wider text-leaf-700">
                    {text.careReminders}
                  </p>
                  <button
                    onClick={() =>
                      speak(entry.care_reminders.join(". "), language)
                    }
                    aria-label="Listen to care reminders"
                    className="rounded-lg bg-white p-1.5 text-leaf-600 shadow-sm hover:bg-leaf-50"
                  >
                    <Volume2 size={14} />
                  </button>
                </div>
                <ul className="space-y-2">
                  {entry.care_reminders.map((tip, i) => (
                    <li
                      key={i}
                      className="flex items-start gap-2 text-xs leading-5 text-slate-700"
                    >
                      <span className="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full bg-leaf-100 text-leaf-700 text-[10px] font-bold">
                        {i + 1}
                      </span>
                      {tip}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}
