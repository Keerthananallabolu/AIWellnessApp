#!/bin/bash
# Run backend API and Streamlit frontend concurrently (Linux / macOS)
# Make sure to chmod +x run.sh
export OPENAI_API_KEY=${OPENAI_API_KEY:-}
uvicorn backend.main:app --reload --port 8000 &
sleep 1
streamlit run frontend/app.py
