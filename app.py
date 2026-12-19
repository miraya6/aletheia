
import streamlit as st
import requests

st.set_page_config(
    page_title="Aletheia | Research Library",
    page_icon="✦",
    layout="wide"
)

API = "https://api.openalex.org/works"

# -------------------------------
# DESIGN
# -------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #faf9f6;
}
.block-container {
    max-width: 1150px;
    padding-top: 3rem;
}
h1 {
    letter-spacing: -2px;
}
.subtitle {
    color: #777;
    font-size: 17px;
}
</style>
""", unsafe_allow_html=True)

st.title("✦ Aletheia")
st.markdown(
    '<p class="subtitle">A discovery engine for knowledge, research and symbolism.</p>',
    unsafe_allow_html=True
)

st.divider()

# -------------------------------
# RESEARCH CATEGORIES
# -------------------------------

categories = {
    "Economics": "economics",
    "International Relations": "international relations geopolitics diplomacy",
    "English Literature": "English literature literary criticism literary studies",
    "Flowers & Symbolism": "flower symbolism cultural history literature"
}

# -------------------------------
# FLOWER DATABASE
# -------------------------------

flowers = {
    "poppy": {
        "meaning": "Remembrance, sleep, consolation and peace.",
        "history": """
The poppy has different symbolic meanings across cultures and
historical periods. Red poppies are particularly associated with
remembrance in modern commemorative traditions.

In classical mythology, poppies have also been associated with
sleep and forgetfulness.
"""
    },

    "rose": {
        "meaning": "Love, passion, beauty and devotion.",
        "history": """
Roses have appeared throughout poetry, mythology, religious art
and cultural traditions. They are particularly associated with
romantic love, although their meanings vary by colour and context.
"""
    },

    "lily": {
        "meaning": "Purity, renewal, mourning and spirituality.",
        "history": """
Lilies have a significant place in religious imagery, classical
art and literature. Their symbolism differs across traditions.
"""
    },

    "violet": {
        "meaning": "Modesty, faithfulness, remembrance and humility.",
        "history": """
Violets appear in classical mythology and poetry, often carrying
associations with modesty, loyalty and remembrance.
"""
    },

    "forget-me-not": {
        "meaning": "Memory, faithful love and enduring connection.",
        "history": """
The flower's name has helped establish its association with
remembrance, loyalty and lasting affection in literature and folklore.
"""
    },

    "sunflower": {
        "meaning": "Devotion, warmth, loyalty and optimism.",
        "history": """
Sunflowers are frequently interpreted through their association
with sunlight, devotion and warmth in art and popular culture.
"""
    },

    "tulip": {
        "meaning": "Love, elegance, renewal and spring.",
        "history": """
Tulips have an important cultural history in Ottoman and Dutch
traditions and appear in art, poetry and historical writing.
"""
    },

    "jasmine": {
        "meaning": "Love, beauty, spirituality and devotion.",
        "history": """
Jasmine appears in poetry and cultural traditions across South
Asia, Southeast Asia and the Middle East.
"""
    }
}

# -------------------------------
# FLOWER SEARCH
# -------------------------------

love_flowers = {
    "Rose": "Romantic love, passion and devotion.",
    "Forget-me-not": "Faithful love and lasting remembrance.",
    "Tulip": "Affection, love and renewal.",
    "Jasmine": "Love, beauty and poetic devotion.",
    "Violet": "Faithfulness and modest affection.",
    "Carnation": "Affection and admiration."
}

# -------------------------------
# OPENALEX SEARCH
# -------------------------------

def get_abstract(index):
    if not index:
        return None

    words = {}

    for word, positions in index.items():
        for position in positions:
            words[position] = word

    return " ".join(
        words[position] for position in sorted(words)
    )


@st.cache_data(ttl=1800)
def search_research(query, limit, year, open_access):

    filters = ["is_retracted:false"]

    if year:
        filters.append(f"from_publication_date:{year}-01-01")

    if open_access:
        filters.append("is_oa:true")

    params = {
        "search": query,
        "per-page": limit,
        "sort": "relevance_score:desc",
        "filter": ",".join(filters)
    }

    response = requests.get(
        API,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()["results"]


def display_results(results):

    st.subheader(f"Research discovered: {len(results)}")

    for i, paper in enumerate(results, 1):

        title = paper.get("title") or "Untitled"

        year = paper.get("publication_year", "Unknown")

        authorships = paper.get("authorships", [])

        authors = [
            a["author"]["display_name"]
            for a in authorships[:5]
            if a.get("author")
        ]

        abstract = get_abstract(
            paper.get("abstract_inverted_index")
        )

        location = paper.get("primary_location") or {}
        source = location.get("source") or {}
        journal = source.get("display_name", "Publication not listed")

        doi = paper.get("doi")

        open_access = (
            paper.get("open_access") or {}
        ).get("is_oa", False)

        with st.container(border=True):

            st.markdown(f"### {i}. {title}")

            st.caption(
                f"{', '.join(authors) or 'Authors unavailable'}"
                f" · {year} · {journal}"
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Citation count",
                paper.get("cited_by_count", 0)
            )

            col2.metric(
                "Open access",
                "Yes" if open_access else "Not indicated"
            )

            if abstract:

                with st.expander("Read original abstract"):
                    st.write(abstract)

                with st.expander("How to analyse this paper"):
                    st.markdown("""
                    When reading this paper, identify:

                    - **Research question:** What is being investigated?
                    - **Methodology:** How was the research conducted?
                    - **Evidence:** What data supports the argument?
                    - **Findings:** What did the researchers discover?
                    - **Limitations:** What does the study not establish?
                    """)

            else:
                st.info("No abstract is available in this database record.")

            if doi:
                st.markdown(f"[Open original publication]({doi})")

            st.markdown(
                f"[View OpenAlex record]({paper.get('id', '')})"
            )


# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("ALETHEIA")
st.sidebar.caption("Research collections")

category = st.sidebar.radio(
    "Choose a discipline",
    list(categories.keys())
)

st.sidebar.divider()

st.sidebar.markdown("""
**Research standards**

