import React, { useState } from 'react';
import { Sparkles, ChevronDown, ChevronUp, Cpu, SlidersHorizontal, Tag, Zap } from 'lucide-react';
import type { NLPSearchResponse } from '../services/nlpSearchClient';
import { getCategoryLabel } from '../utils/categories';

interface NlpXRayBannerProps {
  searchQuery: string;
  nlpEnabled: boolean;
  nlpLoading: boolean;
  nlpResponse: NLPSearchResponse | null;
  isAr: boolean;
  onToggleNlp: () => void;
  onApplyCorrection: (corrected: string) => void;
}

const INTENT_LABELS_AR: Record<string, string> = {
  price_asc: 'ترتيب للأرخص',
  price_desc: 'ترتيب للأعلى سعراً',
  want_offers: 'عروض وخصومات',
  in_stock_only: 'المتاح فقط',
  rating_desc: 'الأعلى تقييماً',
};

const BREAKDOWN_LABELS: Array<{ key: string; ar: string; en: string; color: string }> = [
  { key: 'title_tfidf', ar: 'TF-IDF العنوان', en: 'Title TF-IDF', color: 'bg-amber-400' },
  { key: 'char_ngram', ar: 'حروف Subword', en: 'Char N-gram', color: 'bg-orange-400' },
  { key: 'category_brand', ar: 'القسم والبراند', en: 'Category/Brand', color: 'bg-sky-400' },
  { key: 'ml_category', ar: 'تصنيف ML', en: 'ML Classifier', color: 'bg-emerald-400' },
  { key: 'details_tfidf', ar: 'المواصفات', en: 'Specs/Desc', color: 'bg-cyan-400' },
  { key: 'dense_svd', ar: 'التشابه الدلالي SVD', en: 'Dense SVD', color: 'bg-violet-400' },
  { key: 'exact_spec_bonus', ar: 'تطابق الموديل/الكود', en: 'Exact Model Bonus', color: 'bg-rose-400' },
];

