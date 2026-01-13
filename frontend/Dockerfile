FROM node:20-alpine AS base

# Install dependencies
FROM base AS deps

# Install build tools for native modules
RUN apk add --no-cache libc6-compat python3 make g++

WORKDIR /app

# Copy package.json and package-lock.json first
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install

# Build
FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY frontend/ .

ARG NEXT_PUBLIC_CONTRACT_ADDRESS
ARG NEXT_PUBLIC_MUSD_ADDRESS
ARG NEXT_PUBLIC_SYSTEM_WALLET
ARG NEXT_PUBLIC_MANTLE_RPC_URL
ARG NEXT_PUBLIC_PAYMASTER_ADDRESS
ARG NEXT_PUBLIC_WALLET_CONNECT_PROJECT_ID

ENV NEXT_PUBLIC_CONTRACT_ADDRESS=$NEXT_PUBLIC_CONTRACT_ADDRESS
ENV NEXT_PUBLIC_MUSD_ADDRESS=$NEXT_PUBLIC_MUSD_ADDRESS
ENV NEXT_PUBLIC_SYSTEM_WALLET=$NEXT_PUBLIC_SYSTEM_WALLET
ENV NEXT_PUBLIC_MANTLE_RPC_URL=$NEXT_PUBLIC_MANTLE_RPC_URL
ENV NEXT_PUBLIC_PAYMASTER_ADDRESS=$NEXT_PUBLIC_PAYMASTER_ADDRESS
ENV NEXT_PUBLIC_WALLET_CONNECT_PROJECT_ID=$NEXT_PUBLIC_WALLET_CONNECT_PROJECT_ID

RUN npm run build

# Production environment
FROM base AS runner
WORKDIR /app

ENV NODE_ENV=production

# Python environment and dependencies installation
RUN apk add --no-cache python3 py3-pip git build-base linux-headers
COPY requirements.txt .
# --break-system-packages is required for Alpine
# Frontend only needs blockchain libraries for export_payroll.py
# pygame and nfcpy are not needed (to avoid build issues on Alpine)
RUN pip3 install --no-cache-dir --break-system-packages web3>=6.0.0 eth-account>=0.10.0 structlog>=24.0.0 python-dotenv>=1.0.0 pydantic>=2.0.0 pydantic-settings>=2.0.0

RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

# Copy public files and build artifacts
COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

# Python script directory creation and permissions
RUN mkdir -p /app/src /app/data /app/exports && \
    chown -R nextjs:nodejs /app/src /app/data /app/exports

USER nextjs

EXPOSE 3000

ENV PORT=3000
ENV HOSTNAME="0.0.0.0"
ENV PYTHONPATH="/app/src"

CMD ["node", "server.js"]
