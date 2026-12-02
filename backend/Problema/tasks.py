from celery import shared_task
from google import genai
import logging
import os
from dotenv import load_dotenv
import json
from .models import Problemas 

#se crea el logging para saber que error paso

logger = logging.getLogger(__name__)

def enviarMesanjeIA():
    respuesta = cliente.models.generate_content(
                    model="gemini-3.5-flash-lite", contents = """Actúa como un ingeniero de software senior, especializado en programación, algoritmos, diseño de problemas y enseñanza de fundamentos de informática. Objetivo:
            
                Genera exactamente 9 ejercicios de programación independientes entre sí, diseñados para desarrollar habilidades fundamentales de resolución de problemas.
            
                ## Niveles de dificultad
            
                1. Fácil: debe enseñar un concepto fundamental de programación. Su resolución debe requerir lógica básica y pocos pasos.
                2. Medio: debe combinar varios conceptos de programación y exigir analizar diferentes condiciones o situaciones antes de resolver el problema.
                3. Difícil: debe presentar un desafío considerablemente más complejo, que requiera planificación, descomposición del problema, manejo de diferentes situaciones y razonamiento algorítmico.
            
                ## Requisitos obligatorios
            
                - Cada ejercicio debe enseñar un concepto importante de programación.
                - Los ejercicios deben ser independientes: resolver uno no debe ser necesario para resolver otro.
                - Deben poder implementarse en cualquier lenguaje de programación.
                - No deben depender de bibliotecas, frameworks, servicios externos ni tecnologías específicas.
                - Cada ejercicio debe tener un título breve, claro y representativo.
                - Cada descripción debe explicar qué situación debe resolver el programador, sin extenderse innecesariamente.
                - Los tres niveles deben tener diferencias reales de complejidad.
                - Los problemas deben ser originales, interesantes y plantear situaciones comprensibles.
                - No incluyas soluciones, pistas, pseudocódigo ni fragmentos de código.
                - Evita ejercicios demasiado típicos o triviales que no aporten aprendizaje significativo.
            
                ## Formato de salida
            
                Devuelve exclusivamente un objeto JSON válido, sin explicaciones, introducciones ni texto adicional.
            
                El objeto raíz debe contener una propiedad llamada "ejercicios", cuyo valor sea un arreglo con exactamente nueves objetos.
            
                Cada objeto debe contener obligatoriamente estas cuatro propiedades:
            
                - "dificultad": únicamente "Fácil", "Medio" o "Difícil".
                - "titulo": título del ejercicio.
                - "concepto": concepto o habilidad de programación que se desarrolla.
                - "descripcion": explicación breve y clara del problema que debe resolver el programador.
            
                ## Validaciones finales
            
                Antes de responder, comprueba que:
            
                1. Existan exactamente nueve ejercicios.
                2. Haya tres de cada nivel de dificultad.
                3. Todos los campos estén presentes y contengan información.
                4. El JSON sea sintácticamente válido.
                5. Se utilicen comillas dobles normales.
                6. No haya comas sobrantes ni comentarios.
                7. No exista ningún texto fuera del objeto JSON.  
            
                La calidad del razonamiento y la diferencia entre dificultades son más importantes que utilizar descripciones complicadas."""
            )
    return respuesta

def guardar_ejercicios(ejercicios):
    for ejercicio in ejercicios:
        ejercicioIa = Problemas(
              dificultad = ejercicio['dificultad'].lower(),
              contenido = {
                   'titulo': ejercicio['titulo'].strip(),
                   'concepto': ejercicio['concepto'].strip(),
                   'descripcion': ejercicio['descripcion'].strip()}
         )
        ejercicioIa.save()
     
# Create your views here.
load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

cliente = None
if api_key and api_key.strip():
        cliente = genai.Client(api_key=api_key)

@shared_task
def creadorDeProblemas():

    facil, medio, dificil = 0, 0, 0

    if cliente is None:
        logger.error("no existe el cliente")
        return
    try:
        peticionIa = enviarMesanjeIA()
        datos = json.loads(peticionIa.text)

        ejercicios = datos.get("ejercicios", [])
        
        if not isinstance(ejercicios, list):
             raise ValueError("ejercicios no es un array")
             
        if len(ejercicios) != 9:
            raise ValueError("se esperaban 9 ejercicios")

        for ejercicio in ejercicios:
            if ejercicio["dificultad"].lower() == "fácil":
                facil += 1
            elif ejercicio["dificultad"].lower()  == "medio":
                medio += 1
            elif ejercicio["dificultad"].lower()  == "difícil":
                dificil += 1

            if ejercicio["titulo"].strip() == "" or ejercicio["concepto"].strip() == "" or ejercicio["descripcion"].strip() == "":
                raise ValueError("se espera que cada clave tengo su string bien argumentado")

        if facil == 3 and medio == 3 and dificil == 3:
                guardar_ejercicios(ejercicios)
                logger.info("se guardo los problemas con exito")
                return
        else:
             raise ValueError("no se crearon bien los tras ejercicios por dificultad")

    except json.JSONDecodeError as error:
        logger.error(error)
    
    except Exception:
        logger.exception("no se puedo generar los 9 ejercicios")