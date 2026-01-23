import streamlit as st
from .text_area import render_text_input
from .buttons import render_action_buttons

def render_input():
    """Main input panel entry point."""
    text = render_text_input()
    run_btn, clear_btn = render_action_buttons()
    return text, run_btn, clear_btn
