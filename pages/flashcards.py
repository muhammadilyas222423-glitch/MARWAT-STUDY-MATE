import streamlit as st

from src.auth.session import require_auth
from src.services.study import choose_lecture, choose_set, make_set, show_error

uid = int(require_auth()["id"])
st.title("Flashcards")
doc_id, rows = choose_lecture(uid)
if st.button("Generate new set", type="primary"):
    try:
        make_set(uid, doc_id, rows, "flashcards")
    except Exception as exc:
        show_error(exc)

set_id, cards = choose_set(uid, "flashcards")
state = st.session_state
if state.get("card_set") != set_id:
    state.update(card_set=set_id, card=0, flipped=False)


def move(step):
    state.update(card=(state.card + step) % len(cards), flipped=False)


def flip():
    state.flipped = not state.flipped


with st.container(border=True):
    st.caption(f"Card {state.card + 1} of {len(cards)} · {'Answer' if state.flipped else 'Question'}")
    st.subheader(cards[state.card]["back" if state.flipped else "front"])
a, b, c = st.columns(3)
a.button("Previous", on_click=move, args=(-1,), use_container_width=True)
b.button("Flip card", on_click=flip, use_container_width=True)
c.button("Next", on_click=move, args=(1,), use_container_width=True)
