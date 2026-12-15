# xml2kml.py
# -*- coding: utf-8 -*-
"""

@version 1.0
@author: Pelayo. Universidad de Oviedo
"""

import xml.etree.ElementTree as ET

# Colores KML en formato aabbggrr (alfa, azul, verde, rojo)
COLOR_ROJO = "ff0000ff"
COLOR_VERDE = "ff00ff00"
COLOR_AZUL = "ffff0000"
COLOR_AMARILLO = "ff00ffff"


class Kml(object):
    """
    Genera un archivo KML con puntos (Placemark/Point) y líneas
    (Placemark/LineString), permitiendo asignar un color de icono
    a cada punto.

    @version 1.0
    @author: Pelayo. Universidad de Oviedo
    (Basado en el ejercicio "Python/02020-KML.py" del tema de teoría
    "Procesamiento y generación de XML")
    """

    def __init__(self):
        """Crea el elemento raíz <kml> y el <Document>"""
        self.raiz = ET.Element('kml', xmlns="http://www.opengis.net/kml/2.2")
        self.doc = ET.SubElement(self.raiz, 'Document')

    def addPlacemark(self, nombre, descripcion, long, lat, alt,
                      modoAltitud, color=None):
        """
        Añade un elemento <Placemark> con puntos <Point>
        """
        pm = ET.SubElement(self.doc, 'Placemark')
        ET.SubElement(pm, 'name').text = nombre
        ET.SubElement(pm, 'description').text = descripcion

        if color is not None:
            estilo = ET.SubElement(pm, 'Style')
            iconStyle = ET.SubElement(estilo, 'IconStyle')
            ET.SubElement(iconStyle, 'color').text = color

        punto = ET.SubElement(pm, 'Point')
        ET.SubElement(punto, 'coordinates').text = '{},{},{}'.format(long, lat, alt)
        ET.SubElement(punto, 'altitudeMode').text = modoAltitud

    def addLineString(self, nombre, extrude, tesela, listaCoordenadas,
                       modoAltitud, color, ancho):
        """Añade un elemento <Placemark> con una línea <LineString>"""
        ET.SubElement(self.doc, 'name').text = nombre
        pm = ET.SubElement(self.doc, 'Placemark')
        ls = ET.SubElement(pm, 'LineString')
        ET.SubElement(ls, 'extrude').text = extrude
        ET.SubElement(ls, 'tessellation').text = tesela
        ET.SubElement(ls, 'coordinates').text = listaCoordenadas
        ET.SubElement(ls, 'altitudeMode').text = modoAltitud

        estilo = ET.SubElement(pm, 'Style')
        linea = ET.SubElement(estilo, 'LineStyle')
        ET.SubElement(linea, 'color').text = color
        ET.SubElement(linea, 'width').text = ancho

    def escribir(self, nombreArchivoKML):
        """Escribe el archivo KML con declaración y codificación UTF-8"""
        arbol = ET.ElementTree(self.raiz)
        ET.indent(arbol)  # indentación y saltos de línea
        arbol.write(nombreArchivoKML, encoding='utf-8', xml_declaration=True)


