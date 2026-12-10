from .models import LabInfo


def lab(request):
    return {"lab": LabInfo.load()}
