from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
# importamos lo necesario para la autenticacion y serializacion
from .serializers import TareasSerializer
from .authentication import FirebaseAuthentication
from backend.firebaseConfig import get_firestore_client
from firebase_admin import firestore


db = get_firestore_client()


class TareaAPIView(APIView):

    # traer guardia de seguridad

    authentication_classes = [FirebaseAuthentication]
    permission_classes = [IsAuthenticated]

    # usuario autenticado e iniciado sesión

    """
    solo va a traer las tareas del usuario dueño del token
    """

    def get(self, request, tarea_id=None):

        uid_usuario = request.user.uid
        rol_usuario = request.user.rol # traer rol usuario
        
        #pasar los parametros de la consulta

        limit = int(request.query_params.get('limit', 10))  # valor por defecto 10
        last_doc_id = request.query_params.get('last_doc_id')  # id del ultimo documento obtenido

        # definir la consulta dependiendo del rol

        if rol_usuario == 'instructor':
            #no tiene ningu filtro 

            query = db.collection('api_tareas')
            mensaje = "listando desde el rol de instructor"
        else:
            # se filtra por su id

            query = db.collection('api_tareas').where('uid_usuario', '==', uid_usuario)
            mensaje = "listando desde el rol de aprendiz"

            # ordenar

        query = query.order_by('fecha_creacion')

        #logica de la paginacion

        if last_doc_id:
            last_doc = db.collection('api_tareas').document(last_doc_id).get()
            if last_doc.exists:
                query = query.start_after(last_doc)
                #query = consultar
        
        #aplicar el limite 
        docs = query.limit(limit).stream()

        tareas = []
        for doc in docs:
            tarea_data = doc.to_dict()
            tarea_data['id'] = doc.id
            tareas.append(tarea_data)
            print(tarea_data)

        return Response({
            "mensaje": mensaje,
            "Total en pagina": len(tareas),
            "datos": tareas,
            "next_page": tareas[-1]['id'] if tareas else None
        }, status=status.HTTP_200_OK)

    def post(self, request):
        # pasar el json al serializador
        serializer = TareasSerializer(data=request.data)

        # si el josn comple las reglas
        if serializer.is_valid():
            datos_validados = serializer.validated_data

            datos_validados['uid_usuario'] = request.user.uid
            datos_validados['fecha_creacion'] = firestore.SERVER_TIMESTAMP

            try:
                # guardar el docuemnto
                nuevo_doc = db.collection('api_tareas').add(datos_validados)
                # obtener el id del documento
                id_generado = nuevo_doc[1].id
                return Response({
                    "mensaje": "Tarea creada", "id": id_generado
                }, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"Error": f"{str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, tarea_id):
        if not tarea_id:
            return Response({"Error": "El id de la tarea es requerido"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            tarea_ref = db.collection('api_tareas').document(tarea_id)
            tarea_doc = tarea_ref.get()

            if not tarea_doc.exists:
                return Response({"Error": "Tarea no encontrada"}, status=status.HTTP_404_NOT_FOUND)

            tarea_data = tarea_doc.to_dict()  # comvierte en diccionario

            if tarea_data.get('uid_usuario') != request.user.uid:
                return Response({
                    "Error": "No tienes permiso para modificar esta tarea"
                }, status=status.HTTP_403_FORBIDDEN)
            serializer = TareasSerializer(data=request.data, partial=True)

            if serializer.is_valid():

                tarea_ref.update(serializer.validated_data)
                return Response({
                    "mensaje": f"Tarea {tarea_id} actualizada",
                    "datos": serializer.validated_data
                }, status=status.HTTP_200_OK)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"Error": f"{str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request, tarea_id):

        if not tarea_id:
            return Response({"Error": "El id de la tarea es requerido"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            tarea_ref = db.collection('api_tareas').document(tarea_id)
            doc = tarea_ref.get()
            # verificación de que la tarea exista

            if not doc.exists:
                return Response({"Error": "Tarea no encontrada"}, status=status.HTTP_404_NOT_FOUND)

            tarea_data = doc.to_dict()

            if tarea_data.get('uid_usuario') != request.user.uid:
                return Response({
                    "Error": "No tienes permiso para eliminar esta tarea"
                }, status=status.HTTP_403_FORBIDDEN)

            tarea_ref.delete()
            return Response(
                {"mensaje": f"Tarea {tarea_id} se ha eliminado correctamente"},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response({"Error": f"{str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # def delete_of_instructor(self,request,tarea_id):

    #     if not tarea_id:
    #         return Response({"Error": "El id de la tarea es requerido"}, status=status.HTTP_400_BAD_REQUEST)
        
    #     try:

    #         tarea_ref = db.collection ('apa_tareas').document(tarea_id)
    #         doc = tarea_ref.get()

    #         if not doc.exists:
    #             return Response({"Error": "Tarea no encontrada"}, status=status.HTTP_404_NOT_FOUND)
            
    #         tarea_data = doc.to_dict()

    #         if request.user.rol != 'instructor':
    #             return Response ({
    #                 "Error": "No tienes permiso para eliminar esta tarea"
    #             }, status=status.HTTP_403_FORBIDDEN)
            
    #         tarea_ref.delete()
    #         return Response({
    #             "mensaje": f"Tarea {tarea_id} se ha eliminado correctamente"
    #         }, status=status.HTTP_200_OK)
    #     except Exception as e:
    #         return Response({"Error": f"{str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)