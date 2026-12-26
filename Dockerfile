FROM node:26.13.1-alpine3.23
WORKDIR /app
COPY package.json ./
COPY src/main.ts src/app.ts ./src/
USER 65532:65532
EXPOSE 8080
CMD ["node", "src/main.ts"]
