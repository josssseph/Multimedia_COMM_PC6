#!/usr/bin/env python3
# graph_varius_psnr_fixed.py
# Versión simplificada y robusta

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import sys
import os
import re

def extraer_info_nombre(nombre):
    """Extrae información del nombre del archivo"""
    nombre = str(nombre).strip()
    
    # Patrones: r_football_200k_dt o r_football_15qp_dk
    patrones = [
        r'r_football_(\d+)(k|qp)_(d[k|t])',  # Con underscore
        r'r_football_(\d+)(k|qp)(d[k|t])',    # Sin underscore
        r'.*_(\d+)(k|qp).*(d[k|t])'          # Más flexible
    ]
    
    for patron in patrones:
        match = re.search(patron, nombre, re.IGNORECASE)
        if match:
            valor = match.group(1)
            tipo = match.group(2).lower()
            distancia = match.group(3).lower()
            
            # Determinar si es bitrate o QP
            if tipo == 'k':
                tipo_val = 'bitrate'
                etiqueta = f"{valor}kbps"
                valor_num = int(valor)
            else:  # 'qp'
                tipo_val = 'qp'
                etiqueta = f"QP {valor}"
                valor_num = int(valor)
            
            # Determinar distancia
            if 'dk' in distancia:
                dist_etiqueta = 'dk'
                dist_nombre = 'Distancia Simétrica'
            else:
                dist_etiqueta = 'dt'
                dist_nombre = 'Distancia Asimétrica'
            
            return {
                'valor': valor_num,
                'tipo': tipo_val,
                'distancia': dist_etiqueta,
                'distancia_nombre': dist_nombre,
                'etiqueta': etiqueta,
                'etiqueta_completa': f"{etiqueta} ({dist_etiqueta})"
            }
    
    # Si no coincide con ningún patrón, devolver información básica
    return {
        'valor': 0,
        'tipo': 'desconocido',
        'distancia': 'desconocido',
        'distancia_nombre': 'Desconocido',
        'etiqueta': nombre,
        'etiqueta_completa': nombre
    }

