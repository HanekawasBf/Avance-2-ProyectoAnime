from rest_framework import serializers

from .models import Resena


class ResenaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resena
        fields = ["id", "autor", "calificacion", "comentario", "fecha"]
        read_only_fields = ["id", "autor", "fecha"]  # autor sale del usuario con sesión

    def validate_calificacion(self, valor):
        if valor < 1 or valor > 10:
            raise serializers.ValidationError("La calificación debe estar entre 1 y 10.")
        return valor

    def validate_comentario(self, valor):
        valor = valor.strip()
        if len(valor) < 3:
            raise serializers.ValidationError("El comentario es demasiado corto.")
        if len(valor) > 2000:
            raise serializers.ValidationError("El comentario no puede superar 2000 caracteres.")
        return valor