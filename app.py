import html
import random

import streamlit as st

import db

st.set_page_config(page_title="Word Repository", page_icon="📚", layout="centered")

st.markdown("""
<style>
.block-container {max-width: 860px; padding-top: 2rem;}
.big {font-size: 3rem; line-height: 1;}
.muted {color: #6b7280; font-size: .9rem;}
.card {border: 1px solid rgba(128,128,128,.3); border-radius: .6rem; padding: .7rem .9rem; margin-bottom: .6rem;}
.card .head {display: flex; flex-wrap: wrap; align-items: baseline; gap: .3rem .8rem;}
.card .term {font-size: 1.2rem; font-weight: 600;}
.card .tr {font-size: 1.05rem; opacity: .85;}
.card .note {color: #6b7280; font-size: .85rem; margin-top: .3rem;}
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


def card_html(term, translation, notes):
    e = html.escape
    out = f"<div class='card'><div class='head'><span class='term'>{term}</span>" \
          f"<span class='tr'>{translation}</span></div>"
    rows = conjugation_rows(notes)
    if rows:
        out += "<table class='conj'>" + "".join(
            f"<tr><td>{e(p)}</td><td>{e(f)}</td></tr>" for p, f in rows) + "</table>"
    elif notes:
        out += f"<div class='note'>{e(notes)}</div>"
    return out + "</div>"


# ---- connection check ------------------------------------------------------
try:
    db.engine()
except Exception as e:  # noqa: BLE001
    st.title("📚 Word Repository")
    st.error("Can't reach the database.")
    st.markdown("Set `DATABASE_URL` (your Neon connection string) in Streamlit **Secrets** "
                "— see `.streamlit/secrets.toml.example`.")
    st.caption(f"{type(e).__name__}: {e}")
    st.stop()

langs = {l["id"]: l for l in db.languages()}

# ---- dashboard: language selection ----------------------------------------
if ss.lang_id not in langs:
    go()
    st.title("📚 Word Repository")
    st.caption("Pick a language to start revising.")
    cols = st.columns(3)
    for i, l in enumerate(langs.values()):
        with cols[i % 3].container(border=True):
            st.markdown(f"<div class='big'>{l['flag']}</div>", unsafe_allow_html=True)
            st.subheader(l["name"])
            st.markdown(f"<div class='muted'>{plural(l['word_count'])}</div>", unsafe_allow_html=True)
            st.button("Open", key=f"lang{l['id']}", on_click=go, args=(l["id"],),
                      use_container_width=True)
    st.stop()

lang = langs[ss.lang_id]
tree = db.language_tree(lang["id"])
cats = {c["id"]: (g, c) for g in tree for c in g["categories"]}

# ---- language page: groups and categories ---------------------------------
if ss.cat_id not in cats:
    ss.cat_id = None
    st.button("← All languages", on_click=go)
    st.title(f"{lang['flag']} {lang['name']}")
    for g in tree:
        st.subheader(f"{g['icon']} {g['name']}")
        cs = g["categories"]
        cols = st.columns(3)
        for i, c in enumerate(cs):
            with cols[i % 3].container(border=True):
                st.markdown(f"**{c['icon']} {c['name']}**")
                st.markdown(f"<div class='muted'>{plural(c['word_count'])}</div>",
                            unsafe_allow_html=True)
                st.button("Revise", key=f"cat{c['id']}", on_click=go,
                          args=(lang["id"], c["id"]), use_container_width=True)
    st.stop()

# ---- category page: revision ------------------------------------------------
g, cat = cats[ss.cat_id]
st.button(f"← {lang['name']}", on_click=go, args=(lang["id"],))
st.title(f"{cat['icon']} {cat['name']}")
st.caption(f"{lang['flag']} {lang['name']} · {g['name']}")

items = db.words(cat["id"])

c1, c2, c3 = st.columns(3)
mode = c1.radio("Show", ["Both", f"{lang['name']} only", "Translation only"], horizontal=False)
shuffle = c2.toggle("Shuffle", key=f"shuf{cat['id']}")
reveal = c3.toggle("Reveal hidden side", key=f"rev{cat['id']}")
edit = st.toggle("Edit mode (show delete buttons)", key=f"edit{cat['id']}")

if shuffle:
    seed = ss.setdefault(f"seed{cat['id']}", random.random())
    items = random.Random(seed).sample(items, len(items))
    st.button("🔀 Reshuffle", on_click=lambda: ss.update({f"seed{cat['id']}": random.random()}))

if not items:
    st.info("No words here yet. They will appear once imported — or add one below.")
else:
    st.markdown(f"<div class='muted'>{plural(len(items))}</div>", unsafe_allow_html=True)
    for w in items:
        show_term = mode != "Translation only" or reveal
        show_tr = mode != f"{lang['name']} only" or reveal
        st.markdown(card_html(html.escape(w["term"]) if show_term else "•••",
                              html.escape(w["translation"]) if show_tr else "•••",
                              w["notes"] if (show_term and show_tr) or reveal else ""),
                    unsafe_allow_html=True)
        if edit:
            st.button(f"🗑️ Delete “{w['term']}”", key=f"del{w['id']}",
                      on_click=db.delete_word, args=(w["id"],))

with st.expander("➕ Add a word"):
    with st.form(f"add{cat['id']}", clear_on_submit=True):
        t = st.text_input(lang["name"])
        r = st.text_input("Translation")
        n = st.text_input("Notes (optional)")
        if st.form_submit_button("Add") and t.strip() and r.strip():
            db.add_word(cat["id"], t, r, n)
            st.rerun()
