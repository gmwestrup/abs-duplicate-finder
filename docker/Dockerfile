FROM python:3.12-slim

LABEL org.opencontainers.image.title="ABS Duplicate Finder" \
      org.opencontainers.image.description="Find, compare and clean up duplicate audiobooks in Audiobookshelf" \
      org.opencontainers.image.licenses="MIT"

WORKDIR /app
RUN pip install --no-cache-dir flask requests rapidfuzz mutagen

COPY abs_dupes.pyw ./

# Settings, scan results, change log and metadata.json backups
VOLUME ["/config"]
# Your audiobook library, mounted read-write only if you want editing
VOLUME ["/library"]
EXPOSE 5057

ENV IN_DOCKER=1 PORT=5057 PYTHONUNBUFFERED=1
CMD ["python", "abs_dupes.pyw"]
