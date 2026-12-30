# syntax=docker/dockerfile:1
# frontend · imagen multi-etapa (F12-T1, RT-06)
# Etapa 1: Angular 20 LTS se compila con Node 20 (npm ci respeta el package-lock.json).
FROM node:20-alpine AS build
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
RUN npm run build

# Etapa 2: nginx 1.27 sirve los estáticos y hace de proxy de /api/** hacia el gateway (F12-T4).
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /build/dist/frontend/browser /usr/share/nginx/html
EXPOSE 80
