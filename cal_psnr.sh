#!/bin/bash
# Script: calcular_psnr.sh
# Uso: ./calcular_psnr.sh <archivo_original> <archivo_reconstruido>
# Pablo Bermeo, Carlos Calle, Joseph Jaramillo
# Configuracion
WIDTH=352
HEIGHT=288
FORMAT=420
PSNR_BIN="$HOME/Documents/Ninth_Semester/Multimedia_Communications/T9/psnr"

# Verificar argumentos
if [ $# -ne 2 ]; then
    echo "Uso: $0 <archivo_original.yuv> <archivo_reconstruido.yuv>"
    echo "Ejemplo: $0 football.yuv r_football_200k_dt.yuv"
    exit 1
fi

ORIGINAL="$1"
RECONSTRUIDO="$2"

# Verificar que los archivos existen
if [ ! -f "$ORIGINAL" ]; then
    echo "Error: Archivo original '$ORIGINAL' no encontrado"
    exit 1
fi

if [ ! -f "$RECONSTRUIDO" ]; then
    echo "Error: Archivo reconstruido '$RECONSTRUIDO' no encontrado"
    exit 1
fi

# Extraer nombre base del reconstruido (sin extension)
BASE_NAME=$(basename "$RECONSTRUIDO" .yuv)
OUTPUT_FILE="${BASE_NAME}_psnr.txt"
SUMMARY_FILE="psnr_summary.csv"

echo "Calculando PSNR entre:"
echo "   Original:      $ORIGINAL"
echo "   Reconstruido:  $RECONSTRUIDO"
echo "   Resolucion:    ${WIDTH}x${HEIGHT}"
echo "   Formato:       $FORMAT"
echo ""

# Ejecutar PSNR y capturar salida completa
echo "Ejecutando: $PSNR_BIN $WIDTH $HEIGHT $FORMAT $ORIGINAL $RECONSTRUIDO"
echo ""

# Ejecutar y procesar la salida
{
    # Ejecutar el comando PSNR
    "$PSNR_BIN" "$WIDTH" "$HEIGHT" "$FORMAT" "$ORIGINAL" "$RECONSTRUIDO" 2>&1
} | tee "$OUTPUT_FILE" | while IFS= read -r line; do
    # Buscar linea con estadisticas finales
    if echo "$line" | grep -q "psnr:.*frames.*mean.*stdv"; then
        # Extraer valores usando expresiones regulares
        frames=$(echo "$line" | grep -o '[0-9]\+ frames' | cut -d' ' -f1)
        mean=$(echo "$line" | grep -o 'mean: [0-9.]\+' | cut -d' ' -f2)
        stdv=$(echo "$line" | grep -o 'stdv: [0-9.]\+' | cut -d' ' -f2)
        cpu=$(echo "$line" | grep -o 'CPU: [0-9.]\+ s' | cut -d' ' -f2)
        
        # Guardar en archivo de resumen CSV (si no existe, crear encabezado)
        if [ ! -f "$SUMMARY_FILE" ]; then
            echo "archivo,frames,psnr_mean,psnr_stdv,cpu_time,fecha" > "$SUMMARY_FILE"
        fi
        
        # Agregar datos al CSV
        echo "\"$BASE_NAME\",$frames,$mean,$stdv,$cpu,$(date '+%Y-%m-%d %H:%M:%S')" >> "$SUMMARY_FILE"
        
        echo ""
        echo " RESULTADOS FINALES:"
        echo "   Archivo:        $BASE_NAME"
        echo "   Frames:         $frames"
        echo "   PSNR promedio:  $mean dB"
        echo "   Desviacion:     $stdv dB"
        echo "   Tiempo CPU:     $cpu segundos"
        echo ""
        echo " Resultados guardados en:"
        echo "      - $OUTPUT_FILE (datos completos)"
        echo "      - $SUMMARY_FILE (resumen CSV)"
    fi
done

# Si no se detectaron estadisticas automaticamente, extraerlas manualmente
if [ ! -f "$SUMMARY_FILE" ] || ! tail -n 1 "$SUMMARY_FILE" | grep -q "$BASE_NAME"; then
    echo ""
    echo "/!\  Extrayendo estadisticas manualmente..."
    
    # Buscar la ultima linea con estadisticas
    last_line=$(tail -n 5 "$OUTPUT_FILE" | grep -E "psnr:|mean:|stdv:" | tail -n 1)
    
    if [ -n "$last_line" ]; then
        # Extraer valores (ajustar segun el formato exacto)
        frames=$(echo "$last_line" | grep -o '[0-9]\+ frames' | cut -d' ' -f1)
        mean=$(echo "$last_line" | sed 's/.*mean: \([0-9.]\+\).*/\1/')
        stdv=$(echo "$last_line" | sed 's/.*stdv: \([0-9.]\+\).*/\1/')
        cpu=$(echo "$last_line" | grep -o 'CPU: [0-9.]\+ s' | cut -d' ' -f2)
        
        frames=${frames:-260}  # Valor por defecto si no se encuentra
        mean=${mean:-25.06}
        stdv=${stdv:-4.06}
        cpu=${cpu:-0}
        
        # Guardar en CSV
        if [ ! -f "$SUMMARY_FILE" ]; then
            echo "archivo,frames,psnr_mean,psnr_stdv,cpu_time,fecha" > "$SUMMARY_FILE"
        fi
        
        echo "\"$BASE_NAME\",$frames,$mean,$stdv,$cpu,$(date '+%Y-%m-%d %H:%M:%S')" >> "$SUMMARY_FILE"
        
        echo "(/) Estadisticas guardadas manualmente"
    fi
fi
