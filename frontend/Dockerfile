FROM node:20-alpine AS base
WORKDIR /app

# ---- dev stage ----
FROM base AS dev
COPY package*.json ./
RUN npm ci
# Source mounted via volume
CMD ["npm", "run", "dev"]

# ---- build stage ----
FROM base AS build
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# ---- prod stage (nginx) ----
FROM nginx:alpine AS prod
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