export const NlpXRayBanner: React.FC<NlpXRayBannerProps> = ({
  searchQuery,
  nlpEnabled,
  nlpLoading,
  nlpResponse,
  isAr,
  onToggleNlp,
  onApplyCorrection,
}) => {
  const [showXray, setShowXray] = useState(false);

  if (!searchQuery.trim()) return null;

  const xray = nlpResponse?.xray || null;
  const corrections = nlpResponse?.did_you_mean || [];
  const topHit = nlpResponse?.results?.[0] || null;
  const intent = nlpResponse?.intent;

  return (
    <div className="space-y-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2.5 px-3.5 py-2.5 rounded-2xl border border-amber-200/90 bg-gradient-to-l from-amber-50/90 via-white to-slate-50 shadow-xs text-xs">
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={onToggleNlp}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl font-bold border transition-all cursor-pointer ${
              nlpEnabled
                ? 'bg-slate-900 text-amber-300 border-slate-900 shadow-xs'
                : 'bg-white text-slate-600 border-slate-300 hover:border-slate-400'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>
              {nlpEnabled
                ? isAr
                  ? 'LexiSearch NLP: مفعّل'
                  : 'LexiSearch NLP: ON'
                : isAr
                ? 'بحث نصي تقليدي (اضغط لتفعيل NLP)'
                : 'Classic Substring (Enable NLP)'}
            </span>
          </button>

          {nlpEnabled && nlpLoading && (
            <span className="text-[11px] font-semibold text-amber-700 animate-pulse">
              {isAr ? 'جارٍ التحليل الدلالي…' : 'Analyzing semantics…'}
            </span>
          )}

          {nlpEnabled && !nlpLoading && nlpResponse && (
            <span className="inline-flex items-center gap-1 px-2 py-1 rounded-lg bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold text-[11px]">
              <Zap className="w-3 h-3" />
              <span>{nlpResponse.latency_ms} ms</span>
            </span>
          )}

          {nlpEnabled && intent && (
            <>
              {intent.sort_by && intent.sort_by !== 'relevance' && (
                <span className="px-2 py-1 rounded-lg bg-amber-100 text-amber-900 font-bold text-[11px]">
                  {isAr
                    ? INTENT_LABELS_AR[intent.sort_by] || intent.sort_by
                    : intent.sort_by}
                </span>
              )}
              {intent.want_offers && (
                <span className="inline-flex items-center gap-1 px-2 py-1 rounded-lg bg-rose-100 text-rose-800 font-bold text-[11px]">
                  <Tag className="w-3 h-3" />
                  <span>{isAr ? 'عروض وخصومات' : 'Offers'}</span>
                </span>
              )}
              {intent.max_price !== null && (
                <span className="px-2 py-1 rounded-lg bg-blue-100 text-blue-800 font-bold text-[11px]">
                  {isAr ? `حد السعر ≤ ${intent.max_price}` : `Max ≤ ${intent.max_price}`}
                </span>
              )}
            </>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {nlpEnabled && corrections.length > 0 && nlpResponse?.corrected_query && (
            <button
              type="button"
              onClick={() => onApplyCorrection(nlpResponse.corrected_query)}
              className="px-2.5 py-1 rounded-xl bg-amber-500/20 hover:bg-amber-500/30 text-amber-900 border border-amber-400/60 font-bold text-[11px] cursor-pointer"
            >
              {isAr ? 'هل تقصد:' : 'Did you mean:'}{' '}
              <span className="underline">{nlpResponse.corrected_query}</span>
            </button>
          )}

          {nlpEnabled && xray && (
            <button
              type="button"
              onClick={() => setShowXray((prev) => !prev)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-300 font-bold text-[11px] cursor-pointer"
            >
              <Cpu className="w-3.5 h-3.5 text-amber-700" />
              <span>{isAr ? 'أشعة NLP X-Ray' : 'NLP X-Ray'}</span>
              {showXray ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          )}
        </div>
      </div>

      {nlpEnabled && showXray && xray && (
        <div
          dir={isAr ? 'rtl' : 'ltr'}
          className="rounded-2xl border border-slate-800 bg-slate-950 text-slate-100 p-4 space-y-3 text-xs shadow-lg"
        >
          <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-slate-800">
            <div className="flex items-center gap-2 font-bold text-amber-300">
              <SlidersHorizontal className="w-4 h-4" />
              <span>
                {isAr
                  ? 'تشخيص خط أنابيب LexiSearch NLP (8 مراحل)'
                  : 'LexiSearch 8-Stage NLP Pipeline X-Ray'}
              </span>
            </div>
            <span className="text-[11px] text-slate-400">
              {isAr
                ? `${nlpResponse?.total_hits || 0} منتج مطابق • ${nlpResponse?.latency_ms || 0} ms`
                : `${nlpResponse?.total_hits || 0} hits • ${nlpResponse?.latency_ms || 0} ms`}
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            <div className="p-3 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5">
              <div className="text-[11px] font-bold text-sky-300">
                {isAr ? '1. تطبيع النص، النية، وحذف كلمات التوقف' : '1. Normalization, Intent & Stopwords'}
              </div>
              <div className="text-[11px] text-slate-300">
                <span className="text-slate-500">{isAr ? 'الاستعلام الأساسي:' : 'Core:'}</span>{' '}
                <code className="text-amber-200">{xray.step3_content_query || xray.step1_raw_query}</code>
              </div>
              <div className="text-[11px] text-slate-300">
                <span className="text-slate-500">{isAr ? 'كلمات متجاهلة:' : 'Stopwords:'}</span>{' '}
                {xray.step4_removed_stopwords.length > 0
                  ? xray.step4_removed_stopwords.join('، ')
                  : '—'}
              </div>
              <div className="text-[11px] text-slate-300">
                <span className="text-slate-500">{isAr ? 'محفزات Regex:' : 'Triggers:'}</span>{' '}
                {xray.step2_regex_intent_triggers.length > 0
                  ? xray.step2_regex_intent_triggers.join('، ')
                  : '—'}
              </div>
            </div>

            <div className="p-3 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5">
              <div className="text-[11px] font-bold text-emerald-300">
                {isAr ? '2. تصحيح MED والتوسيع ثنائي اللغة' : '2. MED Spell Fix & Bilingual Expansion'}
              </div>
              {xray.step5_med_spell_corrections.length > 0 ? (
                <div className="space-y-1">
                  {xray.step5_med_spell_corrections.map((c, idx) => (
                    <div key={idx} className="text-[11px] text-amber-200">
                      <code>{c.original}</code> → <code>{c.corrected}</code>{' '}
                      <span className="text-slate-400">
                        (dist={c.edit_distance}, sim={Math.round(c.similarity * 100)}%)
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-[11px] text-slate-400">
                  {isAr ? 'لا توجد أخطاء إملائية' : 'No spelling errors'}
                </div>
              )}
              <div className="text-[11px] text-slate-300 line-clamp-2">
                <span className="text-slate-500">{isAr ? 'مرادفات ثنائية اللغة:' : 'Bilingual:'}</span>{' '}
                {xray.step6_bilingual_synonym_expansion.slice(0, 8).join(', ') || '—'}
              </div>
              <div className="text-[11px] text-slate-300">
                <span className="text-slate-500">{isAr ? 'جيران التزامن PPMI:' : 'Co-occurrence:'}</span>{' '}
                {xray.step7_cooccurrence_neighbors
                  .slice(0, 5)
                  .map((n) => `${n.word} (${n.cosine})`)
                  .join(' · ') || '—'}
              </div>
            </div>

            <div className="p-3 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5">
              <div className="text-[11px] font-bold text-violet-300">
                {isAr ? '3. تصنيف الأقسام (Linear SVM + NB)' : '3. Category Ensemble (SVM + NB)'}
              </div>
              {xray.step8_ml_predicted_categories.length > 0 ? (
                <div className="space-y-1.5 pt-0.5">
                  {xray.step8_ml_predicted_categories.slice(0, 3).map((cat) => {
                    const pct = Math.round(cat.confidence * 100);
                    return (
                      <div key={cat.category_id} className="space-y-0.5">
                        <div className="flex justify-between text-[11px]">
                          <span>{getCategoryLabel(cat.category_id as any, isAr)}</span>
                          <span className="text-amber-300 font-bold">{pct}%</span>
                        </div>
                        <div className="h-1.5 rounded-full bg-slate-800 overflow-hidden">
                          <div
                            className="h-full bg-gradient-to-r from-amber-400 to-emerald-400 rounded-full"
                            style={{ width: `${Math.min(100, Math.max(4, pct))}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              ) : (
                <div className="text-[11px] text-slate-400">—</div>
              )}
            </div>
          </div>

          {topHit && (
            <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2 text-[11px]">
                <span className="font-bold text-amber-300">
                  {isAr ? 'تفصيل نقاط النتيجة الأولى:' : 'Top Hit Score Breakdown:'}{' '}
                  <span className="text-white">{isAr ? topHit.product.name_ar : topHit.product.name_en}</span>
                </span>
                <span className="text-emerald-300 font-bold">Total = {topHit.score}</span>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2">
                {BREAKDOWN_LABELS.map((b) => {
                  const val = topHit.score_breakdown?.[b.key] ?? 0;
                  return (
                    <div key={b.key} className="p-2 rounded-lg bg-slate-950 border border-slate-800 space-y-1">
                      <div className="text-[10px] text-slate-400">{isAr ? b.ar : b.en}</div>
                      <div className="text-xs font-bold text-white">{val.toFixed(3)}</div>
                      <div className="h-1 rounded bg-slate-800 overflow-hidden">
                        <div
                          className={`h-full ${b.color}`}
                          style={{ width: `${Math.min(100, Math.max(0, Math.round(val * 100)))}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
              {topHit.matched_signals?.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {topHit.matched_signals.map((sig) => (
                    <span
                      key={sig}
                      className="px-2 py-0.5 rounded-md bg-slate-800 text-amber-200 border border-slate-700 text-[10px]"
                    >
                      ✓ {sig}
                    </span>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
