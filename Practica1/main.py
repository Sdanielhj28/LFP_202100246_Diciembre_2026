# Autor: Sergio Daniel Hernandez Juarez
# Carnet: 202100246 - LFP Diciembre 2026
from pathlib import Path
from html import escape
from statistics import mean, median, pstdev

BASE = Path(__file__).resolve().parent
estudiantes = {}
cursos = {}
notas = []
cargados = set()

def cargar(tipo):
    formatos = {'estudiantes': ['carnet','nombre','apellido'], 'cursos': ['codigo','nombre','creditos','semestre'], 'notas': ['codigo_curso','carnet','nota','ciclo','anio']}
    ruta = input('Ruta del archivo (Enter para usar datos/): ').strip().strip('"')
    ruta = Path(ruta) if ruta else BASE / 'datos' / (tipo + '.lfp')
    registros = [] if tipo == 'notas' else {}
    with open(ruta, encoding='utf-8-sig') as archivo:
        for numero, linea in enumerate(archivo, 1):
            if not linea.strip():
                continue
            campos = [c.strip() for c in linea.strip().split(',')]
            if campos == formatos[tipo] or (tipo == 'notas' and campos == ['carnet','codigo_curso','nota','ciclo','anio']):
                continue
            try:
                if len(campos) != len(formatos[tipo]) or not all(campos):
                    raise ValueError('Campos incorrectos')
                if tipo == 'notas':
                    codigo, carnet, nota, ciclo, anio = campos
                    # El archivo oficial coloca primero el carnet (numérico).
                    if codigo.isdigit() and not carnet.isdigit():
                        codigo, carnet = carnet, codigo
                    elif codigo in estudiantes and carnet in cursos:
                        codigo, carnet = carnet, codigo
                    nota = float(nota)
                    if not 0 <= nota <= 100:
                        raise ValueError('Nota fuera de rango')
                    registros.append((codigo, carnet, nota, ciclo, int(anio)))
                else:
                    clave = campos[0]
                    if clave in registros:
                        raise ValueError('Identificador duplicado')
                    if tipo == 'cursos':
                        campos[2], campos[3] = int(campos[2]), int(campos[3])
                        if campos[2] < 0 or campos[3] < 1:
                            raise ValueError('Creditos o semestre invalidos')
                    registros[clave] = campos[1:]
            except ValueError as error:
                raise ValueError(f'Linea {numero}: {error}') from error
    destino = {'estudiantes': estudiantes, 'cursos': cursos, 'notas': notas}[tipo]
    destino.clear()
    if tipo == 'notas':
        destino.extend(registros)
    else:
        destino.update(registros)
    cargados.add(tipo)
    print(f'Cargados: {len(registros)} registros de {tipo}.')

def html(nombre, titulo, columnas, filas):
    carpeta = BASE / 'reportes'
    carpeta.mkdir(exist_ok=True)
    ruta = carpeta / (nombre + '.html')
    def celdas(valores, etiqueta):
        return ''.join(f'<{etiqueta}>{escape(str(v))}</{etiqueta}>' for v in valores)
    contenido = '<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>' + escape(titulo) + '</title><style>body{font:16px Arial;margin:40px;color:#17324d}table{border-collapse:collapse;width:100%}td,th{padding:12px;border:1px solid #ccd5df;text-align:left}th{background:#17324d;color:white}tr:nth-child(even){background:#eef3f8}</style><h1>' + escape(titulo) + '</h1><table><thead><tr>' + celdas(columnas,'th') + '</tr></thead><tbody>'
    for fila in filas:
        contenido += '<tr>' + celdas(fila,'td') + '</tr>'
    ruta.write_text(contenido + '</tbody></table></html>', encoding='utf-8')
    print('Reporte generado:', ruta)

def reporte(opcion):
    if len(cargados) != 3:
        print('Primero cargue los tres archivos.')
        return
    validas = [n for n in notas if n[0] in cursos and n[1] in estudiantes]
    if len(validas) != len(notas):
        print('Advertencia: notas sin estudiante o curso asociado:', len(notas)-len(validas))
    filas = []
    if opcion == '4':
        for codigo, curso in cursos.items():
            grupo = [n for n in validas if n[0] == codigo]
            valores = [n[2] for n in grupo]
            metricas = [f'{f(valores):.2f}' for f in (mean,max,min,pstdev,median)] if valores else ['N/D']*5
            filas.append([curso[0],len({n[1] for n in grupo}),*metricas])
        html('estadisticas_cursos','Estadísticas por curso',['Curso','Estudiantes','Promedio','Máxima','Mínima','Desviación estándar','Mediana'],filas)
    elif opcion == '5':
        for carnet, persona in estudiantes.items():
            grupo = [n for n in validas if n[1] == carnet]
            aprobados = {n[0] for n in grupo if n[2] >= 61}
            reprobados = {n[0] for n in grupo if n[2] < 61} - aprobados
            promedio = f'{mean([n[2] for n in grupo]):.2f}' if grupo else 'N/D'
            filas.append([' '.join(persona),carnet,promedio,len(aprobados),len(reprobados),sum(cursos[c][1] for c in aprobados)])
        html('rendimiento_estudiantes','Rendimiento por estudiante',['Nombre','Carnet','Promedio','Aprobados','Reprobados','Créditos'],filas)
    elif opcion == '6':
        for codigo, curso in cursos.items():
            filas.append([codigo,curso[0],len({n[1] for n in validas if n[0]==codigo})])
        filas.sort(key=lambda f: (-f[2],f[0]))
        html('top_10_cursos','Top 10 cursos',['Posición','Código','Curso','Estudiantes'],[[i,*f] for i,f in enumerate(filas[:10],1)])
    elif opcion == '7':
        for codigo, curso in cursos.items():
            grupo = [n for n in validas if n[0]==codigo]
            aprobados = {n[1] for n in grupo if n[2]>=61}
            total = len({n[1] for n in grupo})
            reprobados = total-len(aprobados)
            filas.append([codigo,curso[0],total,len(aprobados),reprobados,100*reprobados/total if total else 0])
        filas.sort(key=lambda f: (-f[5],f[0]))
        html('reprobacion','Cursos con mayor reprobación',['Código','Curso','Estudiantes','Aprobados','Reprobados','Reprobación'],[f[:5]+[f'{f[5]:.2f}%'] for f in filas])

def menu():
    while True:
        print('\nSISTEMA DE RENDIMIENTO ACADÉMICO\n1. Cargar estudiantes\n2. Cargar cursos\n3. Cargar notas\n4. Estadísticas por curso\n5. Rendimiento por estudiante\n6. Top 10 cursos\n7. Cursos con mayor reprobación\n8. Salir')
        opcion = input('Seleccione una opción: ').strip()
        try:
            if opcion in ('1','2','3'):
                cargar({'1':'estudiantes','2':'cursos','3':'notas'}[opcion])
            elif opcion in ('4','5','6','7'):
                reporte(opcion)
            elif opcion == '8':
                break
            else:
                print('Opción inválida.')
        except (OSError, ValueError) as error:
            print('Error:', error)

if __name__ == '__main__':
    menu()
