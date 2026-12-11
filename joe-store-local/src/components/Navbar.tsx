import React, { useState, useRef, useEffect } from "react";
import {
  Search,
  ShoppingBag,
  Heart,
  Menu,
  X,
  MapPin,
  Languages,
  LayoutDashboard,
  ArrowUpLeft,
  Grid2X2,
  ChevronLeft,
  ChevronRight,
  Sun,
  Moon,
  Phone,
  Sparkles,
} from "lucide-react";
import { useStore } from "../context/StoreContext";
import { useLanguage } from "../context/LanguageContext";
import { useAuth } from "../context/AuthContext";
import { AccountMenu } from "./AccountMenu";
import { JoeStoreLogo } from "./JoeStoreLogo";
import { CategoryKey, Product } from "../types";
import { priceLabel } from "../utils/amazonEnricher";
import { getOptimizedImageUrl, getImageFallbackUrl } from "../utils/imageUrl";
import {
  fetchNlpSuggest,
  NLPSuggestResponse,
  readNlpEnabled,
  setNlpEnabledPref,
  onNlpToggle,
} from "../services/nlpSearchClient";
import { getCategoryLabel } from "../utils/categories";

export const Navbar: React.FC = () => {
  const {
    cartCount,
    cartSubtotal,
    setIsCartOpen,
    wishlist,
    currentTab,
    navigate,
    searchQuery,
    setSearchQuery,
    selectedCategory,
    products,
    trackActivity,
    settings,
    themeMode,
    toggleThemeMode,
  } = useStore();
  const { t, language, toggleLanguage, formatPrice } = useLanguage();
  const { canAccessAdmin: isAdmin } = useAuth();
  const ar = language === "ar";
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchFocused, setSearchFocused] = useState(false);
  const searchRef = useRef<HTMLDivElement>(null);
  const headerRef = useRef<HTMLElement>(null);
  const menu = useRef<HTMLDialogElement>(null);
  const categories: { key: CategoryKey; ar: string; en: string }[] = [
    { key: "iphones", ar: "هواتف آيفون", en: "iPhones" },
    { key: "feature_phones", ar: "هواتف زراير", en: "Feature Phones" },
    { key: "chargers", ar: "شواحن", en: "Chargers" },
    { key: "cables", ar: "كابلات", en: "Cables" },
    { key: "car_chargers", ar: "شواحن سيارات", en: "Car Chargers" },
    { key: "wireless_chargers", ar: "شواحن لاسلكية", en: "Wireless Chargers" },
    { key: "headsets", ar: "سماعات هيدسيت", en: "Headsets" },
    { key: "headphones", ar: "سماعات هيدفون", en: "Headphones" },
    { key: "smartwatches", ar: "ساعات ذكية", en: "Smartwatches" },
    { key: "powerbanks", ar: "باور بانك", en: "Power banks" },
    { key: "cases_protection", ar: "كفرات وحماية", en: "Cases & protection" },
    { key: "smart_rings", ar: "خواتم التسبيح", en: "Smart Rings" },
    { key: "accessories", ar: "إكسسوارات", en: "Accessories" },
  ];
  const browse = (category: CategoryKey = "all") => {
    navigate("catalog", undefined, { category, search: "" });
    setMenuOpen(false);
    setSearchFocused(false);
  };
  const search = () => {
    if (searchQuery.trim())
      trackActivity("search", undefined, {
        query: searchQuery.trim(),
        category: "all",
      });
    setSearchFocused(false);
    navigate("catalog", undefined, { category: "all", search: searchQuery });
  };
  const results = searchQuery.trim()
    ? products
        .filter((p) => {
          const text =
            `${p.name_ar} ${p.name_en} ${p.brand} ${p.storage || ""}`.toLowerCase();
          return (
            p.is_active !== false &&
            text.includes(searchQuery.trim().toLowerCase())
          );
        })
        .slice(0, 5)
    : [];

  const [nlpEnabled, setNlpEnabled] = useState<boolean>(readNlpEnabled);
  const [nlpSuggest, setNlpSuggest] = useState<NLPSuggestResponse | null>(null);
  const [nlpSuggestLoading, setNlpSuggestLoading] = useState(false);

  useEffect(() => onNlpToggle(setNlpEnabled), []);

  useEffect(() => {
    const q = searchQuery.trim();
    if (!nlpEnabled || !q) {
      setNlpSuggest(null);
      setNlpSuggestLoading(false);
      return;
    }
    const ctrl = new AbortController();
    setNlpSuggestLoading(true);
    const timer = window.setTimeout(async () => {
      const data = await fetchNlpSuggest(q, 5, ctrl.signal);
      if (!ctrl.signal.aborted) {
        setNlpSuggest(data);
        setNlpSuggestLoading(false);
      }
    }, 150);
    return () => {
      window.clearTimeout(timer);
      ctrl.abort();
    };
  }, [searchQuery, nlpEnabled]);

  const smartDropdownItems: Array<{ product: Product; signals: string[] }> = (() => {
    if (!searchQuery.trim()) return [];
    if (nlpEnabled && nlpSuggest !== null) {
      const byId = new Map(products.map((p) => [p.id, p]));
      return nlpSuggest.suggestions
        .map((s) => {
          const found = byId.get(s.id);
          if (found) return { product: found, signals: s.matched_signals || [] };
          return {
            product: {
              id: s.id,
              name_ar: s.name_ar,
              name_en: s.name_en,
              price: s.price,
              original_price: s.original_price ?? undefined,
              images: [s.image_url || "/product-placeholder.svg"],
              category: s.category_id as CategoryKey,
              brand: "",
              condition: "brand_new",
              stock: 1,
              in_stock: true,
              description_ar: "",
              description_en: "",
              specs: {},
              warranty_months: 0,
              rating: 0,
              reviews_count: 0,
            } as Product,
            signals: s.matched_signals || [],
          };
        })
        .slice(0, 5);
    }
    return results.map((product) => ({ product, signals: [] }));
  })();

  useEffect(() => {
    const measure = () => {
      if (headerRef.current)
        document.documentElement.style.setProperty(
          "--store-header-height",
          `${headerRef.current.getBoundingClientRect().height}px`,
        );
    };
    measure();
    const observer =
      typeof ResizeObserver !== "undefined"
        ? new ResizeObserver(measure)
        : null;
    if (headerRef.current) observer?.observe(headerRef.current);
    window.addEventListener("resize", measure);
    return () => {
      observer?.disconnect();
      window.removeEventListener("resize", measure);
    };
  }, []);
  useEffect(() => {
    const close = (e: MouseEvent) => {
      if (!searchRef.current?.contains(e.target as Node))
        setSearchFocused(false);
    };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);
  useEffect(() => {
    if (menuOpen) menu.current?.showModal();
    else menu.current?.close();
    if (!menuOpen) return;
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = previous;
    };
  }, [menuOpen]);

  return (
    <>
      <header
        ref={headerRef}
        data-testid="store-header"
        className="joe-navbar sticky top-0 z-40"
      >
        <div className="joe-utility">
          <div className="joe-container">
            <span>
              <MapPin size={13} />
              {ar
                ? "جو ستور · المنصورة، شارع الإمام محمد عبده"
                : "JOE STORE · Mansoura, Imam Mohamed Abdo St."}
            </span>
            <div>
              {settings.store_phone && (
                <a
                  href={`tel:${settings.store_phone}`}
                  className="hidden sm:inline-flex items-center gap-1 hover:text-amber-800 font-outfit font-semibold"
                  dir="ltr"
                >
                  <Phone size={12} />
                  <span>{settings.store_phone}</span>
                </a>
              )}
              <button onClick={() => navigate("track-order")}>
                {t("trackOrder")}
              </button>
              <button
                onClick={toggleLanguage}
                aria-label={ar ? "Switch to English" : "التحويل للعربية"}
              >
                <Languages size={13} />
                {ar ? "English" : "العربية"}
              </button>
              {isAdmin && (
                <button onClick={() => navigate("admin")}>
                  <LayoutDashboard size={13} />
                  <span>{ar ? "الإدارة" : "Admin"}</span>
                </button>
              )}
            </div>
          </div>
        </div>
        <div className="joe-container joe-header-main">
          <button
            className="joe-mobile-menu joe-header-icon"
            onClick={() => setMenuOpen(true)}
            aria-label={ar ? "فتح القائمة" : "Open menu"}
            aria-expanded={menuOpen}
          >
            <Menu size={22} />
          </button>
          <button
            onClick={() => navigate("home")}
            className="joe-header-logo"
            aria-label={ar ? "العودة للرئيسية" : "Back to home"}
          >
            <JoeStoreLogo showSubtitle={false} size="md" />
          </button>
          <div ref={searchRef} className="joe-header-search">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                search();
              }}
              role="search"
            >
              <Search size={19} aria-hidden="true" />
              <input
                aria-label={ar ? "ابحث في المنتجات" : "Search products"}
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onFocus={() => setSearchFocused(true)}
                onKeyDown={(e) => {
                  if (e.key === "Escape") setSearchFocused(false);
                }}
                placeholder={
                  ar
                    ? nlpEnabled
                      ? "ابحث بالعامية أو الإنجليزي (مثال: أرخص ساعة ذكية)..."
                      : "إيه اللي بتدوّر عليه؟"
                    : nlpEnabled
                    ? "Smart NLP search (try cheapest smartwatch)..."
                    : "What are you looking for?"
                }
              />
              <button
                type="button"
                className={`joe-nlp-toggle-btn ${nlpEnabled ? "is-active" : ""}`}
                onClick={() => setNlpEnabledPref(!nlpEnabled)}
                aria-pressed={nlpEnabled}
                title={
                  ar
                    ? nlpEnabled
                      ? "محرك البحث الذكي NLP مفعّل (اضغط للمقارنة بالبحث العادي)"
                      : "تفعيل محرك البحث الذكي NLP"
                    : nlpEnabled
                    ? "LexiSearch NLP active"
                    : "Enable LexiSearch NLP"
                }
              >
                <Sparkles size={12} />
                <span>NLP</span>
              </button>
              <button
                type="submit"
                aria-label={ar ? "بحث في المنتجات" : "Search products"}
              >
                {ar ? "بحث" : "Search"}
              </button>
            </form>
            {searchFocused &&
              searchQuery.trim().length > 0 &&
              (smartDropdownItems.length > 0 ||
                (nlpEnabled && nlpSuggest !== null)) && (
                <div className="joe-search-results">
                  <div className="joe-nlp-head">
                    <span>
                      {nlpEnabled
                        ? nlpSuggestLoading
                          ? ar
                            ? "جارٍ التحليل الدلالي NLP..."
                            : "LexiSearch analyzing..."
                          : ar
                          ? "نتائج ذكية (LexiSearch NLP ✨)"
                          : "Smart NLP Results ✨"
                        : ar
                        ? "نتائج سريعة (بحث نصي)"
                        : "Quick results (Substring)"}
                    </span>
                    {nlpEnabled && nlpSuggest?.categories?.[0] && (
                      <span className="font-bold text-amber-800">
                        {getCategoryLabel(
                          nlpSuggest.categories[0].category_id as CategoryKey,
                          ar
                        )}{" "}
                        ({Math.round(nlpSuggest.categories[0].confidence * 100)}%)
                      </span>
                    )}
                  </div>
                  {nlpEnabled && nlpSuggest?.did_you_mean?.length ? (
                    <button
                      type="button"
                      className="joe-nlp-dym-banner"
                      onClick={() =>
                        setSearchQuery(
                          nlpSuggest.did_you_mean
                            .map((c) => c.corrected)
                            .join(" ")
                        )
                      }
                    >
                      <span>
                        {ar ? "هل تقصد:" : "Did you mean:"}{" "}
                        {nlpSuggest.did_you_mean[0].corrected}؟
                      </span>
                    </button>
                  ) : null}
                  {smartDropdownItems.length === 0 && !nlpSuggestLoading ? (
                    <div className="joe-nlp-empty">
                      {ar
                        ? "لم يجد المحرك منتجات مطابقة (تم حجب النتائج العشوائية)"
                        : "No semantically relevant products found"}
                    </div>
                  ) : (
                    smartDropdownItems.map(({ product: p, signals }) => (
                      <button
                        key={p.id}
                        onClick={() => {
                          navigate("product", p.id);
                          setSearchFocused(false);
                        }}
                      >
                        <img
                          src={getOptimizedImageUrl(p.images[0], "thumb")}
                          alt=""
                          loading="lazy"
                          decoding="async"
                          width={40}
                          height={40}
                          onError={(e) => {
                            const next = getImageFallbackUrl(
                              e.currentTarget.src,
                              p.images[0]
                            );
                            if (next === "/product-placeholder.svg")
                              e.currentTarget.onerror = null;
                            e.currentTarget.src = next;
                          }}
                        />
                        <span>
                          <strong>{ar ? p.name_ar : p.name_en}</strong>
                          <small>{priceLabel(p, language, formatPrice)}</small>
                          {nlpEnabled && signals[0] && (
                            <span className="joe-nlp-signal-chip">
                              {signals[0]}
                            </span>
                          )}
                        </span>
                      </button>
                    ))
                  )}
                  <button className="joe-search-all" onClick={search}>
                    {ar
                      ? nlpEnabled
                        ? "عرض كل النتائج + أشعة X-Ray"
                        : "عرض كل النتائج"
                      : "See all results"}
                    {ar ? <ChevronLeft size={16} /> : <ChevronRight size={16} />}
                  </button>
                </div>
              )}
          </div>
          <div className="joe-header-controls">
            <button
              type="button"
              onClick={toggleThemeMode}
              className="joe-header-icon"
              aria-label={themeMode === 'dark' ? (ar ? 'التبديل للوضع النهاري' : 'Switch to light mode') : (ar ? 'التبديل للوضع الداكن' : 'Switch to dark mode')}
              title={themeMode === 'dark' ? (ar ? 'الوضع النهاري' : 'Light mode') : (ar ? 'الوضع الداكن' : 'Dark mode')}
            >
              {themeMode === 'dark' ? <Sun size={19} /> : <Moon size={19} />}
            </button>
            <AccountMenu />
            <button
              className="joe-header-icon joe-wishlist-button"
              aria-label={t("wishlist")}
              onClick={() =>
                navigate("wishlist", undefined, { category: "all", search: "" })
              }
            >
              <Heart size={21} />
              {wishlist.length > 0 && (
                <span className="joe-count">{wishlist.length}</span>
              )}
            </button>
            <button
              className="joe-cart-button"
              onClick={() => setIsCartOpen(true)}
              aria-label={`${t("cart")} (${cartCount})`}
            >
              <span className="relative">
                <ShoppingBag size={21} />
                {cartCount > 0 && (
                  <span className="joe-count">{cartCount}</span>
                )}
              </span>
              <span className="joe-cart-label">
                <small>{t("cart")}</small>
                <strong>{formatPrice(cartSubtotal)}</strong>
              </span>
            </button>
          </div>
        </div>
        <nav
          className="joe-header-nav"
          aria-label={ar ? "أقسام المتجر" : "Store navigation"}
        >
          <div className="joe-container">
            <button
              className="joe-nav-all"
              aria-current={
                currentTab === "catalog" && selectedCategory === "all"
                  ? "page"
                  : undefined
              }
              onClick={() => browse()}
            >
              <Grid2X2 size={16} />
              {ar ? "كل المنتجات" : "All products"}
            </button>
            {categories.map((cat) => (
              <button
                key={cat.key}
                aria-current={
                  currentTab === "catalog" && selectedCategory === cat.key
                    ? "page"
                    : undefined
                }
                onClick={() => browse(cat.key)}
              >
                {ar ? cat.ar : cat.en}
              </button>
            ))}
            <button
              className="joe-nav-offers"
              onClick={() =>
                navigate("deals", undefined, { category: "all", search: "" })
              }
            >
              <span className="joe-status-dot" />
              {ar ? "العروض" : "Offers"}
              <ArrowUpLeft size={15} />
            </button>
          </div>
        </nav>
      </header>
      <dialog
        ref={menu}
        aria-label={ar ? "قائمة المتجر" : "Store menu"}
        className="joe-menu-dialog"
        onCancel={() => setMenuOpen(false)}
        onClick={(e) => {
          if (e.target === e.currentTarget) setMenuOpen(false);
        }}
      >
        <div className="joe-menu-panel">
          <div className="joe-menu-top">
            <JoeStoreLogo size="sm" showSubtitle={false} />
            <button
              onClick={() => setMenuOpen(false)}
              className="joe-header-icon"
              aria-label={ar ? "إغلاق القائمة" : "Close menu"}
            >
              <X size={21} />
            </button>
          </div>
          <h2>{ar ? "كل اللي محتاجه" : "Your everyday essentials"}</h2>
          <button
            onClick={() => {
              navigate("home");
              setMenuOpen(false);
            }}
          >
            {ar ? "الرئيسية" : "Home"}
          </button>
          <button onClick={() => browse()}>
            {ar ? "كل المنتجات" : "All products"}
          </button>
          {categories.map((cat) => (
            <button key={cat.key} onClick={() => browse(cat.key)}>
              {ar ? cat.ar : cat.en}
              <ArrowUpLeft size={17} />
            </button>
          ))}
          <div className="joe-menu-extra">
            {(
              [
                ["brands", "الماركات", "Brands"],
                ["finder", "مساعد الشراء", "Buying assistant"],
                ["bundles", "جمّع باقتك", "Build your set"],
                ["track-order", "تتبع طلبك", "Track your order"],
                ["help", "المساعدة", "Help"],
              ] as const
            ).map(([tab, a, en]) => (
              <button
                key={tab}
                onClick={() => {
                  navigate(tab);
                  setMenuOpen(false);
                }}
              >
                {ar ? a : en}
              </button>
            ))}
            {isAdmin && (
              <button
                onClick={() => {
                  navigate("admin");
                  setMenuOpen(false);
                }}
              >
                {ar ? "لوحة الإدارة" : "Administration"}
              </button>
            )}
          </div>
          <button
            onClick={() => {
              toggleLanguage();
              setMenuOpen(false);
            }}
          >
            <Languages size={17} />
            {ar ? "English" : "العربية"}
          </button>
        </div>
      </dialog>
    </>
  );
};
