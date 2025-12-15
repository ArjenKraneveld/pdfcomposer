"""
Application that recompose the pages of a pdf file.
"""

import toga
from toga.style.pack import COLUMN, ROW

from pdfcomposer.composer import Composer


class PDFComposer(toga.App):
    def startup(self):
        """Construct and show the Toga application.

        Usually, you would add your application to a main content box.
        We then create a main window (with a name matching the app), and
        show the main window.
        """
        main_box = Composer()

        self.main_window = toga.MainWindow(title=self.formal_name, size=(500, 600))
        self.main_window.content = main_box
        self.main_window.show()


def main():
    return PDFComposer()
