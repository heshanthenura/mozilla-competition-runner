#!/bin/bash
gh act workflow_dispatch \
  --bind \
  --input submission_id=0d6b2f56-6983-4c3b-9d59-835e67807f6f \
  --var API_URL=https://dev-tunnel.hefttech.com \
  --secret-file .secrets