def graficar_comparativo(archivo_csv):
    """Grafica comparación de múltiples archivos"""
    
    # Cargar datos
    try:
        df = pd.read_csv(archivo_csv)
    except Exception as e:
        print(f"(X) Error al cargar el archivo CSV: {e}")
        print("   Verifica que el archivo existe y tiene el formato correcto")
        return
    
    if len(df) == 0:
        print("(X) El archivo CSV está vacío")
        print("   Ejecuta primero: ./batch_psnr_fixed.sh")
        return
    
    print(f"(OK) Datos cargados: {len(df)} archivos")
    print("\n>> Datos cargados:")
    print(df.to_string(index=False))
    
    # Procesar nombres de archivos
    datos_procesados = []
    for _, row in df.iterrows():
        info = extraer_info_nombre(row['archivo'])
        
        datos_procesados.append({
            'archivo': row['archivo'],
            'psnr_mean': float(row['psnr_mean']),
            'psnr_stdv': float(row['psnr_stdv']),
            'frames': int(row['frames']) if 'frames' in row else 260,
            'distancia': info['distancia'],
            'distancia_nombre': info['distancia_nombre'],
            'tipo': info['tipo'],
            'valor': info['valor'],
            'etiqueta': info['etiqueta'],
            'etiqueta_completa': info['etiqueta_completa']
        })
    
    df_procesado = pd.DataFrame(datos_procesados)
    
    print("\n>> Datos procesados:")
    print(df_procesado[['archivo', 'tipo', 'distancia', 'psnr_mean', 'psnr_stdv']].to_string(index=False))
    
    # Separar por tipo (bitrate o QP)
    for tipo in df_procesado['tipo'].unique():
        if tipo == 'desconocido':
            continue
            
        df_tipo = df_procesado[df_procesado['tipo'] == tipo]
        
        # Crear gráfico
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Ordenar por valor
        df_tipo = df_tipo.sort_values('valor')
        
        # Separar por distancia
        distancias = sorted(df_tipo['distancia'].unique())
        colores = {'dk': '#1f77b4', 'dt': '#ff7f0e'}  # Azul y naranja
        
        # Preparar datos para gráfico agrupado
        valores_unicos = sorted(df_tipo['valor'].unique())
        x = np.arange(len(valores_unicos))
        ancho = 0.35
        
        # Para cada distancia
        for i, distancia in enumerate(distancias):
            df_dist = df_tipo[df_tipo['distancia'] == distancia].sort_values('valor')
            
            # Obtener valores ordenados
            psnr_vals = []
            std_vals = []
            etiquetas = []
            
            for valor in valores_unicos:
                fila = df_dist[df_dist['valor'] == valor]
                if not fila.empty:
                    psnr_vals.append(fila['psnr_mean'].iloc[0])
                    std_vals.append(fila['psnr_stdv'].iloc[0])
                    etiquetas.append(fila['etiqueta'].iloc[0])
                else:
                    psnr_vals.append(0)
                    std_vals.append(0)
            
            # Posiciones de las barras
            desplazamiento = (i - 0.5) * ancho if len(distancias) > 1 else 0
            posiciones = x + desplazamiento
            
            # Crear barras
            barras = ax.bar(posiciones, psnr_vals, ancho,
                          yerr=std_vals, capsize=5,
                          label=f"{df_dist['distancia_nombre'].iloc[0]}",
                          color=colores.get(distancia, 'gray'),
                          alpha=0.8,
                          edgecolor='black')
            
            # Añadir texto sobre cada barra con valor y desviación estándar
            for bar, valor, std in zip(barras, psnr_vals, std_vals):
                if valor > 0:  # Solo si hay dato
                    altura = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2, 
                           altura + std + 1.0, 
                           f'{valor:.2f} dB\n+/- {std:.2f} dB', 
                           ha='center', va='bottom', fontsize=9, fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.2', facecolor='yellow', alpha=0.3))
            
        
        # Configurar ejes
        if tipo == 'bitrate':
            etiquetas_eje = [f"{v}kbps" for v in valores_unicos]
            titulo_eje_x = 'Bitrate (kbps)'
        else:  # QP
            etiquetas_eje = [f"QP {v}" for v in valores_unicos]
            titulo_eje_x = 'Valor QP'
        
        ax.set_xlabel(titulo_eje_x, fontsize=12, fontweight='bold')
        ax.set_ylabel('PSNR (dB)', fontsize=12, fontweight='bold')
        ax.set_title(f'Comparación de Calidad PSNR - {tipo.capitalize()}', 
                    fontsize=14, fontweight='bold', pad=20)
        
        ax.set_xticks(x)
        ax.set_xticklabels(etiquetas_eje)
        ax.legend()
        
        # Añadir cuadrícula
        ax.grid(True, alpha=0.3, linestyle='--', axis='y')
        
        # Ajustar límites del eje Y
        max_val = df_tipo['psnr_mean'].max() + df_tipo['psnr_stdv'].max()
        ax.set_ylim(0, max_val * 1.25)  # Aumentado para acomodar el texto
        
        # Guardar gráfico
        nombre_base = os.path.splitext(archivo_csv)[0]
        output_file = f"{nombre_base}_{tipo}_comparacion.png"
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        
        print(f"\n(OK) Gráfico guardado: {output_file}")
        
        # Mostrar estadísticas
        print(f"\n=== Estadísticas - {tipo.upper()} ===")
        print("-" * 50)
        for distancia in distancias:
            df_dist = df_tipo[df_tipo['distancia'] == distancia]
            print(f"\n{df_dist['distancia_nombre'].iloc[0]}:")
            for _, row in df_dist.iterrows():
                print(f"  {row['etiqueta']}: {row['psnr_mean']:.2f} dB +/- {row['psnr_stdv']:.2f} dB")
        
        plt.show()
    
    # Si solo hay un tipo de datos, mostrar gráfico simple
    if len(df_procesado['tipo'].unique()) == 1:
        fig2, ax2 = plt.subplots(figsize=(12, 7))
        
        # Ordenar por PSNR
        df_sorted = df_procesado.sort_values('psnr_mean', ascending=False)
        
        barras = ax2.bar(range(len(df_sorted)), df_sorted['psnr_mean'],
                        yerr=df_sorted['psnr_stdv'], capsize=5,
                        color=plt.cm.viridis(np.linspace(0.2, 0.8, len(df_sorted))),
                        alpha=0.8, edgecolor='black')
        
        ax2.set_xlabel('Archivo', fontsize=12, fontweight='bold')
        ax2.set_ylabel('PSNR (dB)', fontsize=12, fontweight='bold')
        ax2.set_title('Comparación General de PSNR', fontsize=14, fontweight='bold')
        
        ax2.set_xticks(range(len(df_sorted)))
        ax2.set_xticklabels(df_sorted['archivo'], rotation=45, ha='right')
        
        # Añadir texto sobre cada barra
        for bar, mean, std in zip(barras, df_sorted['psnr_mean'], df_sorted['psnr_stdv']):
            altura = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2, 
                    altura + std + 1.5, 
                    f'{mean:.2f} dB\n+/- {std:.2f} dB', 
                    ha='center', va='bottom', fontsize=9, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.2', facecolor='yellow', alpha=0.3))
            
            # Valor simple cerca del top
            ax2.text(bar.get_x() + bar.get_width()/2, 
                    altura + 0.2, 
                    f'{mean:.1f}', 
                    ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        output_simple = f"{nombre_base}_general.png"
        plt.savefig(output_simple, dpi=300, bbox_inches='tight')
        print(f"\n(OK) Gráfico general guardado: {output_simple}")
        plt.show()

def main():
    if len(sys.argv) != 2:
        print("Uso: python graph_varius_psnr_fixed.py <archivo_csv>")
        print("Ejemplo: python graph_varius_psnr_fixed.py all_psnr_results.csv")
        print("\nPrimero ejecuta: ./batch_psnr_fixed.sh")
        sys.exit(1)
    
    archivo_csv = sys.argv[1]
    
    if not os.path.exists(archivo_csv):
        print(f"(X) Error: El archivo '{archivo_csv}' no existe.")
        print("   Ejecuta primero: ./batch_psnr_fixed.sh")
        sys.exit(1)
    
    graficar_comparativo(archivo_csv)

if __name__ == "__main__":
    main()
