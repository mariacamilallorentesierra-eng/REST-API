import cloudinary
import cloudinary.uploader
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from .authentication import FirebaseAuthentication
from backend.firebaseConfig import get_firestore_client

db = get_firestore_client()

class PerfilImagenApiView(APIView):
    authentication_classes = [FirebaseAuthentication]
    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        file_to_upload = request.FILES.get('imagen')

        if not file_to_upload:
            return Response({'error': 'No se ha proporcionado una imagen'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            uid = request.user.uid
            #1 subir a cloudinary
            # folder nos va a ordenar las imagenes

            upload_result = cloudinary.uploader.upload(
                file_to_upload,
                folder=f'perfiles/{uid}',
                public_id= "foto principal",
                overwrite=True
                )
            #2 obtener esa url 
            
            url_imagen = upload_result.get('secure_url')

            #3 guadar en el perfil del usuario en firestore

            db.collection('usuarios').document(uid).update({
                'foto_url': url_imagen
            })

            return Response({
                "mensaje": "Imagen actualizada exitosamente",
                "foto_url": url_imagen
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)