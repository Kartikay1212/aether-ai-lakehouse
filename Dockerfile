FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir streamlit==1.45.1 && useradd -m aether
COPY --chown=aether:aether . .
RUN chown aether:aether /app
USER aether
RUN python aether_incremental.py --batch 0 && python aether_incremental.py --batch 1
EXPOSE 8501
CMD ["python","-m","streamlit","run","ai/app.py","--server.address=0.0.0.0","--server.port=8501"]
