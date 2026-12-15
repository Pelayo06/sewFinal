# xml2altimetria.py
# -*- coding: utf-8 -*-

import xml.etree.ElementTree as ET

class Svg(object):
    """
    Genera archivos SVG con rectángulos, círculos, líneas, polilíneas y texto
    @version 1.0 18/Octubre/2024
    @author: Pelayo Garcia Diaz. Universidad de Oviedo
    """
    def __init__(self):
        """
        Crea el elemento raíz, el espacio de nombres y la versión
        """
        self.raiz = ET.Element('svg', {
            'xmlns': 'http://www.w3.org/2000/svg',
            'version': '1.1',
            'width': '900',
            'height': '400',
            'viewBox': '0 0 900 400'
        })

    
    def addRect(self,x,y,width,height,fill, strokeWidth,stroke):
        """
        Añade un elemento rect
        """
        ET.SubElement(self.raiz,'rect',
                      x=x,
                      y=y,
                      width=width,
                      height=height,
                      fill=fill, 
                      strokeWidth=strokeWidth,
                      stroke=stroke)
        
    def addCircle(self,cx,cy,r,fill):
        """
        Añade un elemento circle
        """
        ET.SubElement(self.raiz,'circle',
                      cx=cx,
                      cy=cy,
                      r=r,
                      fill=fill)
        
    def addLine(self,x1,y1,x2,y2,stroke,strokeWith):
        """
        Añade un elemento line
        """
        ET.SubElement(self.raiz,'line',
                      x1=x1,
                      y1=y1,
                      x2=x2,
                      y2=y2,
                      stroke=stroke,
                      strokeWith=strokeWith)

    def addPolyline(self,points,stroke,strokeWith,fill):
        """
        Añade un elemento polyline
        """
        ET.SubElement(self.raiz,'polyline',
                      points=points,
                      stroke=stroke,
                      strokeWith=strokeWith,
                      fill=fill)
        
    def addText(self,texto,x,y,fontFamily,fontSize,style):
        """
        Añade un elemento texto
        """
        ET.SubElement(self.raiz,'text',
                      x=x,
                      y=y,
                      fontFamily=fontFamily,
                      fontSize=fontSize,
                      style=style).text=texto

    def escribir(self,nombreArchivoSVG):
        """ de
        Escribe el archivo SVG con declaración y codificación
        """
        arbol = ET.ElementTree(self.raiz)
        
        """
        Introduce indentacióon y saltos de línea
        para generar XML en modo texto
        """
        ET.indent(arbol)
        
        arbol.write(nombreArchivoSVG, 
                    encoding='utf-8', 
                    xml_declaration=True
                    )
    
    def ver(self):
        """
        Muestra el archivo SVG. Se utiliza para depurar
        """
        print("\nElemento raiz = ", self.raiz.tag)

        if self.raiz.text != None:
            print("Contenido = "    , self.raiz.text.strip('\n')) #strip() elimina los '\n' del string
        else:
            print("Contenido = "    , self.raiz.text)
        
        print("Atributos = "    , self.raiz.attrib)

        # Recorrido de los elementos del árbol
        for hijo in self.raiz.findall('.//'): # Expresión XPath
            print("\nElemento = " , hijo.tag)
            if hijo.text != None:
                print("Contenido = ", hijo.text.strip('\n')) #strip() elimina los '\n' del string
            else:
                print("Contenido = ", hijo.text)    
            print("Atributos = ", hijo.attrib)


