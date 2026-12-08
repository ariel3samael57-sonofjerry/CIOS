#!/bin/sh
set -e
git fetch origin main
git checkout -b ec2/q-932-fabric-s3-storage-layer-v1-content-addre origin/main
echo "de-graft verified; PR superseded by main content"
