FROM node:24-bookworm-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY tsconfig.json tsconfig.build.json ./
COPY src ./src
RUN npm run build

FROM node:24-bookworm-slim
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY --from=build /app/dist ./dist
COPY migrations ./migrations
# A folder that all commands can write to. Their common group is 20000, and new files keep it.
RUN install --directory --group=20000 --mode=2775 /data
EXPOSE 3000
CMD ["node", "--enable-source-maps", "dist/main.js"]
