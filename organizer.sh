#!/bin/bash

SOURCE_FILE="grades.csv"
ARCHIVE_DIR="archive"
LOG_FILE="organizer.log"

# 1. Make sure the archive directory exists
if [ ! -d "$ARCHIVE_DIR" ]; then
    mkdir "$ARCHIVE_DIR"
    echo "Created directory: $ARCHIVE_DIR"
else
    echo "Directory already exists: $ARCHIVE_DIR"
fi

# 2. Build the timestamp
TIMESTAMP=$(date +"%Y%m%d-%H%M%S")

# 3. Stop early if there is nothing to archive
if [ ! -f "$SOURCE_FILE" ]; then
    echo "Error: $SOURCE_FILE was not found in $(pwd). Nothing to archive."
    exit 1
fi

# 4. Move the file into the archive under its new timestamped name
ARCHIVED_NAME="grades_${TIMESTAMP}.csv"

mv "$SOURCE_FILE" "${ARCHIVE_DIR}/${ARCHIVED_NAME}"
if [ $? -ne 0 ]; then
    echo "Error: failed to move $SOURCE_FILE into $ARCHIVE_DIR."
    exit 1
fi
echo "Archived $SOURCE_FILE as ${ARCHIVE_DIR}/${ARCHIVED_NAME}"

# 5. Reset the workspace with a fresh empty grades.csv
touch "$SOURCE_FILE"
echo "Created a fresh empty $SOURCE_FILE"

# 6. Append the details of this run to the log
echo "$TIMESTAMP | original: $SOURCE_FILE | archived as: ${ARCHIVE_DIR}/${ARCHIVED_NAME}" >> "$LOG_FILE"
echo "Logged the operation in $LOG_FILE"

exit 0
