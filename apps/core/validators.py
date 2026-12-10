"""업로드 파일 검증. 확장자와 크기만 확인한다."""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.utils.deconstruct import deconstructible

IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp", "gif"]
DOCUMENT_EXTENSIONS = ["pdf", "hwp", "hwpx", "doc", "docx", "ppt", "pptx", "xls", "xlsx", "zip"]


@deconstructible
class MaxFileSize:
    def __init__(self, megabytes):
        self.megabytes = megabytes

    def __call__(self, file):
        if file.size > self.megabytes * 1024 * 1024:
            raise ValidationError(f"파일은 {self.megabytes}MB 이하만 올릴 수 있습니다.")

    def __eq__(self, other):
        return isinstance(other, MaxFileSize) and other.megabytes == self.megabytes


logo_validators = [FileExtensionValidator(IMAGE_EXTENSIONS + ["svg"]), MaxFileSize(2)]
image_validators = [FileExtensionValidator(IMAGE_EXTENSIONS), MaxFileSize(10)]
pdf_validators = [FileExtensionValidator(["pdf"]), MaxFileSize(20)]
document_validators = [FileExtensionValidator(DOCUMENT_EXTENSIONS), MaxFileSize(20)]