class EtapaKML(object):
    """
    Lee el archivo etapaEsquema.xml, extrae mediante expresiones XPath
    la información de la etapa (salida, meta, hitos y puntos anónimos)
    y genera el archivo etapa.kml usando la clase Kml.

    @version 1.0
    @author: Pelayo. Universidad de Oviedo
    """

    # Espacio de nombres del XML Schema (prefijo usado en las expresiones XPath)
    NS = {'u': 'http://www.uniovi.es'}

    # Límite de puntos anónimos que se representan en el KML (enunciado: 20 a 30)
    MAX_PUNTOS_ANONIMOS = 30

    def __init__(self, archivoXML, archivoKML):
        """
        Guarda los nombres de archivo de entrada (XML) y salida (KML)
        """
        self.archivoXML = archivoXML
        self.archivoKML = archivoKML
        self.raiz = None
        self.kml = Kml()

    def leerXML(self):
        """
        Lee el archivo XML y genera en memoria el árbol DOM,
        gestionando los errores de la misma forma que el ejercicio
        "02010-XPath.py" del tema de teoría "XPath"
        """
        try:
            arbol = ET.parse(self.archivoXML)
        except IOError:
            print('No se encuentra el archivo ', self.archivoXML)
            exit()
        except ET.ParseError:
            print("Error procesando el archivo XML = ", self.archivoXML)
            exit()

        self.raiz = arbol.getroot()

    def extraerCoordenada(self, nodoPadre, expresionXPath):
        """
        Dado un nodo del árbol DOM y una expresión XPath que apunta a
        un elemento <coordenada>, devuelve la tupla (longitud, latitud,
        altitud) en formato numérico, usando expresiones XPath para
        acceder a los elementos <longitud>, <latitud> y <altitud>.
        """
        coordenada = nodoPadre.find(expresionXPath, self.NS)
        lon = float(coordenada.find('u:longitud', self.NS).text)
        lat = float(coordenada.find('u:latitud', self.NS).text)
        alt = float(coordenada.find('u:altitud', self.NS).text)
        return lon, lat, alt

    def procesarSalidaYMeta(self, puntosRuta):
        """
        Añade al KML los puntos de salida y meta de la etapa (en rojo)
        y los agrega a la lista de puntos de la ruta (puntosRuta) para
        construir después la polilínea de la planimetría.
        """
        lugarInicio = self.raiz.find('u:lugar_inicio', self.NS).text
        lugarFinal = self.raiz.find('u:lugar_final', self.NS).text
        longitudEtapa = float(self.raiz.find('u:longitud_km', self.NS).text)

        lon, lat, alt = self.extraerCoordenada(self.raiz, 'u:coordenada_salida/u:coordenada')
        self.kml.addPlacemark('Salida: ' + lugarInicio,
                               'Inicio de la etapa',
                               lon, lat, alt, 'relativeToGround',
                               color=COLOR_ROJO)
        puntosRuta.append((0.0, lon, lat, alt))

        lon, lat, alt = self.extraerCoordenada(self.raiz, 'u:coordenada_meta/u:coordenada')
        self.kml.addPlacemark('Meta: ' + lugarFinal,
                               'Final de la etapa',
                               lon, lat, alt, 'relativeToGround',
                               color=COLOR_ROJO)
        puntosRuta.append((longitudEtapa, lon, lat, alt))

    def procesarHitos(self, puntosRuta):
        """
        Añade al KML los puertos de montaña (en verde) y los sprints
        intermedios y bonificados (en azul), obtenidos mediante
        expresiones XPath sobre el elemento <hitos>.
        """
        for puerto in self.raiz.findall('u:hitos/u:puerto_montaña', self.NS):
            nombreEl = puerto.find('u:nombre', self.NS)
            nombre = nombreEl.text if nombreEl is not None else 'Puerto de montaña'
            categoria = puerto.get('categoria')
            distancia = float(puerto.find('u:distancia', self.NS).text)
            lon, lat, alt = self.extraerCoordenada(puerto, 'u:coordenada')
            self.kml.addPlacemark(nombre,
                                   'Puerto de montaña ({})'.format(categoria),
                                   lon, lat, alt, 'relativeToGround',
                                   color=COLOR_VERDE)
            puntosRuta.append((distancia, lon, lat, alt))

        for tag, etiqueta in (('u:sprint_intermedio', 'Sprint intermedio'),
                               ('u:sprint_bonificado', 'Sprint bonificado')):
            for sprint in self.raiz.findall('u:hitos/' + tag, self.NS):
                distancia = float(sprint.find('u:distancia', self.NS).text)
                lon, lat, alt = self.extraerCoordenada(sprint, 'u:coordenada')
                self.kml.addPlacemark(etiqueta,
                                       etiqueta + ' de la etapa',
                                       lon, lat, alt, 'relativeToGround',
                                       color=COLOR_AZUL)
                puntosRuta.append((distancia, lon, lat, alt))

    def procesarPuntosAnonimos(self, puntosRuta):
        """
        Añade al KML los puntos anónimos (en amarillo), obtenidos
        mediante una expresión XPath sobre el elemento <puntos>.
        Se limita el número de puntos representados según el
        enunciado (entre 20 y 30 puntos como máximo).
        """
        puntos = self.raiz.findall('u:puntos/u:punto', self.NS)
        puntos = puntos[:self.MAX_PUNTOS_ANONIMOS]

        for punto in puntos:
            nombreEl = punto.find('u:nombre', self.NS)
            nombre = nombreEl.text if nombreEl is not None else 'Punto'
            distancia = float(punto.find('u:distancia', self.NS).text)
            lon, lat, alt = self.extraerCoordenada(punto, 'u:coordenada')
            self.kml.addPlacemark(nombre,
                                   'Punto anónimo (km {})'.format(distancia),
                                   lon, lat, alt, 'relativeToGround',
                                   color=COLOR_AMARILLO)
            puntosRuta.append((distancia, lon, lat, alt))

    def construirLineaRuta(self, puntosRuta):
        """
        Ordena los puntos de la ruta por su distancia al origen y
        construye con ellos una polilínea (LineString) que representa
        una aproximación a la planimetría de la etapa.
        """
        puntosRuta.sort(key=lambda p: p[0])
        nombreEtapa = self.raiz.find('u:nombre', self.NS).text

        lineas = []
        for _, lon, lat, alt in puntosRuta:
            lineas.append('{},{},{}'.format(lon, lat, alt))
        coordenadas = "\n".join(lineas)

        self.kml.addLineString("Planimetría: " + nombreEtapa,
                                "1", "1", coordenadas,
                                'relativeToGround', COLOR_ROJO, "3")

    def generarKML(self):
        """
        Método principal: lee el XML, extrae la información mediante
        expresiones XPath y escribe el archivo etapa.kml
        """
        self.leerXML()

        puntosRuta = []  # lista de (distancia, longitud, latitud, altitud)

        self.procesarSalidaYMeta(puntosRuta)
        self.procesarHitos(puntosRuta)
        self.procesarPuntosAnonimos(puntosRuta)
        self.construirLineaRuta(puntosRuta)

        self.kml.escribir(self.archivoKML)
        print("Creado el archivo: ", self.archivoKML)


def main():
    """Genera etapa.kml a partir de etapaEsquema.xml"""

    """ archivoXML = input('Introduzca el archivo etapaEsquema.xml = ') """
    archivoXML = "etapaEsquema.xml"
    archivoKML = "etapa.kml"

    generador = EtapaKML(archivoXML, archivoKML)
    generador.generarKML()


if __name__ == "__main__":
    main()