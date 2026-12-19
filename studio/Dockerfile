# Lean Design Studio. The build context is the repository root:
#   docker build -f studio/Dockerfile -t lean-design .
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 STUDIO_HOME=/srv/repo/studio HOST=0.0.0.0 PORT=8620 PORT_STRICT=1
WORKDIR /srv/repo/studio
RUN useradd --create-home --uid 10001 studio
# the studio, the rule animations, the atlas and rule data the screens and the rules service read
COPY studio /srv/repo/studio
COPY app/scenes /srv/repo/app/scenes
COPY app/data /srv/repo/app/data
COPY rules /srv/repo/rules
RUN set -e; args="-r server/requirements.txt"; [ -f requirements.txt ] && args="$args -r requirements.txt"; pip install $args
RUN mkdir -p data models && chown -R studio:studio /srv/repo/studio/data /srv/repo/studio/models
USER studio
VOLUME ["/srv/repo/studio/data"]
EXPOSE 8620
# The server starts with no key and says so at /api/health. Lean (the proof build) is not in the image:
# rules can be read, but a rule cannot be proved or saved. Mount a Lean toolchain and lean/ to turn that on.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import os,sys,urllib.request as u; sys.exit(0 if u.urlopen('http://127.0.0.1:%s/api/health' % os.environ.get('PORT','8620'), timeout=4).status == 200 else 1)"
CMD ["python", "-m", "server"]
