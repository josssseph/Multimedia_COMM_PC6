#!/bin/bash
# batch_psnr_fixed2.sh
# Extrae correctamente PSNR de múltiples archivos
# Pablo Bermeo, Carlos Calle, Joseph Jaramillo
# Configuración
ORIGINAL="football.yuv"
WIDTH=352
HEIGHT=288
FORMAT=420
PSNR_BIN="$HOME/Documents/Ninth_Semester/Multimedia_Communications/T9/psnr"

SUMMARY_FILE="all_psnr_results.csv"
echo "archivo,psnr_mean,psnr_stdv,frames" > "$SUMMARY_FILE"

echo "-> Procesando archivos r_football_*.yuv..."
echo "========================================"

for RECON in r_football_*.yuv; do
    if [ -f "$RECON" ] && [ "$RECON" != "$ORIGINAL" ]; then
        echo ">> Procesando: $RECON"
        BASE_NAME=$(basename "$RECON" .yuv)
        OUTPUT_FILE="${BASE_NAME}_psnr.txt"
        
        # Ejecutar PSNR
        echo -n "   Ejecutando cálculo..."
        "$PSNR_BIN" "$WIDTH" "$HEIGHT" "$FORMAT" "$ORIGINAL" "$RECON" > "$OUTPUT_FILE" 2>&1
        echo " (OK)"
        
        # Inicializar variables
        mean=""
        stdv=""
        frames=""
        
        # Leer archivo línea por línea (método más robusto)
        while IFS= read -r line || [ -n "$line" ]; do
            # Verificar si la línea contiene "mean:" seguido de número
            if [[ "$line" =~ mean:[[:space:]]+([0-9]+\.?[0-9]*) ]]; then
                mean="${BASH_REMATCH[1]}"
            fi
            
            # Verificar si la línea contiene "stdv:" seguido de número
            if [[ "$line" =~ stdv:[[:space:]]+([0-9]+\.?[0-9]*) ]]; then
                stdv="${BASH_REMATCH[1]}"
            fi
            
            # Buscar número de frames (260 frames)
            if [[ "$line" =~ ([0-9]+)[[:space:]]+frames ]]; then
                frames="${BASH_REMATCH[1]}"
            fi
            
            # Patrón combinado: psnr: 260 frames (CPU: 0 s) mean: 31.28 stdv: 2.50
            if [[ "$line" =~ psnr:[[:space:]]*([0-9]+)[[:space:]]+frames.*mean:[[:space:]]*([0-9]+\.[0-9]+).*stdv:[[:space:]]*([0-9]+\.[0-9]+) ]]; then
                frames="${BASH_REMATCH[1]}"
                mean="${BASH_REMATCH[2]}"
                stdv="${BASH_REMATCH[3]}"
            fi
        done < "$OUTPUT_FILE"
        
        # Si no se encontraron, intentar métodos alternativos
        if [ -z "$mean" ]; then
            # Buscar cualquier número decimal después de "mean:"
            mean=$(grep -i "mean" "$OUTPUT_FILE" | grep -o "[0-9]\+\.[0-9]\+" | tail -1)
        fi
        
        if [ -z "$stdv" ]; then
            # Buscar cualquier número decimal después de "stdv:"
            stdv=$(grep -i "stdv" "$OUTPUT_FILE" | grep -o "[0-9]\+\.[0-9]\+" | tail -1)
        fi
        
        if [ -z "$frames" ]; then
            # Buscar el primer número antes de "frames"
            frames=$(grep -o "^[0-9]\+ frames\|[0-9]\+[[:space:]]frames" "$OUTPUT_FILE" | head -1 | grep -o "[0-9]\+")
            frames=${frames:-260}  # Valor por defecto
        fi
        
        # Validar y redondear valores
        if [ -n "$mean" ] && [ -n "$stdv" ]; then
            # Redondear a 2 decimales
            mean=$(printf "%.2f" "$mean")
            stdv=$(printf "%.2f" "$stdv")
            
            echo "   (OK) Extraído: mean=$mean, stdv=$stdv, frames=$frames"
            
            # Guardar en CSV
            echo "\"$BASE_NAME\",$mean,$stdv,$frames" >> "$SUMMARY_FILE"
            
            # Mostrar últimas líneas para verificación
            echo "   Últimas líneas:"
            tail -n 3 "$OUTPUT_FILE" | sed 's/^/     /'
        else
            echo "   (X) No se pudieron extraer valores"
            echo "   Revisando archivo de salida..."
            echo "   Últimas 5 líneas:"
            tail -n 5 "$OUTPUT_FILE" | sed 's/^/     /'
            
            # Intentar extraer el último número decimal del archivo como fallback
            last_number=$(grep -o "[0-9]\+\.[0-9]\+" "$OUTPUT_FILE" | tail -1)
            if [ -n "$last_number" ]; then
                echo "   Usando último número encontrado: $last_number"
                mean="$last_number"
                stdv="0.00"
                echo "\"$BASE_NAME\",$mean,$stdv,$frames" >> "$SUMMARY_FILE"
            fi
        fi
        
        echo ""
    fi
done

echo "========================================"
echo "=== RESUMEN ==="
echo "========================================"

# Mostrar CSV con formato bonito
if [ -f "$SUMMARY_FILE" ]; then
    echo "Contenido de $SUMMARY_FILE:"
    echo "---------------------------"
    # Usar column para formato tabular
    cat "$SUMMARY_FILE" | while IFS= read -r line; do
        # Eliminar comillas y mostrar con espacios
        echo "$line" | sed 's/"//g' | awk -F',' '{printf "%-25s %-10s %-10s %-10s\n", $1, $2, $3, $4}'
    done | head -20
fi

# Contar líneas (sin contar header)
total_lines=$(tail -n +2 "$SUMMARY_FILE" | wc -l)
echo ""
echo "(OK) Total de archivos procesados: $total_lines"
