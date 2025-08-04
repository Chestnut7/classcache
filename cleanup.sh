#!/bin/bash
FOLDER="static/videos"
DAYS=7
find "$FOLDER" -type f -mtime +$DAYS -delete
