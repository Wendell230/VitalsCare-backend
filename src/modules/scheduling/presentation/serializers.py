from rest_framework import serializers


class ScheduleAppointmentRequestSerializer(serializers.Serializer):
    doctor_id = serializers.UUIDField()
    patient_id = serializers.UUIDField()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()

    def validate(self, data: dict) -> dict:
        if data["start_time"] >= data["end_time"]:
            raise serializers.ValidationError("start_time must be before end_time.")
        return data


class CancelAppointmentRequestSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, default="", allow_blank=True)


class AppointmentResponseSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    doctor_id = serializers.UUIDField()
    patient_id = serializers.UUIDField()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    status = serializers.CharField()
    cancellation_reason = serializers.CharField()
