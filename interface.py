from base64 import b64encode
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parent


@st.cache_data
def room_photo():
    return b64encode((ROOT / 'assets' / 'hotel-room.jpg').read_bytes()).decode('ascii')


def heading(kicker, title, description):
    st.markdown(
        f'<section class="heading"><img src="data:image/jpeg;base64,{room_photo()}" alt="">'
        f'<div class="heading-copy"><div class="eyebrow">{kicker}</div>'
        f'<h1>{title}</h1><p>{description}</p></div></section>',
        unsafe_allow_html=True,
    )


def readable_table(frame, show_index=False):
    html = frame.to_html(index=show_index, escape=True, border=0)
    st.markdown(f'<div class="sw-table">{html}</div>', unsafe_allow_html=True)


def stats(items):
    cards = ''.join(
        f'<div class="stat"><span>{label}</span><strong>{value}</strong><small>{note}</small></div>'
        for label, value, note in items
    )
    st.markdown(f'<div class="stats">{cards}</div>', unsafe_allow_html=True)
