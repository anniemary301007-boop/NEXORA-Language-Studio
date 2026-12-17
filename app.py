
import streamlit as st
import argostranslate.translate as translate
import argostranslate.package as package
import html
from datetime import datetime


# ==========================================
# LANGUAGE MODEL INSTALLATION
# ==========================================

@st.cache_resource
def install_language_models():

    package.update_package_index()
    available_packages = package.get_available_packages()

    required_pairs = [
        ("en", "hi"),
        ("en", "fr")
    ]

    for from_code, to_code in required_pairs:

        installed_languages = translate.get_installed_languages()

        from_lang = next(
            (lang for lang in installed_languages
             if lang.code == from_code),
            None
        )

        to_lang = next(
            (lang for lang in installed_languages
             if lang.code == to_code),
            None
        )

        if from_lang is not None and to_lang is not None:

            existing_translation = from_lang.get_translation(to_lang)

            if existing_translation is not None:
                continue

        matching_packages = [
            p for p in available_packages
            if p.from_code == from_code
            and p.to_code == to_code
        ]

        if not matching_packages:
            raise Exception(
                f"Language model not found: {from_code} to {to_code}"
            )

        download_path = matching_packages[0].download()

        package.install_from_path(download_path)

    # Verify installed models

    installed_languages = translate.get_installed_languages()

    for from_code, to_code in required_pairs:

        from_lang = next(
            (lang for lang in installed_languages
             if lang.code == from_code),
            None
        )

        to_lang = next(
            (lang for lang in installed_languages
             if lang.code == to_code),
            None
        )

        if from_lang is None or to_lang is None:
            raise Exception(
                f"Language installation incomplete: {from_code} to {to_code}"
            )

        if from_lang.get_translation(to_lang) is None:
            raise Exception(
                f"Translation model unavailable: {from_code} to {to_code}"
            )

    return True


def get_translation_model(from_code, to_code):

    installed_languages = translate.get_installed_languages()

    from_lang = next(
        (lang for lang in installed_languages
         if lang.code == from_code),
        None
    )

    to_lang = next(
        (lang for lang in installed_languages
         if lang.code == to_code),
        None
    )

    if from_lang is None:
        raise Exception(
            f"Source language {from_code} is not installed."
        )

    if to_lang is None:
        raise Exception(
            f"Target language {to_code} is not installed."
        )

    translation = from_lang.get_translation(to_lang)

    if translation is None:
        raise Exception(
            f"No translation model available for {from_code} to {to_code}."
        )

    return translation


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NEXORA | Premium Language Studio",
    page_icon="🌍",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "source": "English",
    "target": "Hindi",
    "input_text": "",
    "translation_result": "",
    "history": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# LANGUAGE CONFIGURATION
# ==========================================

languages = {
    "English": "en",
    "Hindi": "hi",
    "French": "fr"
}

supported_pairs = [
    ("English", "Hindi"),
    ("English", "French")
]


# ==========================================
# HTML RENDER FUNCTION
# ==========================================

def show_html(content):
    st.html(content)


# ==========================================
# CUSTOM CSS
# ==========================================

show_html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --gold: #D8B45D;
    --gold-light: #F0D58E;
    --gold-dark: #9E7937;
    --cream: #F6EBD5;
    --muted: #B9AD96;
    --bg: #101010;
}

.stApp {
    background:
        radial-gradient(
            circle at 50% 0%,
            rgba(216,180,93,0.10),
            transparent 40%
        ),
        #101010;

    color: var(--cream);
    font-family: 'DM Sans', sans-serif;
}

#MainMenu,
footer,
header {
    visibility: hidden;
}

.block-container {
    max-width: 1200px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* ==========================================
   NAVBAR
========================================== */

.nexora-navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 15px 0 22px;
    border-bottom: 1px solid rgba(216,180,93,0.2);
    margin-bottom: 35px;
}

.nexora-brand {
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    font-weight: 700;
    letter-spacing: 3px;
    color: var(--gold-light);
}

.nexora-subtitle {
    font-size: 9px;
    letter-spacing: 3px;
    color: #A99A7E;
    margin-top: 3px;
}

