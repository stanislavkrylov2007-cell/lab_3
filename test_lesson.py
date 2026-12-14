import unittest

from lesson import TEXTS, Lesson


class TestLesson(unittest.TestCase):
    def test_empty(self):
        with self.assertRaises(ValueError):
            Lesson("")

    def test_initial(self):
        self.assertEqual(Lesson("а").stats(15), (0, 0, None, 0))

    def test_ignore(self):
        lesson = Lesson("а")
        for char in ("", "\n", "\b", "аб", "\t"):
            lesson.press(char, 1)
        self.assertIsNone(lesson.start)

    def test_error(self):
        lesson = Lesson("А")
        lesson.press("а", 0)
        self.assertEqual(lesson.pos, 0)
        self.assertTrue(lesson.wrong)
        self.assertEqual(lesson.stats(3), (3, 0, 0, 1))

    def test_accuracy_and_freeze(self):
        lesson = Lesson("а б")
        for i, char in enumerate("ах б"):
            lesson.press(char, i)
        lesson.press("!", 20)
        self.assertEqual(lesson.stats(30), (3, 60, 75, 1))

    def test_zero_time(self):
        lesson = Lesson("я")
        lesson.press("я", 3)
        self.assertEqual(lesson.stats(3), (0, 0, 100, 0))

    def test_texts(self):
        for _, text in TEXTS:
            lesson = Lesson(text)
            for i, char in enumerate(text):
                lesson.press(char, i)
            self.assertTrue(lesson.done)
            self.assertEqual(lesson.errors, 0)


if __name__ == "__main__":
    unittest.main()
