"""NLP analysis of auction descriptions and price correlations."""

import pandas as pd
import spacy
from collections import Counter


POWER_KEYWORDS = {
    "rare", "provenance", "exhibited", "museum", "important",
    "masterwork", "significant", "iconic", "luminous", "monumental",
    "masterful", "extraordinary", "pivotal", "seminal", "remarkable",
    "striking", "powerful", "exquisite", "retrospective",
}

STOP_DESCRIPTORS = {
    "the", "a", "an", "this", "that", "with", "from", "and", "for",
    "its", "his", "her", "their", "one", "also", "been", "being",
    "would", "could", "should", "which", "where", "when", "there",
    "here", "very", "more", "most", "other", "such", "each", "every",
}


def _load_data(csv_path):
    df = pd.read_csv(csv_path)
    midpoint = (df["estimate_low"] + df["estimate_high"]) / 2
    df["estimate_mid"] = midpoint
    df["hammer_ratio"] = df["hammer_price"] / midpoint
    df["above_estimate"] = df["hammer_price"] > df["estimate_high"]
    return df


def _extract_keywords(nlp, texts):
    """Extract descriptive terms from each text using spaCy."""
    all_keywords = []
    for doc in nlp.pipe(texts, batch_size=50):
        keywords = set()
        for token in doc:
            lower = token.text.lower()
            if (
                token.pos_ in ("ADJ", "NOUN")
                and not token.is_stop
                and lower not in STOP_DESCRIPTORS
                and len(lower) > 2
                and token.is_alpha
            ):
                keywords.add(lower)
        for ent in doc.ents:
            if ent.label_ in ("ORG", "GPE", "EVENT", "WORK_OF_ART"):
                keywords.add(ent.text.lower())
        all_keywords.append(keywords)
    return all_keywords


def _keyword_analysis(df, all_keywords):
    """Analyze which keywords correlate with above-estimate sales."""
    above_mask = df["above_estimate"].values
    below_mask = ~above_mask

    above_counter = Counter()
    below_counter = Counter()
    total_counter = Counter()

    for i, kws in enumerate(all_keywords):
        total_counter.update(kws)
        if above_mask[i]:
            above_counter.update(kws)
        else:
            below_counter.update(kws)

    n_above = above_mask.sum()
    n_below = below_mask.sum()

    keyword_stats = []
    for word, count in total_counter.items():
        if count < 5:
            continue
        above_freq = above_counter.get(word, 0) / max(n_above, 1)
        below_freq = below_counter.get(word, 0) / max(n_below, 1)
        lift = above_freq / max(below_freq, 0.001)

        keyword_stats.append({
            "keyword": word,
            "total_count": count,
            "above_count": above_counter.get(word, 0),
            "below_count": below_counter.get(word, 0),
            "above_freq": round(above_freq, 3),
            "below_freq": round(below_freq, 3),
            "lift": round(lift, 2),
        })

    keyword_df = pd.DataFrame(keyword_stats)
    if not keyword_df.empty:
        keyword_df = keyword_df.sort_values("lift", ascending=False)
    return keyword_df


def _medium_analysis(df):
    """Analyze hammer ratio by medium."""
    medium_stats = (
        df.groupby("medium")
        .agg(
            count=("hammer_ratio", "size"),
            mean_ratio=("hammer_ratio", "mean"),
            median_ratio=("hammer_ratio", "median"),
            pct_above=("above_estimate", "mean"),
        )
        .reset_index()
    )
    medium_stats["pct_above"] = (medium_stats["pct_above"] * 100).round(1)
    medium_stats["mean_ratio"] = medium_stats["mean_ratio"].round(3)
    medium_stats["median_ratio"] = medium_stats["median_ratio"].round(3)
    return medium_stats.sort_values("mean_ratio", ascending=False)


def _year_trend(df):
    """Analyze hammer ratio trend by sale year."""
    year_stats = (
        df.groupby("sale_year")
        .agg(
            count=("hammer_ratio", "size"),
            mean_ratio=("hammer_ratio", "mean"),
            pct_above=("above_estimate", "mean"),
        )
        .reset_index()
    )
    year_stats["pct_above"] = (year_stats["pct_above"] * 100).round(1)
    year_stats["mean_ratio"] = year_stats["mean_ratio"].round(3)
    return year_stats.sort_values("sale_year")


def _entity_analysis(nlp, texts):
    """Extract named entities for provenance/exhibition analysis."""
    entity_counts = Counter()
    entity_types = Counter()
    for doc in nlp.pipe(texts, batch_size=50):
        for ent in doc.ents:
            if ent.label_ in ("ORG", "GPE", "EVENT", "WORK_OF_ART", "PERSON"):
                entity_counts[ent.text] += 1
                entity_types[ent.label_] += 1
    top_entities = entity_counts.most_common(20)
    return {
        "top_entities": top_entities,
        "entity_type_dist": dict(entity_types),
    }


def _compute_summary(df, keyword_df, medium_stats):
    """Compute high-level summary statistics."""
    n_above = df["above_estimate"].sum()
    n_total = len(df)

    top_premium_keywords = []
    if not keyword_df.empty:
        premium = keyword_df[keyword_df["lift"] > 1.5].head(10)
        top_premium_keywords = premium["keyword"].tolist()

    best_medium = "N/A"
    worst_medium = "N/A"
    if not medium_stats.empty:
        best_medium = medium_stats.iloc[0]["medium"]
        worst_medium = medium_stats.iloc[-1]["medium"]

    return {
        "total_lots": n_total,
        "above_estimate_count": int(n_above),
        "above_estimate_pct": round(n_above / n_total * 100, 1),
        "mean_hammer_ratio": round(df["hammer_ratio"].mean(), 3),
        "median_hammer_ratio": round(df["hammer_ratio"].median(), 3),
        "top_premium_keywords": top_premium_keywords,
        "best_performing_medium": best_medium,
        "worst_performing_medium": worst_medium,
        "total_sale_value": int(df["hammer_price"].sum()),
        "avg_hammer_price": int(df["hammer_price"].mean()),
    }


def run_analysis(csv_path):
    """Run the full analysis pipeline. Returns a dict of results."""
    print("  Loading data...")
    df = _load_data(csv_path)

    print("  Loading spaCy model...")
    nlp = spacy.load("en_core_web_sm")

    texts = df["description"].tolist()

    print("  Extracting keywords...")
    all_keywords = _extract_keywords(nlp, texts)
    df["keywords"] = [", ".join(sorted(kws)) for kws in all_keywords]

    print("  Analyzing keyword correlations...")
    keyword_df = _keyword_analysis(df, all_keywords)

    print("  Analyzing by medium...")
    medium_stats = _medium_analysis(df)

    print("  Analyzing year trends...")
    year_stats = _year_trend(df)

    print("  Extracting entities...")
    entity_info = _entity_analysis(nlp, texts)

    print("  Computing summary...")
    summary = _compute_summary(df, keyword_df, medium_stats)

    return {
        "df": df,
        "keyword_df": keyword_df,
        "medium_stats": medium_stats,
        "year_stats": year_stats,
        "entity_info": entity_info,
        "summary": summary,
    }
