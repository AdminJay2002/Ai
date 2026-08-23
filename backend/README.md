# Backend skeleton for AI monetization platform

This directory contains a minimal FastAPI app that proxies OpenAI-compatible requests to the local vLLM/LiteLLM endpoint and provides a placeholder for billing and API-key middleware.

Usage:
- Build the image: docker build -t ai-backend:dev .
- Run locally with environment variables set for VLLM_API_BASE and ADMIN_API_KEY.
