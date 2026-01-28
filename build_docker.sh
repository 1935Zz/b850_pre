#!/bin/bash
NAMESPACE="${1:-codebase_b850_app}"
docker build -t "$NAMESPACE" .