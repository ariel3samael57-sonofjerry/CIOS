#!/bin/bash
# Monthly cost / footprint check. 1st of the month, 9:00 AM Eastern.
# Always uses IMDSv2 (no credentials). AWS CLI inventory only if a read-only
# credential is already present. Never creates or prints credentials.
set -u
. /home/ec2-user/cios/bin/cios-admin.env
LOCK="$LOCKDIR/cost-check.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

YM="$(date +%Y-%m)"
REPORT="$OUT/cost_check_${YM}.md"
TMP="$REPORT.tmp"
imds_token() {
  curl -s -S --max-time 3 -X PUT "http://169.254.169.254/latest/api/token" \
    -H "X-aws-ec2-metadata-token-ttl-seconds: 60"
}
imds() {
  local token="$1" path="$2"
  curl -s -S --max-time 3 -H "X-aws-ec2-metadata-token: $token" \
    "http://169.254.169.254/latest/meta-data/${path}"
}

{
  echo "# CIOS cost check — $YM"
  echo
  echo "Written $(date '+%Y-%m-%d %H:%M %Z')."
  echo

  echo "## Instance metadata (IMDSv2)"
  TOKEN="$(imds_token || true)"
  if [ -z "${TOKEN:-}" ]; then
    echo "Could not fetch an IMDSv2 token. Metadata check failed."
    TYPE="unknown"
  else
    TYPE="$(imds "$TOKEN" instance-type || echo unknown)"
    IID="$(imds "$TOKEN" instance-id || echo unknown)"
    AZ="$(imds "$TOKEN" placement/availability-zone || echo unknown)"
    AMI="$(imds "$TOKEN" ami-id || echo unknown)"
    echo "- Instance type: **${TYPE}**"
    echo "- Instance id: ${IID}"
    echo "- Availability zone: ${AZ}"
    echo "- AMI: ${AMI}"
    if [ "$TYPE" = "t3.micro" ]; then
      echo "- Result: still the expected t3.micro (~\$7.59/mo on-demand in us-east-2, subject to current AWS pricing)."
    else
      echo "- **ALERT: instance type is ${TYPE}, not t3.micro.**"
    fi
  fi
  echo

  echo "## AWS CLI inventory (us-east-2)"
  # Detect credentials without printing them: a failed STS call means we skip inventory.
  if ! command -v aws >/dev/null 2>&1; then
    echo "AWS CLI is not installed. Only the metadata check ran."
  elif ! aws sts get-caller-identity --region us-east-2 >/dev/null 2>&1; then
    echo "No AWS credential is available on this server. Only the metadata check ran. No credential was created or requested."
  else
    echo "A credential answered STS. Listing running instances, EBS volumes, and Elastic IPs in us-east-2."
    echo
    echo "### Running instances"
    echo '```'
    aws ec2 describe-instances --region us-east-2 \
      --filters Name=instance-state-name,Values=running \
      --query 'Reservations[].Instances[].{id:InstanceId,type:InstanceType,az:Placement.AvailabilityZone,state:State.Name}' \
      --output table 2>&1 || echo "(describe-instances failed)"
    echo '```'
    echo
    echo "### EBS volumes"
    echo '```'
    aws ec2 describe-volumes --region us-east-2 \
      --query 'Volumes[].{id:VolumeId,size:Size,type:VolumeType,state:State,az:AvailabilityZone}' \
      --output table 2>&1 || echo "(describe-volumes failed)"
    echo '```'
    echo
    echo "### Elastic IPs"
    echo '```'
    aws ec2 describe-addresses --region us-east-2 \
      --query 'Addresses[].{ip:PublicIp,id:AllocationId,assoc:AssociationId}' \
      --output table 2>&1 || echo "(describe-addresses failed)"
    echo '```'
  fi
  echo
  echo "End of cost check."
} >"$TMP"
mv "$TMP" "$REPORT"
log "cost-check wrote $REPORT (type=${TYPE:-unknown})"
cat "$REPORT"