class EtapaAltimetria(object):
    """
    Lee el archivo etapaEsquema.xml, extrae mediante expresiones XPath
    la distancia y altitud de los puntos de la etapa (salida, hitos,
    puntos anónimos y meta) y genera el archivo altimetria.svg usando
    la clase Svg.

    @version 1.0
    @author: Pelayo. Universidad de Oviedo
    """

    NS = {'u': 'http://www.uniovi.es'}

    def __init__(self, archivoXML, archivoSVG):
        self.archivoXML = archivoXML
        self.archivoSVG = archivoSVG
        self.raiz = None
        self.svg = Svg()
        self.ancho = 900
        self.alto = 400
        self.margenIzq = 70
        self.margenDer = 40
        self.margenSup = 20
        self.margenInf = 90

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

    def extraerAltitud(self, nodoPadre, expresionXPath):
        """
        Dado un nodo del árbol DOM y una expresión XPath que apunta a
        un elemento <coordenada>, devuelve su altitud en metros,
        usando una expresión XPath para acceder al elemento <altitud>
        """
        coordenada = nodoPadre.find(expresionXPath, self.NS)
        return float(coordenada.find('u:altitud', self.NS).text)

    def extraerPuntos(self):
        """
        Obtiene, mediante expresiones XPath, la lista de puntos de la
        etapa (distancia, altitud, nombre), ordenada por distancia
        """
        puntos = []

        lugarInicio = self.raiz.find('u:lugar_inicio', self.NS).text
        lugarFinal = self.raiz.find('u:lugar_final', self.NS).text
        longitudEtapa = float(self.raiz.find('u:longitud_km', self.NS).text)

        alt = self.extraerAltitud(self.raiz, 'u:coordenada_salida/u:coordenada')
        puntos.append((0.0, alt, lugarInicio))

        alt = self.extraerAltitud(self.raiz, 'u:coordenada_meta/u:coordenada')
        puntos.append((longitudEtapa, alt, lugarFinal))

        for puerto in self.raiz.findall('u:hitos/u:puerto_montaña', self.NS):
            nombreEl = puerto.find('u:nombre', self.NS)
            nombre = nombreEl.text if nombreEl is not None else 'Puerto'
            distancia = float(puerto.find('u:distancia', self.NS).text)
            alt = self.extraerAltitud(puerto, 'u:coordenada')
            puntos.append((distancia, alt, nombre))

        for tag, etiqueta in (('u:sprint_intermedio', 'Sprint'),
                               ('u:sprint_bonificado', 'Sprint bonif.')):
            for sprint in self.raiz.findall('u:hitos/' + tag, self.NS):
                distancia = float(sprint.find('u:distancia', self.NS).text)
                alt = self.extraerAltitud(sprint, 'u:coordenada')
                puntos.append((distancia, alt, etiqueta))

        for punto in self.raiz.findall('u:puntos/u:punto', self.NS):
            nombreEl = punto.find('u:nombre', self.NS)
            nombre = nombreEl.text if nombreEl is not None else ''
            distancia = float(punto.find('u:distancia', self.NS).text)
            alt = self.extraerAltitud(punto, 'u:coordenada')
            puntos.append((distancia, alt, nombre))

        puntos.sort(key=lambda p: p[0])
        return puntos, longitudEtapa

    def escalaX(self, distancia, longitudEtapa):
        """Convierte una distancia (km) en coordenada x del SVG"""
        anchoUtil = self.ancho - self.margenIzq - self.margenDer
        return self.margenIzq + (distancia / longitudEtapa) * anchoUtil

    def escalaY(self, altitud, maxAlt):
        """Convierte una altitud (m) en coordenada y del SVG"""
        altoUtil = self.alto - self.margenSup - self.margenInf
        return self.margenSup + altoUtil - (altitud / maxAlt) * altoUtil

    def dibujarPerfil(self, puntos, longitudEtapa, maxAlt):
        """
        Construye la polilínea del perfil altimétrico, cerrándola
        contra la línea base (0 m) para conseguir el efecto suelo
        """
        vertices = []
        for distancia, altitud, _ in puntos:
            x = self.escalaX(distancia, longitudEtapa)
            y = self.escalaY(altitud, maxAlt)
            vertices.append('{:.1f},{:.1f}'.format(x, y))

        yBase = self.escalaY(0, maxAlt)
        xInicio = self.escalaX(puntos[0][0], longitudEtapa)
        xFin = self.escalaX(puntos[-1][0], longitudEtapa)

        puntosPoligono = ('{:.1f},{:.1f} '.format(xInicio, yBase)
                           + ' '.join(vertices)
                           + ' {:.1f},{:.1f}'.format(xFin, yBase))

        self.svg.addPolyline(puntosPoligono, 'red', '3', '#ff9999')

    def dibujarEjes(self, longitudEtapa, maxAlt):
        """Dibuja la línea base y las líneas de escala de altitud"""
        yBase = self.escalaY(0, maxAlt)
        xInicio = self.escalaX(0, longitudEtapa)
        xFin = self.escalaX(longitudEtapa, longitudEtapa)

        self.svg.addLine('{:.1f}'.format(xInicio), '{:.1f}'.format(yBase),
                          '{:.1f}'.format(xFin), '{:.1f}'.format(yBase),
                          'black', '2')

        paso = 200 if maxAlt > 500 else 100
        altitud = paso
        while altitud < maxAlt:
            y = self.escalaY(altitud, maxAlt)
            self.svg.addLine('{:.1f}'.format(xInicio), '{:.1f}'.format(y),
                              '{:.1f}'.format(xFin), '{:.1f}'.format(y),
                              'lightgray', '1')
            self.svg.addText(str(altitud) + ' m',
                              '{:.1f}'.format(xInicio - 8), '{:.1f}'.format(y),
                              'Verdana', '12', 'text-anchor:end')
            altitud += paso

    def dibujarEtiquetas(self, puntos, longitudEtapa, maxAlt):
        """Añade un círculo y el nombre (vertical) de cada punto de la etapa"""
        yBase = self.escalaY(0, maxAlt)
        for distancia, altitud, nombre in puntos:
            x = self.escalaX(distancia, longitudEtapa)
            y = self.escalaY(altitud, maxAlt)
            self.svg.addCircle('{:.1f}'.format(x), '{:.1f}'.format(y), '4', 'red')
            if nombre:
                self.svg.addText(nombre + ' / ' + str(distancia) + ' km',
                                  '{:.1f}'.format(x + 4), '{:.1f}'.format(yBase - 4),
                                  'Verdana', '11',
                                  'writing-mode: tb; glyph-orientation-vertical: 0;')

    def dibujarInformacion(self, nombreEtapa, desnivel):
        """Añade el título de la etapa y el desnivel positivo"""
        self.svg.addText(nombreEtapa, '{:.1f}'.format(self.margenIzq),
                          '15', 'Verdana', '16', 'none')

    def generarSVG(self):
        """
        Método principal: lee el XML, extrae la información mediante
        expresiones XPath y escribe el archivo altimetria.svg
        """
        self.leerXML()

        nombreEtapa = self.raiz.find('u:nombre', self.NS).text
        desnivel = self.raiz.find('u:desnivel', self.NS).text

        puntos, longitudEtapa = self.extraerPuntos()
        maxAlt = max(alt for _, alt, _ in puntos)

        self.dibujarPerfil(puntos, longitudEtapa, maxAlt)
        self.dibujarEjes(longitudEtapa, maxAlt)
        self.dibujarEtiquetas(puntos, longitudEtapa, maxAlt)
        self.dibujarInformacion(nombreEtapa, desnivel)

        self.svg.escribir(self.archivoSVG)
        print("Creado el archivo: ", self.archivoSVG)

    @staticmethod
    def main():
        archivoXML = "etapaEsquema.xml"
        archivoSVG = "altimetria.svg"

        generador = EtapaAltimetria(archivoXML, archivoSVG)
        generador.generarSVG()


if __name__ == "__main__":
    EtapaAltimetria.main()