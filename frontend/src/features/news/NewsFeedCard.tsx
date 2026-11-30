import { useEffect, useState } from "react";
import {
  Newspaper,
  ExternalLink,
  RefreshCw,
  Tag,
  Building2,
  Clock,
} from "lucide-react";
import { fetchNews, type NewsItem, type NewsFeed } from "../../api";
import type { Translation } from "../../i18n/copy";

interface Props {
  language: "bn" | "en";
  text: Translation;
}

function TagBadge({
  tag,
  type,
  text,
}: {
  tag: string;
  type: "news" | "scheme";
  text: Translation;
}) {
  const isScheme = type === "scheme";
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide ${
        isScheme
          ? "bg-emerald-100 text-emerald-700"
          : "bg-sky-100 text-sky-700"
      }`}
    >
      {isScheme ? <Building2 size={9} /> : <Tag size={9} />}
      {isScheme ? text.schemeTag : tag}
    </span>
  );
}

function NewsCard({ item, text }: { item: NewsItem; text: Translation }) {
  const isScheme = item.type === "scheme";
  return (
    <div
      className={`group rounded-2xl border p-4 transition-all duration-150 hover:shadow-md ${
        isScheme
          ? "border-emerald-200 bg-gradient-to-br from-emerald-50 to-white"
          : "border-[#ebeee6] bg-white hover:border-sky-200"
      }`}
    >
      <div className="mb-2 flex items-center justify-between gap-2">
        <TagBadge tag={item.tag} type={item.type} text={text} />
        <div className="flex items-center gap-1 text-[10px] text-slate-400">
          <Clock size={9} />
          {item.published_at}
        </div>
      </div>

      <h3 className="mb-1.5 text-sm font-bold leading-5 text-ink line-clamp-2">
        {item.title}
      </h3>

      {isScheme && (
        <p className="mb-2 text-xs leading-5 text-slate-600 line-clamp-3">
          {item.summary}
        </p>
      )}

      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-semibold text-slate-400">
          {item.source}
        </span>
        <a
          href={item.url}
          target="_blank"
          rel="noopener noreferrer"
          className={`flex items-center gap-1 rounded-lg px-2.5 py-1 text-[11px] font-bold transition-all ${
            isScheme
              ? "bg-emerald-600 text-white hover:bg-emerald-700"
              : "bg-[#f4f7f1] text-leaf-700 hover:bg-leaf-100 group-hover:bg-leaf-100"
          }`}
        >
          {text.readMore}
          <ExternalLink size={10} />
        </a>
      </div>
    </div>
  );
}

export function NewsFeedCard({ language, text }: Props) {
  const [feed, setFeed] = useState<NewsFeed | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const [tab, setTab] = useState<"news" | "schemes">("news");

  async function load() {
    setLoading(true);
    setError(false);
    try {
      const result = await fetchNews(language);
      setFeed(result);
    } catch {
      setError(true);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [language]);

  const items = tab === "news" ? feed?.items ?? [] : feed?.schemes ?? [];

  return (
    <div id="news" className="soft-card scroll-mt-24 overflow-hidden">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#ebeee6] px-6 py-5">
        <div>
          <div className="section-label mb-1 flex items-center gap-1.5">
            <Newspaper size={12} />
            {text.newsTitle}
          </div>
          <p className="text-xs text-slate-500">{text.newsSub}</p>
        </div>
        <button
          onClick={load}
          disabled={loading}
          aria-label="Refresh news"
          className="rounded-xl border border-[#e8ece3] bg-white p-2 text-slate-500 hover:text-leaf-600 disabled:opacity-50"
        >
          <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
        </button>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-[#ebeee6] px-6">
        {(["news", "schemes"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`-mb-px border-b-2 pb-2.5 pt-3 text-xs font-bold transition-colors ${
              tab === t
                ? "border-leaf-600 text-leaf-700"
                : "border-transparent text-slate-400 hover:text-ink"
            } mr-5`}
          >
            {t === "news"
              ? language === "bn"
                ? "সর্বশেষ সংবাদ"
                : "Latest News"
              : language === "bn"
                ? "সরকারি প্রকল্প"
                : "Govt. Schemes"}
            {feed && (
              <span
                className={`ml-1.5 rounded-full px-1.5 py-0.5 text-[9px] font-bold ${
                  tab === t
                    ? "bg-leaf-100 text-leaf-700"
                    : "bg-slate-100 text-slate-500"
                }`}
              >
                {t === "news" ? feed.items.length : feed.schemes.length}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="max-h-[520px] overflow-y-auto px-6 py-5 scrollbar-hide">
        {loading ? (
          <div className="flex h-40 items-center justify-center">
            <div className="h-6 w-6 animate-spin rounded-full border-2 border-leaf-500 border-t-transparent" />
          </div>
        ) : error ? (
          <div className="flex h-40 flex-col items-center justify-center gap-3 text-center">
            <p className="text-sm text-slate-500">{text.noNews}</p>
            <button
              onClick={load}
              className="rounded-xl bg-leaf-600 px-4 py-2 text-xs font-bold text-white hover:bg-leaf-700"
            >
              {language === "bn" ? "আবার চেষ্টা করুন" : "Retry"}
            </button>
          </div>
        ) : items.length === 0 ? (
          <div className="flex h-40 items-center justify-center text-sm text-slate-400">
            {text.noNews}
          </div>
        ) : (
          <div className="space-y-3">
            {items.map((item) => (
              <NewsCard key={item.id} item={item} text={text} />
            ))}
          </div>
        )}

        {feed && (
          <p className="mt-4 text-center text-[10px] text-slate-300">
            {language === "bn" ? "আপডেট:" : "Updated:"}{" "}
            {new Date(feed.updated_at).toLocaleString(
              language === "bn" ? "bn-BD" : "en-US",
              { dateStyle: "medium", timeStyle: "short" },
            )}
          </p>
        )}
      </div>
    </div>
  );
}
