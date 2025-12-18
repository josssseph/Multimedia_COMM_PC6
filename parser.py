import sys
from scapy.all import rdpcap, IP, UDP

def parse_pcap_fixed(input_file, output_file, target_src, target_dst):
    print(f"--- Procesando: {input_file} ---")
    print(f"--- Filtro: {target_src} -> {target_dst} ---")
    
    try:
        # Cargamos todos los paquetes (si el pcap es gigante, mejor usar PcapReader, 
        # pero para 200k está bien así)
        packets = rdpcap(input_file)
    except Exception as e:
        print(f"ERROR al leer pcap: {e}")
        sys.exit(1)

    extracted_data = []
    base_id = None
    
    # 1. Encontrar la referencia inicial (Primer paquete del flujo correcto)
    for pkt in packets:
        if IP in pkt and UDP in pkt:
            # FILTRO ESTRICTO POR IP (Unidireccional)
            if pkt[IP].src == target_src and pkt[IP].dst == target_dst:
                base_id = pkt[IP].id
                break
    
    if base_id is None:
        print("Error: No se encontraron paquetes que cumplan el filtro IP.")
        sys.exit(1)

    print(f"Referencia -> ID Base IP: {base_id}")

    # 2. Procesar paquetes y extraer datos
    for pkt in packets:
        if IP in pkt and UDP in pkt:
            if pkt[IP].src == target_src and pkt[IP].dst == target_dst:
                
                # --- CORRECCIÓN 1: TIEMPO ---
                # Usamos el tiempo absoluto del paquete, tal cual viene
                timestamp = float(pkt.time)
                
                # --- CORRECCIÓN 2: ID RELATIVO ---
                current_id = pkt[IP].id
                # Calculamos el ID relativo basándonos en la diferencia con el primero
                # (ID_actual - ID_base) + 1. 
                # Ejemplo: Base 100, Actual 100 -> Relativo 1.
                rel_id = (current_id - base_id) + 1
                
                # Manejo del desbordamiento (wrap-around) de IP ID (que es de 16 bits)
                # Si el ID actual es menor que la base (dio la vuelta al llegar a 65535)
                if rel_id <= 0:
                    rel_id += 65536

                # --- CORRECCIÓN 3: LONGITUD (CRÍTICO) ---
                # EvalVid suele requerir el tamaño TOTAL del paquete (Wire length), 
                # no solo el payload.
                pkt_len = len(pkt) 

                extracted_data.append((timestamp, rel_id, pkt_len))

    # 3. Escribir archivo con formato compatible EvalVid
    with open(output_file, 'w') as f:
        for data in extracted_data:
            t, pid, length = data
            
            # Formato de tiempo: Segundos.Microsegundos (tomado de la lógica de tu compañero)
            # Aunque tu formato float simple suele valer, este es más seguro para C.
            import datetime
            dt = datetime.datetime.fromtimestamp(t)
            time_str = dt.strftime("%S.%f")[:8] # SS.mmmm
            
            # Formateo de columnas alineadas a la izquierda (<)
            # Columnas: Tiempo (10 chars), "id" + valor (6 chars), "udp" + valor (6 chars)
            line = "{:<10} id {:<6} udp {:<6}\n".format(
                time_str,
                pid,
                length
            )
            f.write(line)

    print(f"¡Hecho! Generado: {output_file} con {len(extracted_data)} paquetes.")

if __name__ == "__main__":
    # Uso: python3 parser.py <pcap> <salida> <IP_ORIGEN> <IP_DESTINO>
    # Ejemplo Tx: python3 parser.py tx_200k.pcap sd_200k 192.168.0.100 192.168.0.102
    
    if len(sys.argv) != 5:
        print("Uso correcto para evitar errores:")
        print("python3 parser.py <archivo_pcap> <archivo_salida> <IP_SRC> <IP_DST>")
        sys.exit(1)
        
    parse_pcap_fixed(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
