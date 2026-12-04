"""
Tests of the offline content toggle.
"""
from edx_toggles.toggles.testutils import override_waffle_flag
from opaque_keys.edx.keys import CourseKey

from openedx.core.djangoapps.waffle_utils.models import WaffleFlagCourseOverrideModel
from openedx.core.djangolib.testing.utils import CacheIsolationTestCase

from ..toggles import ENABLE_OFFLINE_CONTENT, is_offline_content_enabled


class OfflineContentToggleTest(CacheIsolationTestCase):
    """
    The toggle asks the flag about the course: a course override turns offline content on for that course only.
    """

    @override_waffle_flag(ENABLE_OFFLINE_CONTENT, active=False)
    def test_a_course_override_turns_it_on_for_that_course_only(self):
        course_key = CourseKey.from_string("course-v1:Org+Course+Run")
        WaffleFlagCourseOverrideModel.objects.create(
            waffle_flag=ENABLE_OFFLINE_CONTENT.name, course_id=course_key, enabled=True
        )

        assert is_offline_content_enabled(course_key)
        assert not is_offline_content_enabled(CourseKey.from_string("course-v1:Org+Other+Run"))
