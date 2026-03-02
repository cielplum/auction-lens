"""Generate realistic synthetic art auction data with embedded correlations."""

import csv
import random
from pathlib import Path

ARTISTS = [
    ("Pablo Picasso", "Spanish", 1881, 1973),
    ("Andy Warhol", "American", 1928, 1987),
    ("Claude Monet", "French", 1840, 1926),
    ("Francis Bacon", "British", 1909, 1992),
    ("Gerhard Richter", "German", 1932, 2025),
    ("Jean-Michel Basquiat", "American", 1960, 1988),
    ("Yayoi Kusama", "Japanese", 1929, 2025),
    ("David Hockney", "British", 1937, 2025),
    ("Banksy", "British", 1974, 2025),
    ("Damien Hirst", "British", 1965, 2025),
    ("Takashi Murakami", "Japanese", 1962, 2025),
    ("Cecily Brown", "British", 1969, 2025),
    ("Mark Rothko", "American", 1903, 1970),
    ("Willem de Kooning", "American", 1904, 1997),
    ("Joan Mitchell", "American", 1925, 1992),
    ("Yoshitomo Nara", "Japanese", 1959, 2025),
    ("Jenny Saville", "British", 1970, 2025),
    ("Refik Anadol", "Turkish", 1985, 2025),
    ("Beeple", "American", 1981, 2025),
    ("KAWS", "American", 1974, 2025),
    ("Cindy Sherman", "American", 1954, 2025),
    ("Andreas Gursky", "German", 1955, 2025),
    ("Edward Hopper", "American", 1882, 1967),
    ("Georgia O'Keeffe", "American", 1887, 1986),
    ("Frida Kahlo", "Mexican", 1907, 1954),
    ("Lucian Freud", "British", 1922, 2011),
    ("Zao Wou-Ki", "Chinese-French", 1920, 2013),
    ("Anselm Kiefer", "German", 1945, 2025),
    ("Julie Mehretu", "Ethiopian-American", 1970, 2025),
    ("Njideka Akunyili Crosby", "Nigerian-American", 1983, 2025),
]

MEDIUMS = {
    "Oil on canvas": {"base_mult": 1.0, "weight": 30},
    "Acrylic on canvas": {"base_mult": 0.75, "weight": 18},
    "Watercolor on paper": {"base_mult": 0.45, "weight": 10},
    "Photography": {"base_mult": 0.35, "weight": 10},
    "Digital / AI art": {"base_mult": 0.55, "weight": 8},
    "Mixed media": {"base_mult": 0.65, "weight": 10},
    "Sculpture": {"base_mult": 0.85, "weight": 7},
    "Print / lithograph": {"base_mult": 0.30, "weight": 7},
}

AUCTION_HOUSES = [
    ("Christie's", 1.15),
    ("Sotheby's", 1.12),
    ("Phillips", 1.0),
    ("Bonhams", 0.90),
    ("Heritage Auctions", 0.80),
]

POWER_WORDS = [
    "rare", "provenance", "exhibited", "museum quality", "important",
    "masterwork", "significant", "iconic", "luminous", "monumental",
]

NEUTRAL_WORDS = [
    "signed", "dated", "framed", "titled", "numbered",
    "certificate", "gallery label", "stretcher bar",
]

PROVENANCE_TEMPLATES = [
    "Acquired directly from the artist's studio.",
    "From the private collection of {collector}.",
    "Previously in the collection of the {museum}.",
    "Acquired at {house}, {city}, {decade}.",
    "Estate of the artist; thence by descent.",
    "Gift of the artist to the present owner.",
]

EXHIBITION_TEMPLATES = [
    "Exhibited at the {event}, {year_ex}.",
    "Included in the retrospective at {museum}, {year_ex}.",
    "Shown at {gallery}, {city}, {year_ex}.",
    "Featured in \"{show_title},\" {museum}, {year_ex}.",
]

DESCRIPTION_OPENERS = [
    "A {adj} example from the artist's {period} period.",
    "This {adj} work exemplifies {artist_last}'s exploration of {theme}.",
    "Executed in {year_made}, this {adj} composition captures {theme}.",
    "A {adj} {medium_short} demonstrating the artist's command of {theme}.",
    "{artist_last}'s {adj} treatment of {theme} is on full display here.",
    "Dating from {year_made}, this piece represents a {adj} moment in {artist_last}'s career.",
    "One of a {adj} series exploring {theme}, executed with characteristic precision.",
]

ADJECTIVES_PREMIUM = [
    "luminous", "masterful", "extraordinary", "pivotal", "seminal",
    "remarkable", "striking", "powerful", "exquisite", "important",
]

ADJECTIVES_NEUTRAL = [
    "characteristic", "fine", "typical", "competent", "engaging",
    "accomplished", "appealing", "well-composed", "confident", "assured",
]

THEMES = [
    "color and form", "light and shadow", "the human figure",
    "landscape and memory", "urban isolation", "abstraction",
    "identity and culture", "materiality", "the everyday",
    "digital consciousness", "nature and entropy", "spatial depth",
]

COLLECTORS = [
    "a distinguished European private collector",
    "an American corporate collection",
    "a prominent New York family",
    "a Swiss private collection",
    "an Asian private collector",
]

MUSEUMS = [
    "Museum of Modern Art, New York",
    "Tate Modern, London",
    "Centre Pompidou, Paris",
    "Guggenheim Museum, New York",
    "Kunsthalle Basel",
]

GALLERIES = [
    "Gagosian Gallery", "Pace Gallery", "Hauser & Wirth",
    "David Zwirner", "White Cube",
]

