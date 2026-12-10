#!/bin/bash
# Delete application logs older than 7 days
LOG_DIR=$1
find $LOG_DIR -name *.log -mtime +7 -delete
echo "Cleanup complete"
