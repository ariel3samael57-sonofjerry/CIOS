#!/bin/bash
# update-ssh-sg.sh
SG_ID="sg-xxxxxxxx"
REGION="us-east-1"
MY_IP=$(curl -s https://checkip.amazonaws.com)

# Remove old rule (if exists) and add new one
aws ec2 revoke-security-group-ingress --group-id $SG_ID --protocol tcp --port 22 --cidr 0.0.0.0/0 2>/dev/null
aws ec2 authorize-security-group-ingress --group-id $SG_ID --protocol tcp --port 22 --cidr ${MY_IP}/32

echo "SSH access updated for IP: ${MY_IP}"
