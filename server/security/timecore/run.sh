#!/bin/bash
# TIME CORE verification run: collector -> Seal verdict -> Recon playbook -> state/alerts.
set -u
cd /root/cios/security/timecore
exec python3 timecore.py