- Check original publications.
- Distinguish peer-reviewed work from other records.
- Examine methodology.
- Check publication dates.
- Never treat citation counts as proof of quality.
""")

# -------------------------------
# MAIN SEARCH
# -------------------------------

st.header(category)

if category == "Flowers & Symbolism":

    st.write(
        "Explore floriography, mythology, cultural meanings, "
        "literature and historical interpretations."
    )

    st.caption(
        "This collection focuses on cultural symbolism, not botany."
    )

    query = st.text_input(
        "What would you like to discover?",
        placeholder="Try poppy, flowers symbolising love..."
    )

    if query:

        normalized = query.lower().strip()

        if normalized in flowers:

            flower = flowers[normalized]

            st.subheader(normalized.title())

            st.markdown(
                f"**Symbolic associations:** {flower['meaning']}"
            )

            st.write(flower["history"])

            research_query = (
                f'"{normalized}" AND '
                '(symbolism OR mythology OR literature OR poetry OR culture)'
            )

        elif "love" in normalized:

            st.subheader("Flowers associated with love")

            for name, meaning in love_flowers.items():

                with st.container(border=True):
                    st.markdown(f"**{name}**")
                    st.write(meaning)

            research_query = (
                '"flower symbolism" AND '
                '(love OR affection OR devotion OR romance)'
            )

        else:

            research_query = (
                f'"{query}" AND '
                '(symbolism OR mythology OR literature OR culture)'
            )

        if st.button("Discover scholarly articles", type="primary"):

            try:

                with st.spinner("Searching scholarly literature..."):

                    results = search_research(
                        research_query,
                        20,
                        None,
                        False
                    )

                display_results(results)

            except requests.RequestException as error:
                st.error(f"Search error: {error}")

else:

    st.write(
        "Discover scholarly research, academic publications "
        "and university-level literature."
    )

    question = st.text_input(
        "Enter your research question",
        placeholder={
            "Economics": "How does inflation affect income inequality?",
            "International Relations": "How does soft power influence diplomacy?",
            "English Literature": "How is memory represented in modernist literature?"
        }[category]
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        number = st.selectbox(
            "Number of papers",
            [10, 15, 20, 30, 50],
            index=2
        )

    with col2:
        year = st.selectbox(
            "Publication period",
            ["Any year", "Since 2000", "Since 2015", "Since 2020"]
        )

    with col3:
        open_access = st.checkbox(
            "Open access only"
        )

    year_values = {
        "Any year": None,
        "Since 2000": 2000,
        "Since 2015": 2015,
        "Since 2020": 2020
    }

    if st.button(
        "Search academic literature",
        type="primary",
        disabled=not question.strip()
    ):

        search_query = (
            f"{categories[category]} {question}"
        )

        try:

            with st.spinner("Searching academic databases..."):

                results = search_research(
                    search_query,
                    number,
                    year_values[year],
                    open_access
                )

            display_results(results)

        except requests.RequestException as error:

            st.error(f"Unable to retrieve research: {error}")


st.divider()

st.caption(
    "Aletheia v0.1 | Research discovery powered by OpenAlex"
)
