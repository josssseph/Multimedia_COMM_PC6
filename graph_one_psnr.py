#!/usr/bin/env python3
# graficar_psnr_simple.py
# Pablo Bermeo, Carlos Calle, Joseph Jaramillo

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import sys
import os

def graficar_psnr_individual(archivo_csv):
    """Grafica PSNR para un solo archivo reconstruido"""
    
    # Cargar datos
    df = pd.read_csv(archivo_csv)
    
    # Si hay múltiples filas (por si acaso), tomar la última
    if len(df) > 1:
        df = df.tail(1)
    
    # Extraer datos
    archivo = df['archivo'].iloc[0]
    psnr_mean = df['psnr_mean'].iloc[0]
    psnr_stdv = df['psnr_stdv'].iloc[0]
    frames = df['frames'].iloc[0]
    
    # Crear gráfico
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Gráfico de barras simple
    bars = ax.bar(['PSNR'], [psnr_mean], 
                  yerr=[psnr_stdv], 
                  capsize=15,
                  color='#ff7f0e',
                  edgecolor='#1f77b4',
                  linewidth=2,
                  alpha=0.8,
                  width=0.6)
    
    # Personalizar
    ax.set_ylabel('PSNR (dB)', fontsize=12, fontweight='bold')
    ax.set_title(f'Calidad PSNR: {archivo}\n{psnr_mean:.2f} dB +/- {psnr_stdv:.2f} dB', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Añadir valor encima de la barra
    ax.text(0, psnr_mean + psnr_stdv + 0.5, 
            f'{psnr_mean:.2f} dB\n+/- {psnr_stdv:.2f} dB', 
            ha='center', va='bottom', fontsize=12, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.3))
    
    # Línea horizontal de referencia
    ax.axhline(y=psnr_mean, color='red', linestyle='--', alpha=0.5, linewidth=1)
    
    # Información adicional
    info_text = f'Archivo: {archivo}\nFrames: {frames}\nPSNR: {psnr_mean:.2f} dB\nDesviación: {psnr_stdv:.2f} dB'
    ax.text(1.05, 0.5, info_text, transform=ax.transAxes, fontsize=11,
            verticalalignment='center',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='lightgray', alpha=0.5))
    
    # Ajustar límites del eje Y
    ax.set_ylim(0, max(psnr_mean + psnr_stdv * 3, 50))
    
    # Guardar gráfico
    nombre_base = os.path.splitext(archivo_csv)[0]
    output_file = f"{nombre_base}_grafico.png"
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    
    print(f"(OK) Gráfico guardado como: {output_file}")
    print(f">> Resultados para {archivo}:")
    print(f"   PSNR promedio: {psnr_mean:.2f} dB")
    print(f"   Desviación estándar: {psnr_stdv:.2f} dB")
    print(f"   Frames procesados: {frames}")
    
    plt.show()

def main():
    if len(sys.argv) != 2:
        print("Uso: python graficar_psnr_simple.py <archivo_csv>")
        print("Ejemplo: python graficar_psnr_simple.py r_football_200k_dt_psnr.txt")
        print("\nNota: Debes ejecutar primero:")
        print("      ./calcular_psnr.sh football.yuv r_football_200k_dt.yuv")
        sys.exit(1)
    
    archivo_csv = sys.argv[1]
    
    if not os.path.exists(archivo_csv):
        print(f"(X) Error: El archivo '{archivo_csv}' no existe.")
        print("   Asegúrate de ejecutar primero calcular_psnr.sh")
        sys.exit(1)
    
    graficar_psnr_individual(archivo_csv)

if __name__ == "__main__":
    main()
