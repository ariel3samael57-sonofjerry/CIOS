#!/bin/bash
# monitor-disk-inode.sh
LIMIT=90
HOSTNAME=$(hostname -f)
FROM_EMAIL="admin@example.com"
TO_EMAIL="ops@example.com"

# Check Disk Space
df -H | grep -vE '^Filesystem|tmpfs|cdrom' | awk '{ print $5 " " $1 }' | while read output;
do
  usage=$(echo $output | awk '{ print $1}' | cut -d'%' -f1 )
  partition=$(echo $output | awk '{ print $2 }' )
  if [ $usage -ge $LIMIT ]; then
    echo "Warning: Disk space on $HOSTNAME partition $partition is at ${usage}%" | \
    mail -s "Disk Alert: $HOSTNAME" $TO_EMAIL
  fi
done

# Check Inode Usage
df -i | grep -vE '^Filesystem|tmpfs|cdrom' | awk '{ print $5 " " $1 }' | while read output;
do
  usage=$(echo $output | awk '{ print $1}' | cut -d'%' -f1 )
  partition=$(echo $output | awk '{ print $2 }' )
  if [ $usage -ge $LIMIT ]; then
    echo "Warning: Inode usage on $HOSTNAME partition $partition is at ${usage}%" | \
    mail -s "Inode Alert: $HOSTNAME" $TO_EMAIL
  fi
done
