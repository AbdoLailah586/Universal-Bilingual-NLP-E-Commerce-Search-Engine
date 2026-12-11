export interface SpellCorrection {
  original: string;
  corrected: string;
  edit_distance: number;
  similarity: number;
  backtrace_ops: string[];
  method: string;
}

export interface PredictedCategory {
  category_id: string;
  confidence: number;
  method?: string;
}

export interface NLPSearchHit {
  product: {
    id: string;
    name_ar?: string;
    name_en?: string;
    category_id?: string;
    category_ar?: string;
    price?: number;
    original_price?: number | null;
    is_on_offer?: boolean;
    discount_percent?: number;
    image_url?: string;
  };
  score: number;
  score_breakdown: Record<string, number>;
  matched_signals: string[];
}

export interface NLPXRay {
  step1_raw_query: string;
  step2_regex_intent_triggers: string[];
  step3_content_query: string;
  step4_removed_stopwords: string[];
  step5_med_spell_corrections: SpellCorrection[];
  step6_bilingual_synonym_expansion: string[];
  step7_cooccurrence_neighbors: Array<{ word: string; cosine: number }>;
  step8_ml_predicted_categories: PredictedCategory[];
  final_primary_query: string;
  final_expanded_query: string;
}

export interface NLPSearchResponse {
  store_id: string;
  query: string;
  corrected_query: string;
  did_you_mean: SpellCorrection[];
  intent: {
    raw_query: string;
    cleaned_query: string;
    content_query: string;
    want_offers: boolean;
    sort_by: string;
    min_price: number | null;
    max_price: number | null;
    in_stock_only: boolean;
    intent_triggers: string[];
    removed_stopwords: string[];
  };
  predicted_categories: PredictedCategory[];
  total_hits: number;
  results: NLPSearchHit[];
  fallback_note: string | null;
  xray: NLPXRay | null;
  latency_ms: number;
}

export interface NLPSuggestItem {
  id: string;
  item_type: string;
  name_ar: string;
  name_en: string;
  category_id: string;
  category_ar: string;
  price: number;
  original_price: number | null;
  is_on_offer: boolean;
  discount_percent: number;
  image_url: string;
  score: number;
  matched_signals: string[];
}

export interface NLPSuggestResponse {
  query: string;
  did_you_mean: SpellCorrection[];
  categories: PredictedCategory[];
  suggestions: NLPSuggestItem[];
}

const STORAGE_KEY = 'joe_nlp_enabled';
const TOGGLE_EVENT = 'joe:nlp-toggle';
export const NLP_STORE_ID = 'joe-store';

export function readNlpEnabled(): boolean {
  if (typeof window === 'undefined') return true;
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    return raw === null ? true : raw !== 'false';
  } catch {
    return true;
  }
}

export function setNlpEnabledPref(enabled: boolean): void {
  if (typeof window === 'undefined') return;
  try {
    window.localStorage.setItem(STORAGE_KEY, String(enabled));
  } catch {
    // ignore storage restriction
  }
  window.dispatchEvent(new CustomEvent<boolean>(TOGGLE_EVENT, { detail: enabled }));
}

export function onNlpToggle(listener: (enabled: boolean) => void): () => void {
  if (typeof window === 'undefined') return () => {};
  const handler = (ev: Event) => {
    const custom = ev as CustomEvent<boolean>;
    listener(Boolean(custom.detail));
  };
  window.addEventListener(TOGGLE_EVENT, handler);
  return () => window.removeEventListener(TOGGLE_EVENT, handler);
}

export async function fetchNlpSuggest(
  query: string,
  limit = 6,
  signal?: AbortSignal
): Promise<NLPSuggestResponse | null> {
  const q = query.trim();
  if (!q) return null;
  try {
    const params = new URLSearchParams({ q, limit: String(limit) });
    const res = await fetch(
      `/api/nlp/stores/${NLP_STORE_ID}/suggest?${params.toString()}`,
      { method: 'GET', signal, headers: { Accept: 'application/json' } }
    );
    if (!res.ok) return null;
    return (await res.json()) as NLPSuggestResponse;
  } catch {
    return null;
  }
}

export async function fetchNlpSearch(
  params: {
    query: string;
    top_k?: number;
    category_filter?: string | null;
    include_xray?: boolean;
  },
  signal?: AbortSignal
): Promise<NLPSearchResponse | null> {
  const q = params.query.trim();
  if (!q) return null;
  try {
    const res = await fetch(`/api/nlp/stores/${NLP_STORE_ID}/search`, {
      method: 'POST',
      signal,
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({
        query: q,
        top_k: params.top_k ?? 500,
        category_filter: params.category_filter ?? null,
        include_xray: params.include_xray ?? true,
      }),
    });
    if (!res.ok) return null;
    return (await res.json()) as NLPSearchResponse;
  } catch {
    return null;
  }
}
