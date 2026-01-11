FROM node:18-alpine
WORKDIR /app

# Copy package first for caching
COPY package.json ./
RUN npm install

# Copy source
COPY . .

# Expose port (default 3001 in index.js)
EXPOSE 3001

CMD ["node", "index.js"]
