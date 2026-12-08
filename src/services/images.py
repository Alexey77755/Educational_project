from collections.abc import Callable
from typing import Any, BinaryIO, Protocol

from src.services.base import BaseService
from src.tasks.tasks import resize_image


class UploadedFileProtocol(Protocol):
    filename: str | None
    file: BinaryIO


class BackgroundTaskRunnerProtocol(Protocol):
    def add_task(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        pass


class ImagesService(BaseService):
    def upload_image(self,file: UploadedFileProtocol,background_tasks: BackgroundTaskRunnerProtocol) -> None:
        if not file.filename:
            raise ValueError("Имя файла не передано")
        image_path = f"src/static/images/{file.filename}"
        with open(image_path, "wb") as new_file:
            new_file.write(file.file.read())
            # shutil.copyfileobj(file.file, new_file)

        resize_image.delay(image_path)
        background_tasks.add_task(resize_image,image_path)