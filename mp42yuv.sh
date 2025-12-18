#!/bin/bash

# Script simple para convertir todos los r_football_*.mp4 a YUV

echo "Convirtiendo archivos r_football_*.mp4 a YUV..."

for mp4 in r_football_*.mp4; do
    if [ -f "$mp4" ]; then
        base="${mp4%.mp4}"
        echo "Convirtiendo: $mp4 -> $base.yuv"
        ffmpeg -i "$mp4" -c:v rawvideo -pix_fmt yuv420p "$base.yuv"
    fi
done

echo "Conversión completada."
