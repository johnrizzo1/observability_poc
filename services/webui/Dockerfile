# Build stage for React app
FROM node:18-alpine as build

WORKDIR /app/client
COPY client/package*.json ./
RUN npm ci
COPY client/ ./
RUN npm run build

# Production stage
FROM node:18-alpine

WORKDIR /app

# Copy server files
COPY package*.json ./
RUN npm ci --omit=dev

COPY server.js ./
COPY loki-transport.js ./

# Copy built React app
COPY --from=build /app/client/build ./client/build

EXPOSE 3000

ENV NODE_ENV=production

CMD ["node", "server.js"]