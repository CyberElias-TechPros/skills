# syntax=docker/dockerfile:1
#
# The catalogue as a container, for hosts that ask for a Dockerfile instead of a build command:
# Fly, Render, Railway, Cloud Run, or a plain `docker run` on the VPS.
#
#   docker build -t ai-skills .
#   docker run --rm -p 8080:8080 ai-skills
#
# Nothing here is copied from a developer machine: `app/www/` is a build directory and stays out of
# git, so the first stage generates it with the same script Vercel runs. If the build fails, the
# image fails — an empty site is worse than no site.

FROM python:3.13-slim AS bundle
WORKDIR /src
COPY . .
RUN sh tools/vercel_build.sh

FROM caddy:2-alpine
COPY deploy/container.Caddyfile /etc/caddy/Caddyfile
COPY --from=bundle /src/app/www /srv/app/www
ENV PORT=8080
EXPOSE 8080