.nexora-nav-tag {
    border: 1px solid rgba(216,180,93,0.35);
    border-radius: 30px;
    padding: 9px 15px;
    color: var(--gold);
    font-size: 10px;
    letter-spacing: 2px;
}

/* ==========================================
   HERO SECTION
========================================== */

.hero-label {
    color: var(--gold);
    font-size: 11px;
    letter-spacing: 4px;
    font-weight: 700;
    margin-bottom: 14px;
}

.hero-title {
    color: var(--cream);
    font-family: 'Playfair Display', serif;
    font-size: clamp(35px, 5vw, 55px);
    line-height: 1.18;
    font-weight: 600;
}

.hero-title span {
    color: var(--gold-light);
    text-shadow: 0 0 20px rgba(216,180,93,0.25);
}

.hero-description {
    color: var(--muted);
    font-size: 14px;
    line-height: 1.9;
    margin-top: 16px;
    max-width: 470px;
}

.hero-note {
    display: inline-block;
    margin-top: 22px;
    padding: 10px 16px;
    border: 1px solid rgba(216,180,93,0.3);
    border-radius: 30px;
    color: var(--gold-light);
    background: rgba(216,180,93,0.07);
    font-size: 10px;
    letter-spacing: 2px;
}

/* ==========================================
   3D GLOBE
========================================== */

.globe-area {
    width: 340px;
    height: 310px;
    max-width: 100%;
    position: relative;
    margin: 0 auto;
    display: flex;
    justify-content: center;
    align-items: center;
    perspective: 900px;
}

.globe {
    position: relative;
    width: 150px;
    height: 150px;
    border-radius: 50%;
    z-index: 3;
    overflow: hidden;

    background:
        radial-gradient(
            circle at 28% 24%,
            #FFF0C3 0%,
            #D8B45D 12%,
            #967038 35%,
            #44351E 65%,
            #14120E 100%
        );

    box-shadow:
        inset -22px -15px 30px rgba(0,0,0,0.85),
        inset 9px 8px 20px rgba(255,238,190,0.35),
        0 0 25px rgba(216,180,93,0.35),
        0 0 70px rgba(216,180,93,0.15);

    animation: globeFloat 5s ease-in-out infinite;
}

.globe::before {
    content: "";
    position: absolute;
    inset: -5px;
    border-radius: 50%;

    background:
        repeating-linear-gradient(
            90deg,
            transparent 0px,
            transparent 23px,
            rgba(255,235,180,0.28) 24px,
            transparent 25px
        );

    animation: globeSpin 18s linear infinite;
}

.globe::after {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 50%;

    background:
        repeating-linear-gradient(
            0deg,
            transparent 0px,
            transparent 32px,
            rgba(255,235,180,0.18) 33px,
            transparent 34px
        );

    box-shadow:
        inset -25px -10px 35px rgba(0,0,0,0.75);
}

/* ORBIT RINGS */

.orbit-one,
.orbit-two {
    position: absolute;
    top: 50%;
    left: 50%;
    border-radius: 50%;
    pointer-events: none;
    transform-origin: center;
}

.orbit-one {
    width: 290px;
    height: 115px;
    border: 1.5px solid rgba(240,213,142,0.9);
    box-shadow: 0 0 12px rgba(216,180,93,0.25);
    z-index: 4;
    animation: orbitOne 9s linear infinite;
}

.orbit-two {
    width: 310px;
    height: 130px;
    border: 1px solid rgba(216,180,93,0.45);
    z-index: 1;
    animation: orbitTwo 13s linear infinite;
}

.orbit-dot {
    position: absolute;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #FFE8A8;

    box-shadow:
        0 0 9px #F0D58E,
        0 0 18px rgba(240,213,142,0.8);

    top: 50%;
    right: -4px;
    transform: translateY(-50%);
}

.orbit-two .orbit-dot {
    right: auto;
    left: -4px;
}

@keyframes orbitOne {
    from {
        transform: translate(-50%, -50%) rotate(-28deg);
    }
    to {
        transform: translate(-50%, -50%) rotate(332deg);
    }
}

