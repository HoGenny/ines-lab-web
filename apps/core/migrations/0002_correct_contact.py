from django.db import migrations

# 예전 사이트에서 그대로 옮겨 온 틀린 연락처. 관리자가 이미 고친 값은 건드리지 않는다.
CORRECTIONS = {
    "phone": ("(+82) 032-820-4253", "031-750-2612"),
    "address": (
        "경기 성남시 수정구 복정동 495,\n가천대학교 AI공학관 203호",
        "경기도 성남시 수정구 성남대로 1342,\n가천대학교 AI공학관 203호",
    ),
}


def correct_contact(apps, schema_editor):
    LabInfo = apps.get_model("core", "LabInfo")
    for field, (wrong, right) in CORRECTIONS.items():
        LabInfo.objects.filter(**{field: wrong}).update(**{field: right})


class Migration(migrations.Migration):
    dependencies = [("core", "0001_initial")]

    operations = [migrations.RunPython(correct_contact, migrations.RunPython.noop)]
