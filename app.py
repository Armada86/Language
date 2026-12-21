import base64
import html

import streamlit as st

import db

st.set_page_config(page_title="Triolingo", page_icon="📚", layout="centered")

st.markdown("""
<style>
.block-container {max-width: 860px; padding-top: 2rem; padding-bottom: 6rem;}
.st-key-backbtn {position: fixed; bottom: 0; left: 0; z-index: 1000; width: auto;}
.st-key-backbtn button {height: 2.7rem; min-height: 0; padding: 0 1.2rem; border-radius: 0 .6rem 0 0; font-weight: 600;
  background: #111827; color: #fff; border: 0; box-shadow: none;}
.st-key-backbtn button:hover, .st-key-backbtn button:active {background: #374151; color: #fff;}
.st-key-backbtn button p {font-size: 1rem;}
.big {font-size: 3rem; line-height: 1;}
.muted {color: #6b7280; font-size: .9rem;}
.card {border: 1px solid rgba(128,128,128,.3); border-radius: .6rem; padding: .7rem .9rem; margin-bottom: .6rem;}
.card .head {display: flex; flex-wrap: wrap; align-items: baseline; gap: .3rem .8rem;}
.card .term {font-size: 1.2rem; font-weight: 600;}
.card .tr {font-size: 1.05rem; opacity: .85;}
.card .note {color: #6b7280; font-size: .85rem; margin-top: .3rem;}
[data-testid="stButtonGroup"] button {min-height: 3.2rem;}
[data-testid="stButtonGroup"] button p {font-size: 1.1rem; font-weight: 600;}
[class*="st-key-langcard"] [data-testid="stHorizontalBlock"] {flex-wrap: nowrap; gap: .75rem;}
[class*="st-key-langcard"] [data-testid="stColumn"] {min-width: 0;}
[class*="st-key-langcard"] [data-testid="stColumn"]:last-child,
[class*="st-key-langcard"] [data-testid="stColumn"]:last-child [data-testid="stElementContainer"] {display: flex; justify-content: flex-end; width: 100%;}
[class*="st-key-langcard"] button {width: 4.2rem; height: 4.2rem; padding: 0; border-radius: .9rem;}
[class*="st-key-langcard"] button p {font-size: 1.8rem;}
.lang-name {font-size: 1.6rem; font-weight: 700; line-height: 1.2;}
[class*="st-key-tile_"] button {aspect-ratio: 1 / 1; height: auto; padding: .4rem; border-radius: .9rem;
  display: flex; flex-direction: column; align-items: center; justify-content: center;}
[class*="st-key-tile_"] button > div, [class*="st-key-tile_"] button > div > span {display: block; width: 100%;}
[class*="st-key-tile_"] button div[data-testid="stMarkdownContainer"] {display: block; width: 100%;}
[class*="st-key-tile_"] button p {display: block; white-space: normal; margin: 0; line-height: 1.15; text-align: center; font-size: .75rem;
  overflow-wrap: anywhere; hyphens: auto;}
[class*="st-key-tile_"] button p:first-child {font-size: 2.2rem; margin-bottom: .3rem;}
[class*="st-key-tile_"] button p:nth-child(2) {font-size: .88rem;}
[class*="st-key-tile_"] button p:last-child {opacity: .65; margin-top: .25rem;}
div[data-testid="stHorizontalBlock"]:has([class*="st-key-tile_"]) {flex-wrap: nowrap; gap: .6rem;}
div[data-testid="stHorizontalBlock"]:has([class*="st-key-tile_"]) > div[data-testid="stColumn"] {min-width: 0;}
details.card > summary {cursor: pointer; list-style: none; position: relative; padding-right: 1.6rem;}
details.card > summary::-webkit-details-marker {display: none;}
details.card > summary::after {content: "▾"; position: absolute; right: 0; top: 50%; transform: translateY(-50%);
  font-size: 1.1rem; opacity: .6; transition: transform .15s;}
details.card[open] > summary::after {transform: translateY(-50%) rotate(180deg);}
[class*="st-key-langcard"] button, [class*="st-key-langcard"] button:hover, [class*="st-key-langcard"] button:focus,
[class*="st-key-langcard"] button:active {background: #16a34a !important; border-color: #16a34a !important; color: #fff !important;}
[class*="st-key-langcard"] button:hover {background: #15803d !important; border-color: #15803d !important;}
div.ptable-wrap {overflow-x: auto; margin-top: .5rem;}
table.ptable {border-collapse: collapse; width: 100%;}
table.ptable th {text-align: left; font-size: .6rem; text-transform: uppercase; letter-spacing: .03em; color: #6b7280;
  padding: .4rem .3rem; border-bottom: 2px solid rgba(128,128,128,.4);}
table.ptable td {padding: .55rem .3rem; border-bottom: 1px solid rgba(128,128,128,.25); font-weight: 600; font-size: .85rem;}
table.ptable td.who {font-weight: 400; color: #6b7280;}
table.ptable tbody tr:nth-child(even) {background: rgba(128,128,128,.06);}
details.card.rv > summary::after {content: "Reveal"; transform: translateY(-50%); right: 0; opacity: 1; font-size: .8rem; font-weight: 600;
  color: #16a34a; border: 1.5px solid #16a34a; border-radius: .5rem; padding: .25rem .6rem;}
details.card.rv[open] > summary::after {content: "Hide"; transform: translateY(-50%); color: #6b7280; border-color: rgba(128,128,128,.5);}
details.card.rv > summary {padding-right: 5.5rem;}
details.card .revealed {margin-top: .5rem; padding-top: .5rem; border-top: 1px dashed rgba(128,128,128,.4);}
.st-key-addword button, .st-key-addword button:hover, .st-key-addword button:focus {
  background: #16a34a !important; border-color: #16a34a !important; color: #fff !important; font-weight: 600;}
.page-title {font-size: 2.25rem; font-weight: 700; padding: .5rem 0 1rem; line-height: 1.2; margin: 0;}
@media (min-width: 640px) {
  [class*="st-key-tile_"] button p:first-child {font-size: 4rem; margin-bottom: .6rem;}
  [class*="st-key-tile_"] button p:nth-child(2) {font-size: 1.35rem;}
  [class*="st-key-tile_"] button p:last-child {font-size: 1rem; margin-top: .4rem;}
  [class*="st-key-tile_"] button p {line-height: 1.25;}
}
table.conj {border-collapse: collapse; margin-top: .6rem; width: 100%; max-width: 360px; font-size: .95rem;}
table.conj td {padding: .15rem .5rem; border-top: 1px solid rgba(128,128,128,.25);}
table.conj td:first-child {color: #6b7280; width: 38%;}
table.conj td:last-child {font-weight: 600;}
</style>
""", unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("lang_id", None)
ss.setdefault("cat_id", None)


def go(lang_id=None, cat_id=None):
    ss.lang_id, ss.cat_id = lang_id, cat_id


# Windows has no flag emoji (it shows "FR"), so known flags are drawn as small inline SVG images.
FLAG_SVG = {
    "fr": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 3 2'>"
          "<rect width='1' height='2' fill='#0055A4'/><rect x='1' width='1' height='2' fill='#fff'/>"
          "<rect x='2' width='1' height='2' fill='#EF4135'/></svg>",
}


def flag_html(code, emoji, height="1em"):
    svg = FLAG_SVG.get(code)
    if not svg:
        return emoji
    src = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
    return (f"<img src='{src}' alt='' style='height:{height};width:auto;border-radius:.2em;"
            f"vertical-align:-.12em;border:1px solid rgba(128,128,128,.35)'>")


def plural(n, word="word"):
    return f"{n} {word}{'' if n == 1 else 's'}"


PRONOUNS = ["je", "tu", "il", "elle", "nous", "vous", "ils/elles"]


def conjugation_rows(notes):
    """Parse 'Present: je suis · tu es · …' into [(pronoun, form)] in a fixed order."""
    if not notes.startswith("Present: "):
        return None
    parts = [p.strip() for p in notes[len("Present: "):].split(" · ")]
    if len(parts) != len(PRONOUNS):
        return None
    rows = []
    for pron, part in zip(PRONOUNS, parts):
        form = part[2:] if part.startswith("j'") else part[len(pron):].strip()
        rows.append((pron.capitalize() if pron != "ils/elles" else "Ils/Elles", form))
    return rows


def extras_html(notes):
    e = html.escape
    rows = conjugation_rows(notes)
    if rows:
        return "<table class='conj'>" + "".join(
            f"<tr><td>{e(p)}</td><td>{e(f)}</td></tr>" for p, f in rows) + "</table>"
    return f"<div class='note'>{e(notes)}</div>" if notes else ""


def card_html(term, translation, notes, hide=None):
    """hide: None shows both sides; 'tr' or 'term' hides that side behind a tap-to-reveal button."""
    e = html.escape
    term, translation = e(term), e(translation)
    if hide:
        shown, hidden = (term, translation) if hide == "tr" else (translation, term)
        return (f"<details class='card rv'><summary class='head'><span class='term'>{shown}</span></summary>"
                f"<div class='revealed'><span class='term'>{hidden}</span></div>{extras_html(notes)}</details>")
    head = f"<span class='term'>{term}</span><span class='tr'>{translation}</span>"
    if conjugation_rows(notes):
        return f"<details class='card'><summary class='head'>{head}</summary>{extras_html(notes)}</details>"
    return f"<div class='card'><div class='head'>{head}</div>{extras_html(notes)}</div>"


PRONOUN_EXTRAS = "on = we / one (subject) · y = there / to it · en = of it / some"


def pronoun_table_html(items, first_header="Person"):
    """Types as columns, persons/owners as rows. Each word's notes are '[TABLE:]Type=form|Type=form'."""
    parsed = [(w["term"], w["translation"],
               dict(p.split("=", 1) for p in w["notes"].removeprefix("TABLE:").split("|") if "=" in p))
              for w in items]
    if not parsed:
        return ""
    heads = list(parsed[0][2])
    e = html.escape
    out = f"<div class='ptable-wrap'><table class='ptable'><thead><tr><th>{e(first_header)}</th>"
    out += "".join(f"<th>{e(h)}</th>" for h in heads) + "</tr></thead><tbody>"
    for _term, english, forms in parsed:
        out += f"<tr><td class='who'>{e(english)}</td>" + "".join(
            f"<td>{e(forms.get(h, ''))}</td>" for h in heads) + "</tr>"
    return out + "</tbody></table></div>"


NOT_ADDABLE = {"pronouns", "possessive", "demonstratives"}  # shown as tables, not word lists
VERB_PRONOUNS = ["je", "tu", "il", "elle", "nous", "vous", "ils/elles"]


def present_tense_note(forms):
    """['mange', 'manges', …] -> 'Present: je mange · tu manges · …' (empty if nothing entered)."""
    if not any(f.strip() for f in forms):
        return ""
    parts = []
    for pron, form in zip(VERB_PRONOUNS, forms):
        form = form.strip()
        if pron == "je" and form[:1].lower() in "aeiouhéèêàâîôû":
            parts.append(f"j'{form}")
        else:
            parts.append(f"{pron} {form}")
    return "Present: " + " · ".join(parts)


@st.dialog("Add a word")
def add_word_dialog(lang, tree):
    ss.setdefault("nw", 0)
    n = ss.nw
    addable = [(c, g) for g in tree for c in g["categories"] if c["slug"] not in NOT_ADDABLE]
    label = {c["id"]: f"{g['name']} › {c['name']}" for c, g in addable}
    by_id = {c["id"]: c for c, _ in addable}

    done = ss.get("added")
    if done:
        st.success(f"✅ Word added: **{done['term']}** — {done['translation']}  \n{done['where']}")
        if st.button("↩ Undo", key="undo_add"):
            db.delete_word(done["id"])
            ss.added = None
            st.rerun(scope="fragment")

    word = st.text_input(lang["name"], key=f"nw_term_{n}")
    translation = st.text_input("Translation", key=f"nw_tr_{n}")
    cat_id = st.selectbox("Category", list(label), format_func=label.get, index=None,
                          placeholder="Choose a category", key=f"nw_cat_{n}")
    notes, forms = "", []
    if cat_id and by_id[cat_id]["slug"] == "verbs":
        st.caption("Present tense (optional)")
        for i, pron in enumerate(VERB_PRONOUNS):
            forms.append(st.text_input(pron.capitalize(), key=f"nw_f{i}_{n}"))
        notes = present_tense_note(forms)
    elif cat_id:
        notes = st.text_input("Notes (optional)", key=f"nw_notes_{n}").strip()

    if st.button("Add", type="primary", key="do_add", use_container_width=True):
        if not word.strip() or not translation.strip() or not cat_id:
            st.warning("Fill in the word, its translation and the category.")
            return
        cat = by_id[cat_id]
        if cat["slug"] == "verbs" and any(forms) and not all(f.strip() for f in forms):
            st.warning("Fill in all seven present-tense forms, or leave them all empty.")
            return
        if db.word_exists(cat_id, word):
            st.warning(f"“{word.strip()}” is already in {cat['name']}.")
            return
        new_id = db.add_word(cat_id, word, translation, notes)
        ss.added = {"id": new_id, "term": word.strip(), "translation": translation.strip(),
                    "where": f"{cat['icon']} {label[cat_id]}"}
        ss.nw += 1
        st.rerun(scope="fragment")


# ---- connection check ------------------------------------------------------
try:
    db.engine()
except Exception as e:  # noqa: BLE001
    st.title("📚 Triolingo")
    st.error("Can't reach the database.")
    st.markdown("Set `DATABASE_URL` (your Neon connection string) in Streamlit **Secrets** "
                "— see `.streamlit/secrets.toml.example`.")
    st.caption(f"{type(e).__name__}: {e}")
    st.stop()

langs = {l["id"]: l for l in db.languages()}

# ---- dashboard: language selection ----------------------------------------
if ss.lang_id not in langs:
    go()
    st.title("📚 Triolingo")
    st.caption("Pick a language to start revising.")
    for l in langs.values():
        with st.container(border=True, key=f"langcard{l['id']}"):
            c_flag, c_name, c_btn = st.columns([1, 3, 1.3], vertical_alignment="center")
            c_flag.markdown(f"<div class='big'>{flag_html(l['code'], l['flag'], '3rem')}</div>",
                            unsafe_allow_html=True)
            c_name.markdown(f"<div class='lang-name'>{l['native_name'] or l['name']}</div>"
                            f"<div class='muted'>{plural(l['word_count'])}</div>",
                            unsafe_allow_html=True)
            c_btn.button("➜", key=f"lang{l['id']}", on_click=go, args=(l["id"],),
                         help=f"Open {l['name']}", type="primary")
    st.stop()

lang = langs[ss.lang_id]
tree = db.language_tree(lang["id"])
cats = {c["id"]: (g, c) for g in tree for c in g["categories"]}

# ---- language page: groups and categories ---------------------------------
if ss.cat_id not in cats:
    ss.cat_id = None
    st.button("← All languages", key="backbtn", on_click=go)
    st.markdown(f"<h1 class='page-title'>{flag_html(lang['code'], lang['flag'])} {html.escape(lang['name'])}</h1>",
                unsafe_allow_html=True)
    if st.button("➕ Add word", key="addword", use_container_width=True):
        ss.added = None
        add_word_dialog(lang, tree)
    for g in tree:
        st.subheader(f"{g['icon']} {g['name']}")
        cs = g["categories"]
        for row in range(0, len(cs), 3):
            cols = st.columns(3)
            for col, c in zip(cols, cs[row:row + 3]):
                n = c["word_count"]
                col.button(f"{c['icon']}\n\n**{c['name']}**\n\n{plural(n)}",
                           key=f"tile_{c['id']}", on_click=go, args=(lang["id"], c["id"]),
                           use_container_width=True)
    st.stop()

# ---- category page: revision ------------------------------------------------
g, cat = cats[ss.cat_id]
st.button(f"← {lang['name']}", key="backbtn", on_click=go, args=(lang["id"],))
st.title(f"{cat['icon']} {cat['name']}")
st.caption(f"{flag_html(lang['code'], lang['flag'], '0.9em')} {lang['name']} · {g['name']}",
           unsafe_allow_html=True)

items = db.sort_words(cat["slug"], db.words(cat["id"]))

if cat["slug"] == "pronouns":
    st.markdown(pronoun_table_html(items), unsafe_allow_html=True)
    st.caption(PRONOUN_EXTRAS)
    st.stop()

is_poss = cat["slug"] == "possessive"
if is_poss:
    table_items = [w for w in items if w["notes"].startswith("TABLE:")]
    items = [w for w in items if not w["notes"].startswith("TABLE:")]
    st.subheader("Possessive adjectives")
    st.caption("Come before a noun: mon livre (my book)")

LANG_ONLY, TR_ONLY = lang["name"], "Translation"
mode = st.segmented_control("Show", ["Both", LANG_ONLY, TR_ONLY], default="Both",
                            key="show_mode", width="stretch") or "Both"

if not items:
    st.info("No words here yet. They will appear once imported — or add one below.")
else:
    st.markdown(f"<div class='muted'>{plural(len(items))}</div>", unsafe_allow_html=True)
    hide = {LANG_ONLY: "tr", TR_ONLY: "term"}.get(mode)
    # Keyed by mode so switching modes starts with every card closed again.
    with st.container(key=f"cards_{cat['id']}_{mode}"):
        for w in items:
            st.markdown(card_html(w["term"], w["translation"], w["notes"], hide), unsafe_allow_html=True)

if is_poss:
    st.subheader("Possessive pronouns")
    st.caption("Replace the noun: ce livre est le mien (this book is mine)")
    st.markdown(pronoun_table_html(table_items, "Owner"), unsafe_allow_html=True)

with st.expander("➕ Add a word"):
    with st.form(f"add{cat['id']}", clear_on_submit=True):
        t = st.text_input(lang["name"])
        r = st.text_input("Translation")
        n = st.text_input("Notes (optional)")
        if st.form_submit_button("Add") and t.strip() and r.strip():
            db.add_word(cat["id"], t, r, n)
            st.rerun()
