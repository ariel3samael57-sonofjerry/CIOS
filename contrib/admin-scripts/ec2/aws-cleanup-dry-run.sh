#!/bin/bash
# aws-cleanup-dry-run.sh

echo "=== Unattached EBS Volumes ==="
aws ec2 describe-volumes \
  --filters Name=status,Values=available \
  --query 'Volumes[*].[VolumeId,Size,CreateTime]' \
  --output table

# To delete, uncomment:
# aws ec2 describe-volumes --filters Name=status,Values=available --query 'Volumes[*].VolumeId' --output text | xargs -n1 aws ec2 delete-volume --volume-id

echo "=== Old Snapshots (>90 days) ==="
CUTOFF=$(date -d '90 days ago' --iso-8601)
aws ec2 describe-snapshots --owner-ids self \
  --query "Snapshots[?StartTime<='$CUTOFF'].[SnapshotId,StartTime,VolumeSize]" \
  --output table

# To delete, uncomment:
# aws ec2 describe-snapshots --owner-ids self --query "Snapshots[?StartTime<='$CUTOFF'].SnapshotId" --output text | xargs -n1 aws ec2 delete-snapshot --snapshot-id

echo "=== Unused Elastic IPs ==="
aws ec2 describe-addresses \
  --query 'Addresses[?AssociationId==null].[PublicIp,AllocationId]' \
  --output table

# To release, uncomment:
# aws ec2 describe-addresses --query 'Addresses[?AssociationId==null].AllocationId' --output text | xargs -n1 aws ec2 release-address --allocation-id
