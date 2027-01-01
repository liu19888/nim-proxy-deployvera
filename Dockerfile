FROM ghcr.io/miztertea/nim-proxy@sha256:2cbd7245af85d1082ad22b5a303e7aba96be64d52a3e1b93d6e2feea041b18d5 AS upstream
FROM python:3.13-alpine
LABEL org.opencontainers.image.source="https://github.com/miztertea/nim-proxy" \
      org.opencontainers.image.description="Fresh NVIDIA NIM API gateway deployment wrapper; upstream binary unchanged" \
      org.opencontainers.image.licenses="MIT"
COPY --from=upstream /nim-proxy /nim-proxy
WORKDIR /app
COPY bootstrap.py /app/bootstrap.py
RUN mkdir -p /data && chown 10001:10001 /data
ENV HOST=0.0.0.0 PORT=8000 DATA_DIR=/data TRUST_PROXY=true PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s CMD ["/nim-proxy", "--health"]
ENTRYPOINT ["python3", "/app/bootstrap.py"]