CITIES = ["New York", "London", "Paris", "Basel", "Hong Kong", "Tokyo"]

EVENTS = [
    "Venice Biennale", "Documenta", "Art Basel",
    "Whitney Biennial", "Frieze London",
]

SHOW_TITLES = [
    "New Perspectives", "Beyond the Surface", "Material Worlds",
    "The Shape of Things", "Forms of Silence", "Light and Matter",
]


def _pick_medium():
    names = list(MEDIUMS.keys())
    weights = [MEDIUMS[m]["weight"] for m in names]
    return random.choices(names, weights=weights, k=1)[0]


def _pick_house():
    return random.choice(AUCTION_HOUSES)


def _generate_description(artist, medium, year_made, will_be_premium):
    """Build a 1-3 sentence catalogue description."""
    artist_last = artist[0].split()[-1]
    medium_short = medium.split(" on ")[0] if " on " in medium else medium.lower()

    adj_pool = ADJECTIVES_PREMIUM if will_be_premium else ADJECTIVES_NEUTRAL
    adj = random.choice(adj_pool)
    theme = random.choice(THEMES)

    opener = random.choice(DESCRIPTION_OPENERS).format(
        adj=adj,
        period=random.choice(["early", "middle", "mature", "late"]),
        artist_last=artist_last,
        theme=theme,
        year_made=year_made,
        medium_short=medium_short,
    )

    sentences = [opener]

    if will_be_premium and random.random() < 0.7:
        year_ex = random.randint(max(year_made, artist[2] + 20), min(2024, artist[3]))
        ex_template = random.choice(EXHIBITION_TEMPLATES)
        sentences.append(ex_template.format(
            event=random.choice(EVENTS),
            museum=random.choice(MUSEUMS),
            gallery=random.choice(GALLERIES),
            city=random.choice(CITIES),
            year_ex=year_ex,
            show_title=random.choice(SHOW_TITLES),
        ))

    if will_be_premium and random.random() < 0.65:
        prov_template = random.choice(PROVENANCE_TEMPLATES)
        sentences.append(prov_template.format(
            collector=random.choice(COLLECTORS),
            museum=random.choice(MUSEUMS),
            house=random.choice([h[0] for h in AUCTION_HOUSES]),
            city=random.choice(CITIES),
            decade=f"{(year_made // 10) * 10}s",
        ))

    if will_be_premium and random.random() < 0.5:
        pw = random.choice(POWER_WORDS)
        if pw not in " ".join(sentences).lower():
            extras = [
                f"A {pw} work from this period.",
                f"Considered a {pw} addition to any collection.",
                f"With {pw} documented throughout.",
            ]
            sentences.append(random.choice(extras))

    if not will_be_premium and random.random() < 0.4:
        nw = random.choice(NEUTRAL_WORDS)
        extras = [
            f"Signed and {nw} on the reverse.",
            f"With {nw} attached.",
            f"Bears {nw} verso.",
        ]
        sentences.append(random.choice(extras))

    return " ".join(sentences[:3])


def _generate_prices(medium, house_mult, will_be_premium):
    """Generate estimate range and hammer price with realistic variance."""
    base = random.uniform(5000, 500000)
    medium_mult = MEDIUMS[medium]["base_mult"]
    base *= medium_mult * house_mult

    estimate_low = round(base * random.uniform(0.85, 1.0), -2)
    estimate_high = round(base * random.uniform(1.2, 1.6), -2)

    midpoint = (estimate_low + estimate_high) / 2

    if will_be_premium:
        ratio = random.uniform(1.05, 2.8)
    else:
        ratio = random.uniform(0.5, 1.15)

    hammer = round(midpoint * ratio, -2)
    hammer = max(hammer, 100)

    return int(estimate_low), int(estimate_high), int(hammer)


def generate_dataset(output_path, n_rows=250):
    """Generate synthetic auction dataset and write to CSV."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for i in range(1, n_rows + 1):
        artist = random.choice(ARTISTS)
        medium = _pick_medium()
        house_name, house_mult = _pick_house()

        career_start = artist[2] + 18
        career_end = min(artist[3], 2024)
        if career_start >= career_end:
            career_start = artist[2] + 15
        year_made = random.randint(career_start, career_end)

        sale_start = max(year_made + 1, 2000)
        sale_year = random.randint(sale_start, max(sale_start, 2024))

        will_be_premium = random.random() < 0.35

        est_low, est_high, hammer = _generate_prices(
            medium, house_mult, will_be_premium
        )
        description = _generate_description(
            artist, medium, year_made, will_be_premium
        )

        title_templates = [
            f"Untitled ({random.choice(THEMES).title()})",
            f"Composition No. {random.randint(1, 99)}",
            f"Study for {random.choice(THEMES).title()}",
            f"{random.choice(THEMES).title()}",
            f"Untitled",
            f"No. {random.randint(1, 50)}",
            f"{random.choice(['Red', 'Blue', 'Black', 'White', 'Green', 'Gold'])} "
            f"{random.choice(['Field', 'Figure', 'Landscape', 'Interior', 'Composition'])}",
        ]

        rows.append({
            "lot_number": i,
            "title": random.choice(title_templates),
            "artist": artist[0],
            "medium": medium,
            "year": year_made,
            "sale_year": sale_year,
            "auction_house": house_name,
            "estimate_low": est_low,
            "estimate_high": est_high,
            "hammer_price": hammer,
            "description": description,
        })

    fieldnames = [
        "lot_number", "title", "artist", "medium", "year", "sale_year",
        "auction_house", "estimate_low", "estimate_high", "hammer_price",
        "description",
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"  Generated {len(rows)} auction lots -> {output_path}")
    return output_path
