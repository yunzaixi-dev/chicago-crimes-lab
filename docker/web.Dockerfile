FROM node:22-bookworm-slim

WORKDIR /workspace/frontend

CMD ["sh", "-lc", "if [ -f package.json ]; then npm install && npm run build && npm run start; else printf 'frontend not ready yet\n' && sleep infinity; fi"]