@keyframes orbitTwo {
    from {
        transform: translate(-50%, -50%) rotate(28deg);
    }
    to {
        transform: translate(-50%, -50%) rotate(-332deg);
    }
}

@keyframes globeSpin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

@keyframes globeFloat {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-8px); }
}

.globe-caption {
    position: absolute;
    bottom: 0;
    width: 100%;
    text-align: center;
    color: var(--muted);
    font-size: 9px;
    letter-spacing: 4px;
}

/* ==========================================
   SECTION HEADINGS
========================================== */

.section-label {
    color: var(--gold);
    font-size: 10px;
    letter-spacing: 3px;
    font-weight: 700;
}

.section-title {
    color: var(--cream);
    font-family: 'Playfair Display', serif;
    font-size: 30px;
    margin-top: 8px;
}

.section-description {
    color: var(--muted);
    font-size: 12px;
    margin-top: 7px;
    margin-bottom: 20px;
}

/* ==========================================
   INPUTS
========================================== */

.stTextArea textarea {
    background: #191919 !important;
    color: #F6EBD5 !important;
    border: 1px solid rgba(216,180,93,0.3) !important;
    border-radius: 12px !important;
    font-family: 'DM Sans', sans-serif !important;
}

.stTextArea textarea:focus {
    border-color: #D8B45D !important;
    box-shadow: 0 0 0 1px rgba(216,180,93,0.2) !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background: #191919 !important;
    color: #F6EBD5 !important;
    border-color: rgba(216,180,93,0.3) !important;
    border-radius: 10px !important;
}

.stSelectbox label,
.stTextArea label {
    color: #D8C9AA !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

/* ==========================================
   PREMIUM BUTTONS
========================================== */

.stButton button,
.stDownloadButton button {
    background: linear-gradient(
        135deg,
        #F0D58E,
        #D8B45D,
        #9E7937
    ) !important;

    color: #17130B !important;
    border: 1px solid rgba(255,230,170,0.4) !important;
    border-radius: 10px !important;
    font-weight: 800 !important;
    min-height: 43px;

    box-shadow:
        0 5px 10px rgba(0,0,0,0.35),
        0 8px 20px rgba(216,180,93,0.12),
        inset 0 1px 2px rgba(255,255,255,0.35);

    transition: all 0.3s ease;
}

.stButton button:hover,
.stDownloadButton button:hover {
    transform: translateY(-3px);

    box-shadow:
        0 10px 22px rgba(0,0,0,0.45),
        0 0 20px rgba(216,180,93,0.25),
        inset 0 1px 2px rgba(255,255,255,0.4);
}

/* ==========================================
   PREMIUM 3D CARDS
========================================== */

.feature-card,
.result-card,
.history-card {
    position: relative;
    overflow: hidden;
    border-radius: 16px;

    background:
        linear-gradient(
            145deg,
            #29251b 0%,
            #1d1b17 45%,
            #141414 100%
        );

    border: 1px solid rgba(216,180,93,0.28);

    box-shadow:
        0 5px 10px rgba(0,0,0,0.35),
        0 12px 25px rgba(0,0,0,0.35),
        inset 0 1px 1px rgba(255,235,180,0.10),
        inset 0 -2px 5px rgba(0,0,0,0.4);

    transform: perspective(1000px) translateY(0) rotateX(0deg);

    transition:
        transform 0.4s ease,
        box-shadow 0.4s ease,
        border-color 0.4s ease;
}

/* FEATURE CARDS */

.feature-card {
    min-height: 165px;
    padding: 25px 22px;
    transform-style: preserve-3d;
}

.feature-card:hover,
.result-card:hover,
.history-card:hover {
    transform:
        perspective(1000px)
        translateY(-8px)
        rotateX(2deg);

    border-color: rgba(240,213,142,0.75);

    box-shadow:
        0 18px 35px rgba(0,0,0,0.55),
        0 0 22px rgba(216,180,93,0.13),
        inset 0 1px 2px rgba(255,235,180,0.18);
}

/* GOLD REFLECTION */

.feature-card::before,
.result-card::before,
.history-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: -120%;
    width: 70%;
    height: 100%;

    background: linear-gradient(
        110deg,
        transparent,
        rgba(255,230,170,0.08),
        transparent
    );

    transform: skewX(-20deg);
    transition: left 0.7s ease;
    pointer-events: none;
}

