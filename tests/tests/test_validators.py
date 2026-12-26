from types import SimpleNamespace
from unittest import mock

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.test import SimpleTestCase

from cloudinary_storage import app_settings
from cloudinary_storage.validators import validate_video


@mock.patch('cloudinary_storage.validators.magic')
class ValidateVideoOnWindowsTests(SimpleTestCase):
    def setUp(self):
        patchers = (
            mock.patch('cloudinary_storage.validators.os', SimpleNamespace(name='nt')),
            mock.patch.object(app_settings, 'MAGIC_FILE_PATH', 'C:\\magic\\magic.mgc'),
        )
        for patcher in patchers:
            patcher.start()
            self.addCleanup(patcher.stop)
        self.value = SimpleNamespace(file=ContentFile(b'content'))

    def test_magic_file_path_setting_is_used(self, magic):
        magic.Magic.return_value.from_buffer.return_value = 'video/mp4'
        validate_video(self.value)
        magic.Magic.assert_called_once_with(magic_file='C:\\magic\\magic.mgc', mime=True)

    def test_invalid_video_raises_validation_error(self, magic):
        magic.Magic.return_value.from_buffer.return_value = 'text/plain'
        with self.assertRaises(ValidationError):
            validate_video(self.value)
