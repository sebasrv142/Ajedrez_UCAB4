import pygame
import struct
import globales as gb
import sys
import os

# --- CONFIGURACIÓN DE ESTILO ---
COLOR_FONDO = (20, 20, 25)
COLOR_PRIMARIO = (212, 175, 55)  # Dorado
COLOR_TEXTO = (240, 240, 240)    # Blanco roto
COLOR_FILA_A = (35, 40, 50)      # Gris azulado oscuro
COLOR_FILA_B = (25, 30, 35)      # Casi negro
COLOR_ACENTO = (0, 150, 200)     # Cian para barras y puntos
COLOR_BARRA_GUIA = (30, 30, 40)  # Fondo para instrucciones

# --- UTILIDADES DE DATOS ---

def limpiar(dato_binario):
    """Limpia nulos y espacios de los datos binarios."""
    if isinstance(dato_binario, bytes):
        return dato_binario.decode('utf-8').strip('\x00').strip()
    return str(dato_binario).strip()

def quicksort_jugadores(lista):
    """Ordena de mayor a menor puntaje."""
    if len(lista) <= 1: return lista
    pivote = lista[len(lista) // 2]
    izq = [x for x in lista if x["puntos"] > pivote["puntos"]]
    centro = [x for x in lista if x["puntos"] == pivote["puntos"]]
    der = [x for x in lista if x["puntos"] < pivote["puntos"]]
    return quicksort_jugadores(izq) + centro + quicksort_jugadores(der)

def quicksort_piezas(lista):
    """Ordena piezas por frecuencia de uso."""
    if len(lista) <= 1: return lista
    pivote = lista[len(lista) // 2]
    izq = [x for x in lista if x["movs"] > pivote["movs"]]
    centro = [x for x in lista if x["movs"] == pivote["movs"]]
    der = [x for x in lista if x["movs"] < pivote["movs"]]
    return quicksort_piezas(izq) + centro + quicksort_piezas(der)

# --- PROCESAMIENTO DE ARCHIVOS ---

def obtener_todos_los_jugadores():
    jugadores = []
    try:
        if not os.path.exists(gb.ARCHIVO_USUARIOS): return []
        with open(gb.ARCHIVO_USUARIOS, "rb") as f:
            while True:
                bloque = f.read(gb.CANTIDAD_BYTES_REGISTRO)
                if not bloque or len(bloque) < gb.CANTIDAD_BYTES_REGISTRO: break
                
                datos = struct.unpack(gb.FORMATO_ESTRUCTURA_USUARIO, bloque)
                pts_txt = limpiar(datos[5])
                pts = int(pts_txt) if pts_txt.isdigit() else 0
                
                jugadores.append({
                    "nombre": limpiar(datos[1]),
                    "puntos": pts
                })
    except Exception as e:
        print(f"Error en listado: {e}")
    return quicksort_jugadores(jugadores)

def buscar_por_cedula(cedula_buscada):
    ced_limpia = str(cedula_buscada).replace(".", "").replace("-", "").strip()
    try:
        with open(gb.ARCHIVO_USUARIOS, "rb") as f:
            while True:
                bloque = f.read(gb.CANTIDAD_BYTES_REGISTRO)
                if not bloque: break
                d = struct.unpack(gb.FORMATO_ESTRUCTURA_USUARIO, bloque)
                
                if limpiar(d[0]).replace(".", "").replace("-", "") == ced_limpia:
                    pts_txt = limpiar(d[5])
                    return {
                        "nombre": limpiar(d[1]),
                        "cedula": limpiar(d[0]),
                        "fecha":  limpiar(d[3]),
                        "sexo":   limpiar(d[2]),
                        "puntos": int(pts_txt) if pts_txt.isdigit() else 0
                    }
    except: pass
    return None

def obtener_top_5_piezas():
    conteo = {"P":0,"T":0,"C":0,"A":0,"Q":0,"R":0,"p":0,"t":0,"c":0,"a":0,"q":0,"r":0}
    nombres = {
        "P":"Peón Blanco", "T":"Torre Blanca", "C":"Caballo B.", "A":"Alfil B.", "Q":"Dama Blanca", "R":"Rey Blanco",
        "p":"Peón Negro",  "t":"Torre Negra",  "c":"Caballo N.",  "a":"Alfil N.",  "q":"Dama Negra",  "r":"Rey Negro"
    }
    try:
        if not os.path.exists(gb.ARCHIVO_MOVIMIENTOS): return []
        with open(gb.ARCHIVO_MOVIMIENTOS, "rb") as f:
            while True:
                bloque = f.read(gb.CANTIDAD_BYTES_MOVIMIENTO)
                if not bloque or len(bloque) < gb.CANTIDAD_BYTES_MOVIMIENTO: break
                
                dm = struct.unpack(gb.FORMATO_MOVIMIENTO, bloque)
                pieza_id = limpiar(dm[1])
                
                if pieza_id in conteo:
                    conteo[pieza_id] += 1
    except: pass
    
    res = [{"nombre": nombres.get(k, k), "movs": v} for k, v in conteo.items() if v > 0]
    return quicksort_piezas(res)[:5]

# --- INTERFAZ GRÁFICA ---

def dibujar_guia(ventana, texto, fuente):
    pygame.draw.rect(ventana, COLOR_BARRA_GUIA, (0, 560, 800, 40))
    pygame.draw.line(ventana, COLOR_PRIMARIO, (0, 560), (800, 560), 2)
    ventana.blit(fuente.render(texto, True, COLOR_PRIMARIO), (20, 572))

def ejecutar(ventana):
    f_tit = pygame.font.SysFont("Verdana", 32, bold=True)
    f_sub = pygame.font.SysFont("Verdana", 20, bold=True)
    f_txt = pygame.font.SysFont("Consolas", 18)
    f_guia = pygame.font.SysFont("Arial", 14, bold=True)
    reloj = pygame.time.Clock()
    
    menu_actual = "PRINCIPAL"
    opciones = ["LISTA DE JUGADORES", "BÚSQUEDA DETALLADA", "PIEZAS MÁS USADAS", "VOLVER"]
    sel = 0
    
    # Estados de datos
    input_ced = ""; lista_jugadores = []; jugador_encontrado = None; lista_top = []

    while True:
        ventana.fill(COLOR_FONDO)
        
        if menu_actual == "PRINCIPAL":
            ventana.blit(f_tit.render("REPORTES", True, COLOR_PRIMARIO), (50, 50))
            for i, opt in enumerate(opciones):
                rect_y = 150 + i*65
                col = COLOR_PRIMARIO if i == sel else COLOR_FILA_A
                txt_col = COLOR_FONDO if i == sel else COLOR_TEXTO
                pygame.draw.rect(ventana, col, (50, rect_y, 400, 50), border_radius=10)
                ventana.blit(f_sub.render(opt, True, txt_col), (80, rect_y + 12))
            dibujar_guia(ventana, "[↑/↓] Navegar | [ENTER] Seleccionar | [ESC] Salir", f_guia)

        elif menu_actual == "LISTADO":
            ventana.blit(f_tit.render("MEJORES PUNTAJES", True, COLOR_PRIMARIO), (50, 30))
            header = f"{'POS':<4} {'JUGADOR':<25} {'PUNTOS'}"
            ventana.blit(f_txt.render(header, True, COLOR_PRIMARIO), (50, 90))
            for i, j in enumerate(lista_jugadores):
                if i < 15:
                    y_fila = 125 + i*28
                    bg = COLOR_FILA_A if i % 2 == 0 else COLOR_FILA_B
                    pygame.draw.rect(ventana, bg, (45, y_fila-2, 550, 26))
                    linea = f"#{i+1:<3} {j['nombre'][:24]:<25} {j['puntos']} pts"
                    ventana.blit(f_txt.render(linea, True, COLOR_TEXTO), (50, y_fila))
            dibujar_guia(ventana, "[ESC] Volver al menú principal", f_guia)

        elif menu_actual == "BUSQUEDA":
            ventana.blit(f_tit.render("CONSULTA", True, COLOR_PRIMARIO), (50, 30))
            ventana.blit(f_sub.render("INGRESE CÉDULA:", True, COLOR_TEXTO), (50, 90))
            pygame.draw.rect(ventana, COLOR_TEXTO, (50, 125, 300, 40), border_radius=5)
            ventana.blit(f_txt.render(input_ced + "_", True, COLOR_FONDO), (65, 135))
            if jugador_encontrado:
                pygame.draw.rect(ventana, COLOR_FILA_A, (50, 190, 550, 180), border_radius=15)
                datos = [("NOMBRE", jugador_encontrado['nombre']), ("CÉDULA", jugador_encontrado['cedula']),
                         ("FECHA", jugador_encontrado['fecha']), ("PUNTOS", f"{jugador_encontrado['puntos']} pts")]
                for idx, (lbl, val) in enumerate(datos):
                    ventana.blit(f_txt.render(f"{lbl}:", True, COLOR_PRIMARIO), (75, 210 + idx*35))
                    ventana.blit(f_txt.render(str(val), True, COLOR_TEXTO), (200, 210 + idx*35))
            elif jugador_encontrado == False:
                ventana.blit(f_sub.render("NO ENCONTRADO", True, (200, 50, 50)), (50, 190))
            dibujar_guia(ventana, "[TECLADO] Escribir | [ENTER] Buscar | [ESC] Volver", f_guia)

        elif menu_actual == "TOP5":
            ventana.blit(f_tit.render("TOP 5 PIEZAS", True, COLOR_PRIMARIO), (50, 40))
            for i, p in enumerate(lista_top):
                y = 130 + i*60
                pygame.draw.rect(ventana, COLOR_FILA_A, (50, y, 550, 50), border_radius=25)
                max_v = lista_top[0]['movs'] if lista_top else 1
                ancho = (p['movs'] / max_v) * 180
                pygame.draw.rect(ventana, COLOR_ACENTO, (400, y + 20, ancho, 10), border_radius=5)
                ventana.blit(f_sub.render(f"{i+1}. {p['nombre']}", True, COLOR_TEXTO), (80, y + 12))
                ventana.blit(f_txt.render(f"{p['movs']} movs", True, COLOR_ACENTO), (280, y + 15))
            dibujar_guia(ventana, "[ESC] Volver al menú principal", f_guia)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE: menu_actual = "PRINCIPAL"
                elif menu_actual == "PRINCIPAL":
                    if ev.key == pygame.K_UP: sel = (sel - 1) % 4
                    elif ev.key == pygame.K_DOWN: sel = (sel + 1) % 4
                    elif ev.key == pygame.K_RETURN:
                        if sel == 0: 
                            menu_actual = "LISTADO"
                            lista_jugadores = obtener_todos_los_jugadores()
                        elif sel == 1: 
                            menu_actual = "BUSQUEDA"
                            input_ced = ""
                            jugador_encontrado = None
                        elif sel == 2: 
                            menu_actual = "TOP5"
                            lista_top = obtener_top_5_piezas()
                        elif sel == 3: return "MENU"
                elif menu_actual == "BUSQUEDA":
                    if ev.key == pygame.K_RETURN:
                        res = buscar_por_cedula(input_ced)
                        jugador_encontrado = res if res else False
                    elif ev.key == pygame.K_BACKSPACE: input_ced = input_ced[:-1]
                    else: 
                        if len(input_ced) < 12: input_ced += ev.unicode

        pygame.display.flip()
        reloj.tick(30)
    return "MENU"