.feature-card:hover::before,
.result-card:hover::before,
.history-card:hover::before {
    left: 150%;
}

/* FEATURE ICON */

.feature-icon {
    font-size: 28px;
    margin-bottom: 15px;
    display: inline-block;

    filter: drop-shadow(
        0 5px 5px rgba(216,180,93,0.25)
    );

    transition: transform 0.35s ease;
}

.feature-card:hover .feature-icon {
    transform: translateY(-4px) scale(1.12);
}

.feature-title {
    color: var(--cream);
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 9px;
}

.feature-description {
    color: var(--muted);
    font-size: 11px;
    line-height: 1.8;
}

/* RESULT CARD */

.result-card {
    padding: 25px;
    margin-top: 18px;

    background:
        linear-gradient(
            145deg,
            #332b1c,
            #1c1a16,
            #141414
        );
}

.result-label {
    color: var(--gold);
    font-size: 10px;
    letter-spacing: 3px;
    margin-bottom: 12px;
    font-weight: 700;
}

.result-text {
    color: var(--cream);
    font-family: 'Playfair Display', serif;
    font-size: 22px;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

/* HISTORY CARD */

.history-card {
    padding: 19px;
    margin: 14px 0;
}

.history-meta {
    color: var(--gold);
    font-size: 10px;
    letter-spacing: 1px;
    margin-bottom: 9px;
}

.history-text {
    color: #E9DDC6;
    font-size: 13px;
    line-height: 1.7;
    overflow-wrap: anywhere;
}

/* ==========================================
   DIVIDER
========================================== */

.gold-divider {
    height: 1px;
    background: linear-gradient(
        90deg,
        transparent,
        rgba(216,180,93,0.5),
        transparent
    );
    margin: 38px 0;
}

/* ==========================================
   FOOTER
========================================== */

.nexora-footer {
    border-top: 1px solid rgba(216,180,93,0.2);
    margin-top: 55px;
    padding: 28px 0 10px;
    text-align: center;
}

.footer-brand {
    color: var(--gold);
    font-family: 'Playfair Display', serif;
    font-size: 25px;
    letter-spacing: 3px;
    font-weight: 700;
}

.footer-sub {
    color: var(--muted);
    font-size: 9px;
    letter-spacing: 3px;
    margin-top: 5px;
}

.footer-powered {
    color: #9B907C;
    font-size: 11px;
    margin-top: 14px;
}

.footer-tagline {
    color: #D8C9AA;
    font-size: 12px;
    margin-top: 10px;
}

.footer-copy {
    color: #777064;
    font-size: 10px;
    margin-top: 17px;
}

/* ACCESSIBILITY */

@media (prefers-reduced-motion: reduce) {
    .feature-card,
    .result-card,
    .history-card,
    .feature-icon,
    .globe,
    .orbit-one,
    .orbit-two {
        animation: none !important;
        transition: none !important;
    }
}

</style>
""")


# ==========================================
# NAVBAR
# ==========================================

show_html("""
<div class="nexora-navbar">
    <div>
        <div class="nexora-brand">✦ NEXORA</div>
        <div class="nexora-subtitle">
            PREMIUM LANGUAGE STUDIO
        </div>
    </div>

    <div class="nexora-nav-tag">
        ✧ LANGUAGE WITHOUT LIMITS
    </div>
</div>
""")


# ==========================================
# HERO SECTION
# ==========================================

left, right = st.columns([1.15, 1])

with left:
    show_html("""
    <div style="padding-top:35px;">

        <div class="hero-label">
            YOUR TRANSLATION SPACE
        </div>

        <div class="hero-title">
            Translate with<br>
            <span>NEXORA.</span>
        </div>

        <div class="hero-description">
            Choose your languages and let your words travel.
            Discover a simple way to connect across languages
            with the power of offline translation.
        </div>

        <div class="hero-note">
            ✦ SIMPLE · SMART · OFFLINE
        </div>

    </div>
    """)

with right:
    show_html("""
    <div class="globe-area">

        <div class="orbit-two">
            <div class="orbit-dot"></div>
        </div>

        <div class="orbit-one">
            <div class="orbit-dot"></div>
        </div>

        <div class="globe"></div>

        <div class="globe-caption">
            CONNECTING THE WORLD
        </div>

    </div>
    """)


show_html('<div class="gold-divider"></div>')


# ==========================================
# TRANSLATION HEADING
# ==========================================

show_html("""
<div class="section-label">
    YOUR TRANSLATION SPACE
</div>

<div class="section-title">
    Translate with NEXORA
</div>

<div class="section-description">
    Choose your languages and let your words travel.
</div>
""")


# ==========================================
# LANGUAGE SELECTORS
# ==========================================

def swap_languages():
    old_source = st.session_state.source
    old_target = st.session_state.target

    st.session_state.source = old_target
    st.session_state.target = old_source


source_col, swap_col, target_col = st.columns([5, 1, 5])

with source_col:
    st.selectbox(
        "SOURCE LANGUAGE",
        list(languages.keys()),
        key="source"
    )

with swap_col:
    show_html("<div style='height:27px'></div>")

    st.button(
        "⇄",
        use_container_width=True,
        on_click=swap_languages
    )

with target_col:
    st.selectbox(
        "TARGET LANGUAGE",
        list(languages.keys()),
        key="target"
    )


# ==========================================
# TEXT INPUT
# ==========================================

user_text = st.text_area(
    "ENTER YOUR TEXT",
    key="input_text",
    height=170,
    placeholder="Type or paste your text here..."
)

show_html(f"""
<div style="
    text-align:right;
    color:#A99A7E;
    font-size:11px;
    margin-top:-8px;
    margin-bottom:15px;
">
    Characters: {len(user_text)}
</div>
""")


# ==========================================
# CLEAR FUNCTION
# ==========================================

def clear_text():
    st.session_state.input_text = ""
    st.session_state.translation_result = ""


# ==========================================
# ACTION BUTTONS
# ==========================================

translate_col, clear_col = st.columns([3, 1])

with translate_col:
    translate_clicked = st.button(
        "✦  TRANSLATE NOW",
        use_container_width=True
    )

with clear_col:
    st.button(
        "CLEAR",
        use_container_width=True,
        on_click=clear_text
    )


# ==========================================
# TRANSLATION LOGIC
# ==========================================

if translate_clicked:

    source = st.session_state.source
    target = st.session_state.target
    text_to_translate = st.session_state.input_text.strip()

    if not text_to_translate:

        st.warning(
            "Please enter some text before translating."
        )

    elif source == target:

        st.warning(
            "Please choose two different languages."
        )

    elif (source, target) not in supported_pairs:

        st.error(
            f"{source} to {target} translation is not installed yet. "
            "Currently, English to Hindi and English to French are supported."
        )

    else:

        try:

            with st.spinner("Preparing translation engine..."):

                install_language_models()

                translation = get_translation_model(
                    languages[source],
                    languages[target]
                )

            with st.spinner("Translating your text..."):

                translated_text = translation.translate(
                    text_to_translate
                )

            st.session_state.translation_result = translated_text

            st.session_state.history.insert(
                0,
                {
                    "source": source,
                    "target": target,
                    "original": text_to_translate,
                    "translated": translated_text,
                    "time": datetime.now().strftime(
                        "%d %b %Y, %I:%M %p"
                    )
                }
            )

            st.success(
                "Translation completed successfully!"
            )

        except Exception as error:

            st.session_state.translation_result = ""

            st.error(
                f"Translation Error: {error}"
            )


# ==========================================
# RESULT SECTION
# ==========================================

if st.session_state.translation_result:

    safe_result = html.escape(
        st.session_state.translation_result
    )

    show_html(f"""
    <div class="result-card">

        <div class="result-label">
            ✦ TRANSLATION RESULT
        </div>

        <div class="result-text">
            {safe_result}
        </div>

    </div>
    """)

    st.download_button(
        "⬇ DOWNLOAD TRANSLATION",
        data=st.session_state.translation_result,
        file_name="nexora_translation.txt",
        mime="text/plain",
        use_container_width=True
    )


# ==========================================
# FEATURES SECTION
# ==========================================

show_html('<div class="gold-divider"></div>')

show_html("""
<div class="section-label">
    WHY NEXORA
</div>

<div class="section-title">
    Designed for Simplicity
</div>

<div class="section-description">
    A focused translation experience built around simplicity.
</div>
""")

feature1, feature2, feature3 = st.columns(3)

with feature1:
    show_html("""
    <div class="feature-card">

        <div class="feature-icon">🌍</div>

        <div class="feature-title">
            Global Connection
        </div>

        <div class="feature-description">
            Make communication easier across languages.
        </div>

    </div>
    """)

with feature2:
    show_html("""
    <div class="feature-card">

        <div class="feature-icon">⚡</div>

        <div class="feature-title">
            Fast Translation
        </div>

        <div class="feature-description">
            Translate your text using locally installed models.
        </div>

    </div>
    """)

with feature3:
    show_html("""
    <div class="feature-card">

        <div class="feature-icon">🔒</div>

        <div class="feature-title">
            Offline Support
        </div>

        <div class="feature-description">
            Use supported language pairs without an online API.
        </div>

    </div>
    """)


# ==========================================
# HISTORY SECTION
# ==========================================

show_html('<div class="gold-divider"></div>')

show_html("""
<div class="section-label">
    YOUR ACTIVITY
</div>

<div class="section-title">
    Translation History
</div>

<div class="section-description">
    Review your recent translations in this session.
</div>
""")


if st.session_state.history:

    search_text = st.text_input(
        "SEARCH HISTORY",
        placeholder="Search your translations..."
    )

    filtered_history = []

    for original_index, item in enumerate(
        st.session_state.history
    ):

        content = (
            item["original"] + " " + item["translated"]
        ).lower()

        if search_text.lower() in content:
            filtered_history.append(
                (original_index, item)
            )

    if st.button("CLEAR ALL HISTORY"):
        st.session_state.history = []
        st.rerun()

    if filtered_history:

        for original_index, item in filtered_history:

            safe_original = html.escape(item["original"])
            safe_translated = html.escape(item["translated"])
            safe_time = html.escape(item["time"])

            show_html(f"""
            <div class="history-card">

                <div class="history-meta">
                    {item["source"].upper()}
                    &nbsp; → &nbsp;
                    {item["target"].upper()}
                    &nbsp; | &nbsp;
                    {safe_time}
                </div>

                <div class="history-text">
                    <b>Original:</b> {safe_original}
                </div>

                <div class="history-text" style="margin-top:7px;">
                    <b>Translation:</b> {safe_translated}
                </div>

            </div>
            """)

            if st.button(
                "DELETE THIS ENTRY",
                key=f"delete_history_{original_index}"
            ):
                st.session_state.history.pop(original_index)
                st.rerun()

    else:
        st.info("No matching translations found.")

else:
    show_html("""
    <div class="feature-card" style="text-align:center;">

        <div class="feature-icon">✧</div>

        <div class="feature-title">
            Your translation history will appear here.
        </div>

        <div class="feature-description">
            Start translating to build your recent activity.
        </div>

    </div>
    """)


# ==========================================
# FOOTER
# ==========================================

show_html("""
<div class="nexora-footer">

    <div class="footer-brand">
        ✦ NEXORA
    </div>

    <div class="footer-sub">
        PREMIUM LANGUAGE STUDIO
    </div>

    <div class="footer-powered">
        Powered by Argos Translate | Built with Python & Streamlit
    </div>

    <div class="footer-tagline">
        Connecting the world, one word at a time. 🌍
    </div>

    <div class="footer-copy">
        © 2026 NEXORA. All rights reserved.
    </div>

</div>
""")
