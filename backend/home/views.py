from django.http import JsonResponse


def home(request):
    return JsonResponse(
        {
            "message": "Akash Portfolio Backend is running!",
            "status": "success",
        }
    )
