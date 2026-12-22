FROM node:24-bookworm-slim AS build
WORKDIR /srv/web
COPY package*.json ./
RUN npm ci
COPY . .
ARG API_INTERNAL_URL
ENV NEXT_TELEMETRY_DISABLED=1
RUN test -n "$API_INTERNAL_URL" && npm run build && npm prune --omit=dev

FROM node:24-bookworm-slim
WORKDIR /srv/web
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1
COPY --from=build --chown=node:node /srv/web ./
USER node
EXPOSE 3000
CMD ["node","node_modules/next/dist/bin/next","start","--hostname","0.0.0.0"]
