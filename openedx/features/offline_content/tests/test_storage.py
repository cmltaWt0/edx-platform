"""
Tests of the archive storage configuration and the archive deletion.
"""
from unittest import mock

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage, InMemoryStorage
from django.test import SimpleTestCase, override_settings

from ..storage import delete_archive, get_archive_storage


class ArchiveStorageTest(SimpleTestCase):
    """
    The storage is ``STORAGES["offline_content"]`` when it is configured, else the default storage.
    """

    def test_default_is_the_default_storage(self):
        assert isinstance(get_archive_storage(), FileSystemStorage)

    @override_settings(STORAGES={
        **settings.STORAGES,
        "offline_content": {"BACKEND": "django.core.files.storage.InMemoryStorage", "OPTIONS": {"location": "/x"}},
    })
    def test_configured_storage_with_its_options(self):
        storage = get_archive_storage()

        assert isinstance(storage, InMemoryStorage)
        assert storage.location == "/x"


@override_settings(STORAGES={
    **settings.STORAGES, "offline_content": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
})
class DeleteArchiveTest(SimpleTestCase):
    """
    Deleting an archive removes its file from the archive storage; an empty path or a missing file is not an error.
    """

    def test_delete_removes_the_file_and_tolerates_a_missing_one(self):
        storage = get_archive_storage()
        path = storage.save("archive.zip", ContentFile(b"zip"))

        delete_archive(path)
        assert not storage.exists(path)
        delete_archive(path)

    def test_an_empty_path_deletes_nothing(self):
        with mock.patch.object(get_archive_storage(), "delete") as delete:
            delete_archive("")

        delete.assert_not_called()
